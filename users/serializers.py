from django.contrib.auth import get_user_model
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

from users.models import Follow, ReadingChallenge

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("username", "email", "password")

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class FollowSerializer(serializers.ModelSerializer):
    follower = serializers.StringRelatedField(read_only=True)
    following = serializers.StringRelatedField(read_only=True)
    following_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='following', write_only=True)

    class Meta:
        model = Follow
        fields = ('id', 'follower', 'following', 'following_id', 'created_at')
        read_only_fields = ('follower', 'created_at')

    def validate_following(self, value):
        if value == self.context['request'].user:
            raise serializers.ValidationError("You cannot follow yourself.")

        return value

class ReadingChallengeSerializer(serializers.ModelSerializer):

    class Meta:
        model = ReadingChallenge
        fields = ('id', 'goal', 'year')

    def validate_goal(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError({'goal': 'Goal must be greater than 0'})

        return value

class ActivitySerializer(serializers.Serializer):

    user = serializers.CharField()
    book_title = serializers.CharField()
    status = serializers.CharField()
    rating = serializers.CharField()
    review = serializers.CharField()
    updated_at = serializers.DateTimeField()
