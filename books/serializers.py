from rest_framework import serializers
from .models import Author, Genre, Book, UserBook


class AuthorSerializer(serializers.ModelSerializer):

    class Meta:
        model = Author
        fields = ('id', 'name')

class GenreSerializer(serializers.ModelSerializer):

    class Meta:
        model = Genre
        fields = ('id', 'name')

class BookSerializer(serializers.ModelSerializer):

    author = AuthorSerializer(read_only=True)
    author_id = serializers.PrimaryKeyRelatedField(queryset=Author.objects.all(), source='author', write_only=True)
    genre = GenreSerializer(read_only=True)

    class Meta:
        model = Book
        fields = ('id', 'title', 'description', 'author', 'author_id', 'genre',
                  'publish_date', 'isbn', 'cover_image')

class UserBookSerializer(serializers.ModelSerializer):

    book = BookSerializer(read_only=True)
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = UserBook
        fields = ('id', 'book', 'user', 'status', 'rating', 'review', 'created_at', 'updated_at')
        read_only_fields = ('user', 'created_at', 'updated_at')

    def validate_rating(self, value):
        valid = []
        for x in range(4, 21):
            valid.append(x * 0.25)

        if value not in valid and value is not None:
            raise serializers.ValidationError({'rating': 'Rating must be between 1 and 5'})

        return value



