from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("api/books/", views.BookListCreateView.as_view(), name="books_list"),
    path("api/books/<int:pk>/", views.BookDetailView.as_view(), name="books_detail"),
    path("api/my-books/<int:pk>/", views.UserBookListCreateView.as_view(), name="my_books"),
    path("api/my-books/<int:pk>/update", views.UserBookUpdateView.as_view(), name="my_books_update"),
    path('api/books/search/isbn/<str:isbn>/', views.OpenLibraryIsbnSearchView.as_view(), name='search_books_by_isbn'),
    path('api/search/<str:searched>', views.OpenLibrarySearchView.as_view(), name='search_books'),
]