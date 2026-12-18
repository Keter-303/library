from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User

from .models import Author, Book, Publisher, Review


class CatalogueTest(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.knuth = Author.objects.create(name="Donald Knuth")
        cls.fowler = Author.objects.create(name="Martin Fowler")
        cls.publisher = Publisher.objects.create(name="Addison-Wesley")
        cls.algorithms = cls.book("The Art of Computer Programming", cls.knuth, "Algorithms", 85, 95)
        cls.refactoring = cls.book("Refactoring", cls.fowler, "Engineering", 55, 99)
        cls.reader = User.objects.create_user("reader", "reader@example.com", "a-long-password")
        cls.admin = User.objects.create_superuser("admin", "admin@example.com", "a-long-password")

    @classmethod
    def book(cls, title, author, genre, price, popularity):
        return Book.objects.create(
            title=title,
            description="...",
            author=author,
            publisher=cls.publisher,
            genre=genre,
            price=price,
            popularity=popularity,
        )

    def titles(self, **params):
        response = self.client.get(reverse("book-list"), params)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return [book["title"] for book in response.data["results"]]

    def new_book(self, **changes):
        return {
            "title": "Literate Programming",
            "description": "Essays",
            "author_id": self.knuth.pk,
            "publisher_id": self.publisher.pk,
            "genre": "Essays",
            "price": "40.00",
            **changes,
        }

    def test_anyone_can_read_books(self):
        self.assertEqual(len(self.titles()), 2)

    def test_search_looks_at_titles_and_authors(self):
        self.assertEqual(self.titles(search="refactor"), ["Refactoring"])
        self.assertEqual(self.titles(search="knuth"), ["The Art of Computer Programming"])
        self.assertEqual(self.titles(search="nothing like this"), [])

    def test_filters(self):
        self.assertEqual(self.titles(genre="algorithms"), ["The Art of Computer Programming"])
        self.assertEqual(len(self.titles(publisher="addison")), 2)

    def test_sorting(self):
        self.assertEqual(self.titles(sort="price_asc")[0], "Refactoring")
        self.assertEqual(self.titles(sort="price_desc")[0], "The Art of Computer Programming")
        self.assertEqual(self.titles(sort="popularity")[0], "Refactoring")
        self.assertEqual(self.titles(sort="unknown")[0], "Refactoring")  # by title

    def test_a_list_takes_a_fixed_number_of_queries(self):
        with self.assertNumQueries(2):  # the count and the page
            self.titles()

    def test_missing_objects_are_404(self):
        for name in ("book-detail", "author-detail", "publisher-detail"):
            response = self.client.get(reverse(name, args=[999]))
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, name)

    def test_only_staff_can_change_books(self):
        url = reverse("book-detail", args=[self.refactoring.pk])
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_403_FORBIDDEN)
        response = self.client.post(reverse("book-list"), self.new_book())
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Book.objects.count(), 2)

    def test_staff_creates_updates_and_deletes_a_book(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(reverse("book-list"), self.new_book())
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["author"]["name"], "Donald Knuth")
        url = reverse("book-detail", args=[response.data["id"]])
        self.assertEqual(self.client.patch(url, {"price": "10.00"}).data["price"], "10.00")
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_204_NO_CONTENT)

    def test_a_book_needs_an_existing_author(self):
        self.client.force_authenticate(self.admin)
        response = self.client.post(reverse("book-list"), self.new_book(author_id=999))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("author_id", response.data)

    def test_reviews(self):
        Review.objects.create(book=self.refactoring, text="Worth reading twice")
        response = self.client.get(reverse("review-list"))
        self.assertEqual(response.data["results"][0]["text"], "Worth reading twice")
