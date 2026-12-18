from django.urls import path
from .views import BookList, BookDetail, AuthorList, AuthorDetail, PublisherList, PublisherDetail, ReviewList

urlpatterns = [
    path('books/', BookList.as_view(), name='book-list'),
    path('books/<int:pk>/', BookDetail.as_view(), name='book-detail'),
    path('authors/', AuthorList.as_view(), name='author-list'),
    path('authors/<int:pk>/', AuthorDetail.as_view(), name='author-detail'),
    path('publishers/', PublisherList.as_view(), name='publisher-list'),
    path('publishers/<int:pk>/', PublisherDetail.as_view(), name='publisher-detail'),
    path('reviews/', ReviewList.as_view(), name='review-list'),
]
