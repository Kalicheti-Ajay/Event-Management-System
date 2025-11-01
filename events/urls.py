# events/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EventViewSet, RSVPCreateView, RSVPUpdateView, ReviewListCreateView

router = DefaultRouter()
router.register(r"events", EventViewSet, basename="event")

urlpatterns = [
    path("", include(router.urls)),
    # RSVP endpoints
    path("events/<int:event_pk>/rsvp/", RSVPCreateView.as_view(), name="event-rsvp"),
    path("events/<int:event_pk>/rsvp/<int:user_pk>/", RSVPUpdateView.as_view(), name="event-rsvp-update"),
    # Reviews
    path("events/<int:event_pk>/reviews/", ReviewListCreateView.as_view(), name="event-reviews"),
]
