import json
import urllib
from urllib import request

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

class OpenLibrarySearchView(APIView):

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



# class ActivityFeedView(generics.ListAPIView):
#     serializer_class = ActivitySerializer
#     permission_classes = (IsAuthenticated,)
#
#     def get_queryset(self):
#         followed_users = Follow.objects.filter(following=self.request.user).select_related("followed")
#         return Activity.objects.filter(user_book_user__in=followed_users).select_related("user_book")