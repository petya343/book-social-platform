import json
import urllib
from urllib import request
from urllib.parse import quote_plus

from django.db.models import Q, Count, Avg
from django.shortcuts import render, get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import BookSerializer, UserBookSerializer
from .models import Book, UserBook
from .permissions import IsAdminOrReadOnly


def home(request):
    return render(request, 'home.html', {'title' : 'goodreads'})

class BookListCreateView(generics.ListCreateAPIView):
    serializer_class = BookSerializer
    permission_classes = (IsAdminOrReadOnly,)
    def get_queryset(self):
        queryset = Book.objects.select_related("author").prefetch_related("genres")
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(Q(title__icontains=search) | Q(author__name__icontains=search)
                                       | Q(genres__name__icontains=search))

        return queryset

class BookDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAdminOrReadOnly,)
    queryset = Book.objects.select_related("author").prefetch_related("genres")
    serializer_class = BookSerializer

class UserBookListCreateView(generics.ListCreateAPIView):
    serializer_class = UserBookSerializer
    permission_classes = (IsAuthenticated,)
    def get_queryset(self):
        queryset = UserBook.objects.filter(user=self.request.user).select_related("book")
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        return queryset

    def perform_create(self, serializer):
        book = get_object_or_404(Book, pk=self.kwargs['pk'])
        serializer.save(user=self.request.user, book=book)


class UserBookUpdateView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = UserBookSerializer
    def get_object(self):
        return get_object_or_404(UserBook, user=self.request.user, book_pk=self.kwargs['pk'])

def _ol_fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Goodreads/1.0'})
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.loads(response.read().decode())

class OpenLibraryIsbnSearchView(APIView):

    def get(self, request, isbn):
        try:
            book_data = _ol_fetch(f'https://openlibrary.org/isbn/{isbn}.json')
        except Exception:
            return Response({'detail': 'There is no such book'}, status=status.HTTP_404_NOT_FOUND)

        description = book_data.get('description', '')

        if isinstance(description, dict):
            description = description.get('value', '')

        return Response({
            'title': book_data.get('title', ''),
            'author': book_data.get('author', ''),
            'isbn': isbn,
            'description': description,
            'publish_date': book_data.get('publish_date', ''),
            'already_imported': Book.objects.filter(isbn=isbn).exists()
        })

def get_isbn(searched):
    isbn = searched.replace(' ', '').replace('-', '')
    if isbn.isdigit() and len(isbn) in (10, 13):
        return isbn

    return None

def get_url(searched):

    if isbn:=get_isbn(searched):
        return f'https://openlibrary.org/isbn/{isbn}.json'

    genres = [
        'fantasy',
        'romance',
        'horror',
        'mystery',
        'science fiction',
        'thriller',
        'historical fiction'
    ]

    searched_genres = [genre.strip().lower() for genre in searched.split(',')]
    genres_field = ''
    if all(genre in genres for genre in searched_genres):
        genres_field = ' AND '.join(f'subject:{genre}' for genre in searched_genres)

    if genres_field:
        return f'https://openlibrary.org/search.json?q={quote_plus(genres_field)}'

    return f'https://openlibrary.org/search.json?q={searched.replace(' ', '+')}'


class OpenLibrarySearchView(APIView):

    def get(self, request, searched):

        if not searched:
            return Response({'detail': 'No search term'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     data = _ol_fetch(f'https://openlibrary.org/search.json?q={searched.replace(' ', '+')})')
        # except Exception:
        #     return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        try:
            data = _ol_fetch(get_url(searched))
        except Exception:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        result = []

        if isbn:=get_isbn(searched):

            description = data.get('description', '')

            if isinstance(description, dict):
                description = description.get('value', '')

            return Response({
                'title': data.get('title', ''),
                'author': data.get('author', ''),
                'isbn': isbn,
                'description': description,
                'publish_date': data.get('publish_date', ''),
                'already_imported': Book.objects.filter(isbn=isbn).exists()
            })

        for book in data.get('docs', []):
            isbn = book.get('isbn', '')

            result.append({
                'title': book.get('title', ''),
                'author': book.get('author_name', ''),
                'isbn': isbn,
                'cover': book.get('cover_i', ''),
                'description': book.get('description', ''),
                'publish_date': book.get('first_publish_year', ''),
                'already_imported': Book.objects.filter(isbn=isbn).exists() if isbn else False
            })

        return Response({
            'total': data.get('numFound', 0),
            'results': result
        })


# class ActivityFeedView(generics.ListAPIView):
#     serializer_class = ActivitySerializer
#     permission_classes = (IsAuthenticated,)
#
#     def get_queryset(self):
#         followed_users = Follow.objects.filter(following=self.request.user).select_related("followed")
#         return Activity.objects.filter(user_book_user__in=followed_users).select_related("user_book")