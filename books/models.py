from datetime import timezone, date

from django.db import models
from django.conf import settings

class Author(models.Model):
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.name
 
class Genre(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
 
class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    genres = models.ManyToManyField(Genre, related_name="books")
    cover_image = models.ImageField(upload_to="books/covers", blank=True)
    isbn = models.CharField(max_length=13, unique=True, null=True, blank=True)
    publish_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title

class UserBook(models.Model):
    STATUS_CHOICES = (
        ('to_read', 'To Read'),
        ('reading', 'Reading'),
        ('read', 'Read'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="user_books")
    status = models.CharField(choices=STATUS_CHOICES, max_length=20)
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    review = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = (('user', 'book'),)
        constraints = [
                    models.CheckConstraint(condition =
                                           models.Q(rating__isnull=True) |
                                           models.Q(rating__in = [1.00, 1.25, 1.50, 1.75,
                                                                2.00, 2.25, 2.50, 2.75,
                                                                3.00, 3.25, 3.50, 3.75,
                                                                4.00, 4.25, 4.50, 4.75,
                                                                5.00]), name="valid_rating")]







# class Review(models.Model):
#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
#     book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
#     text = models.TextField(blank=True)
#     rating = models.DecimalField(max_digits=3, decimal_places=2)
#     created = models.DateField(auto_now_add=True)
#
#     class Meta:
#         constraints = [
#             models.UniqueConstraint(fields = ["user","book"], name="unique_user_book_review"),
#             models.CheckConstraint(condition =
#                                    models.Q(rating__in = [1.00, 1.25, 1.50, 1.75,
#                                                         2.00, 2.25, 2.50, 2.75,
#                                                         3.00, 3.25, 3.50, 3.75,
#                                                         4.00, 4.25, 4.50, 4.75,
#                                                         5.00]), name="valid_rating")
#         ]
#
#     def __str__(self):
#         return f"{self.user}: {self.book}, {self.rating}"
#
# class ReadingList(models.Model):
#     name = models.CharField(max_length=100)
#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reading_lists")
#     public = models.BooleanField(default=True)
#     books = models.ManyToManyField(Book, related_name="reading_lists", blank=True)
#
#     def __str__(self):
#         return f"{self.user}: {self.name}"



