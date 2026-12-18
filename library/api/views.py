from django.db.models import Q
from rest_framework import generics

from .models import Author, Book, Publisher, Review
from .permissions import IsAdminOrReadOnly
from .serializers import AuthorSerializer, BookSerializer, PublisherSerializer, ReviewSerializer

BOOK_ORDER = {
    "price_asc": "price",
    "price_desc": "-price",
    "popularity": "-popularity",
    "genre": "genre",
}


class BookList(generics.ListCreateAPIView):
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        # select_related: one query for a page of books, not one more per author and publisher
        books = Book.objects.select_related("author", "publisher")
        params = self.request.query_params
        if search := params.get("search"):
            books = books.filter(Q(title__icontains=search) | Q(author__name__icontains=search))
        if genre := params.get("genre"):
            books = books.filter(genre__iexact=genre)
        if publisher := params.get("publisher"):
            books = books.filter(publisher__name__icontains=publisher)
        # An unknown sort falls back to the default; id makes the pages stable
        return books.order_by(BOOK_ORDER.get(params.get("sort"), "title"), "id")


class BookDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.select_related("author", "publisher")
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]


class AuthorList(generics.ListCreateAPIView):
    queryset = Author.objects.order_by("name", "id")
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]


class AuthorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]


class PublisherList(generics.ListCreateAPIView):
    queryset = Publisher.objects.order_by("name", "id")
    serializer_class = PublisherSerializer
    permission_classes = [IsAdminOrReadOnly]


class PublisherDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    permission_classes = [IsAdminOrReadOnly]


class ReviewList(generics.ListAPIView):
    queryset = Review.objects.order_by("id")
    serializer_class = ReviewSerializer
