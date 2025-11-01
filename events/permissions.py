# events/permissions.py
from rest_framework import permissions

class IsOrganizerOrReadOnly(permissions.BasePermission):
    """
    Only organizer can edit/delete; everyone can read.
    """
    def has_object_permission(self, request, view, obj):
        # safe methods allowed for all
        if request.method in permissions.SAFE_METHODS:
            return True
        # only organizer can modify
        return obj.organizer == request.user

class IsInvitedOrPublicOrOrganizer(permissions.BasePermission):
    """
    Allow access to event objects if:
      - event.is_public is True
      - OR requester is organizer
      - OR requester in invited_users
    """
    def has_object_permission(self, request, view, obj):
        if obj.is_public:
            return True
        if obj.organizer == request.user:
            return True
        if request.user and request.user.is_authenticated and request.user in obj.invited_users.all():
            return True
        return False
