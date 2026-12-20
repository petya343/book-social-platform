from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from users.models import User, ReadingChallenge, Follow

admin.site.register(User, UserAdmin)
admin.site.register(Follow)
admin.site.register(ReadingChallenge)

# Register your models here.
