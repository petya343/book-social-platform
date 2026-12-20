from django.shortcuts import render, get_object_or_404
from django.contrib.auth import get_user_model
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from books.models import UserBook
from users.models import Follow, ReadingChallenge
from users.serializers import RegisterSerializer, FollowSerializer, ReadingChallengeSerializer, ActivitySerializer

Users = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = Users.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"username" : request.user.username, 
                         "email" : request.user.email, 
                         "bio" : request.user.bio})

class FollowListCreateView(generics.ListCreateAPIView):
    serializer_class = FollowSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Follow.objects.filter(follower=self.request.user).select_related("following")

    def perform_create(self, serializer):
        serializer.save(follower=self.request.user)

class UnfollowView(generics.DestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FollowSerializer

    def get_object(self):
        return get_object_or_404(Follow, follower=self.request.user, following_id=self.kwargs['pk'])

class FollowersListView(generics.ListAPIView):
    serializer_class = FollowSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Follow.objects.filter(following=self.request.user).select_related("follower")

class RemoveFollowerView(generics.DestroyAPIView):
    serializer_class = FollowSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return get_object_or_404(Follow, following=self.request.user, follower__id=self.kwargs['pk'])

class ReadingChallengeListCreateView(generics.ListCreateAPIView):
    serializer_class = ReadingChallengeSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return ReadingChallenge.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ReadingChallengeDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ReadingChallengeSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return ReadingChallenge.objects.get(user=self.request.user, pk=self.kwargs['pk'])

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        books_read = UserBook.objects.filter(user=request.user, status='read', updated_at__year = instance.year).count()
        return Response({"id": instance.id, "year": instance.year, "goal": instance.goal, "progress": books_read})

class ActivityFeedView(APIView):
    permission_classes = (IsAuthenticated,)
    def get(self, request):
        following_users = Follow.objects.filter(follower=self.request.user).values_list('following', flat=True)
        user_activity = UserBook.objects.filter(user__in=following_users).select_related("user", "book").order_by("-updated_at")
        data = [{
            'username': entry.user.username,
            'book_title': entry.book.title,
            'status': entry.status,
            'rating': entry.rating,
            'review': entry.review,
            'updated_at': entry.updated_at
        } for entry in user_activity ]

        serializer = ActivitySerializer(data, many=True)
        return Response(serializer.data)


