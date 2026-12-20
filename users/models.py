from datetime import date

from django.db import models
from django.contrib.auth.models import AbstractUser

from django.conf import settings

# Create your models here.
class User(AbstractUser):
    bio = models.TextField(blank=True)
    profilePicture = models.ImageField(upload_to="users/%Y/%m", blank=True)

class Follow(models.Model):
    follower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                  related_name="following")
    following = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                 related_name="followers")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('follower', 'following'),)
        constraints = [
                    models.CheckConstraint(condition = ~models.Q(following=models.F('follower')),
                                           name='prevent_self_follow')
        ]

class ReadingChallenge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reading_challenge")
    goal = models.IntegerField(null=True, blank=True)
    year = models.PositiveIntegerField()

    class Meta:
        unique_together = (('user', 'year'),)
        constraints = [
                    models.CheckConstraint(condition = models.Q(goal__isnull=True) |
                                                       models.Q(goal__gte=1),
                                                                name="valid_challenge"),
                    # models.CheckConstraint(condition = (models.Q(year__isnull=True, goal__isnull=True) |
                    #                                    models.Q(year__isnull=False, goal__isnull=False)),
                    #                                             name='year_and_goal_together')
        ]

# class Activity(models.Model):
#     ACTION_CHOICES = (
#         ('added', 'Added a book'),
#         ('status_changed', 'Changed reading status'),
#         ('rated', 'Rated a book'),
#         ('reviewed', 'Reviewed a book'),
#     )
#     user_book = models.ForeignKey(UserBook, on_delete=models.CASCADE, related_name='activities')
#     action = models.CharField(max_length=20, choices=ACTION_CHOICES)
#     created_at = models.DateTimeField(auto_now_add=True)
#
#     class Meta:
#         ordering = ['-created_at']
