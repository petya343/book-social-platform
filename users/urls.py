from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, ProfileView, FollowListCreateView, UnfollowView, ActivityFeedView, FollowersListView, \
    RemoveFollowerView, ReadingChallengeListCreateView, ReadingChallengeDetailView

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("login/", TokenObtainPairView.as_view()),
    path("token/refresh/", TokenRefreshView.as_view()),
    path("profile/", ProfileView.as_view()),
    path("follow/", FollowListCreateView.as_view()),
    path("follow/<int:pk>/", UnfollowView.as_view()),
    path("followers/", FollowersListView.as_view()),
    path("followers/<int:pk>/", RemoveFollowerView.as_view()),
    path("reading-challenge/", ReadingChallengeListCreateView.as_view()),
    path("reading-challenge/<int:pk>/", ReadingChallengeDetailView.as_view()),
    path("activity-feed/", ActivityFeedView.as_view()),

]