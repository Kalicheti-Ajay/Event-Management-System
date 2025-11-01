from django.shortcuts import render

# Create your views here.

from rest_framework import viewsets, status, generics, mixins
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated


from .models import Event, RSVP, Review
from .serializers import EventSerializer, RSVPSerializer, ReviewSerializer
from .permissions import IsOrganizerOrReadOnly, IsInvitedOrPublicOrOrganizer

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all().select_related("organizer").prefetch_related("invited_users")
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOrganizerOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["organizer__username", "location", "is_public"]
    search_fields = ["title", "location", "description", "organizer__username"]
    ordering_fields = ["start_time", "created_at"]

    def get_permissions(self):
        # list and create use IsAuthenticatedOrReadOnly; update/destroy require organizer (IsOrganizerOrReadOnly)
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOrganizerOrReadOnly()]
        if self.action == "create":
            return [IsAuthenticated()]
        return [IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        user = self.request.user
        qs = Event.objects.all().select_related("organizer").prefetch_related("invited_users")
        # List view: show public events and private events where user is invited or organizer
        if self.action == "list":
            if user.is_authenticated:
                return qs.filter(models.Q(is_public=True) | models.Q(invited_users=user) | models.Q(organizer=user)).distinct()
            return qs.filter(is_public=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    # Extra endpoint to list my events
    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def mine(self, request):
        qs = self.queryset.filter(organizer=request.user)
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

class RSVPCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, event_pk):
        event = get_object_or_404(Event, pk=event_pk)
        # permission: user can RSVP only if public or invited or organizer
        from .permissions import IsInvitedOrPublicOrOrganizer
        perm = IsInvitedOrPublicOrOrganizer()
        if not perm.has_object_permission(request, self, event):
            return Response({"detail": "Not allowed to RSVP for this private event."}, status=status.HTTP_403_FORBIDDEN)

        serializer = RSVPSerializer(data={**request.data, "event": event.pk}, context={"request": request})
        serializer.is_valid(raise_exception=True)
        # ensure unique or update existing
        rsvp, created = RSVP.objects.update_or_create(event=event, user=request.user, defaults={"status": serializer.validated_data["status"]})
        return Response(RSVPSerializer(rsvp, context={"request": request}).data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class RSVPUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, event_pk, user_pk):
        event = get_object_or_404(Event, pk=event_pk)
        rsvp = get_object_or_404(RSVP, event=event, user__pk=user_pk)

        # only the owner of RSVP or event organizer can update
        if not (request.user == rsvp.user or request.user == event.organizer):
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        serializer = RSVPSerializer(rsvp, data=request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = None  # will use default pagination set in settings

    def get_queryset(self):
        event_pk = self.kwargs["event_pk"]
        return Review.objects.filter(event__pk=event_pk).select_related("user").order_by("-created_at")

    def perform_create(self, serializer):
        event_pk = self.kwargs["event_pk"]
        event = get_object_or_404(Event, pk=event_pk)
        # permission: can review if public or invited or organizer
        from .permissions import IsInvitedOrPublicOrOrganizer
        perm = IsInvitedOrPublicOrOrganizer()
        if not perm.has_object_permission(self.request, self, event):
            raise PermissionDenied("Not allowed to review this private event.")
        # ensure unique review per user
        serializer.save(user=self.request.user, event=event)
