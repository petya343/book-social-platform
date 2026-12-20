from django.contrib import admin
from books.models import Book, Genre, Author, UserBook

admin.site.register(Book)
admin.site.register(Author)
admin.site.register(Genre)
admin.site.register(UserBook)
# Register your models here.
