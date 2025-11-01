# events/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserProfile, Event, RSVP, Review

User = get_user_model()

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ["full_name", "bio", "location", "profile_picture"]

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "profile"]

class EventSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    invited_user_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.all(), source="invited_users", write_only=True, required=False
    )
    invited_users = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "organizer", "location",
            "start_time", "end_time", "is_public", "invited_users", "invited_user_ids",
            "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at", "organizer", "invited_users"]

    def validate(self, attrs):
        # ensure start < end if provided
        start = attrs.get("start_time", getattr(self.instance, "start_time", None))
        end = attrs.get("end_time", getattr(self.instance, "end_time", None))
        if start and end and start >= end:
            raise serializers.ValidationError("start_time must be before end_time.")
        return attrs

    def create(self, validated_data):
        invited = validated_data.pop("invited_users", [])
        request = self.context.get("request")
        organizer = request.user
        event = Event.objects.create(organizer=organizer, **validated_data)
        if invited:
            event.invited_users.set(invited)
        return event

    def update(self, instance, validated_data):
        invited = validated_data.pop("invited_users", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if invited is not None:
            instance.invited_users.set(invited)
        return instance

class RSVPSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), write_only=True, required=False)

    class Meta:
        model = RSVP
        fields = ["id", "event", "user", "user_id", "status", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at", "user"]

    def create(self, validated_data):
        request = self.context.get("request")
        user = request.user
        validated_data["user"] = user
        return super().create(validated_data)

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ["id", "event", "user", "rating", "comment", "created_at"]
        read_only_fields = ["created_at", "user"]

    def create(self, validated_data):
        request = self.context.get("request")
        validated_data["user"] = request.user
        return super().create(validated_data)
