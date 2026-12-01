from django.test import TestCase
from django.db import IntegrityError, transaction
from .models import Book

class BookTests(TestCase):
    def test_available_manager(self):
        Book.objects.create(title="Available", author="A", total_copies=1, available_copies=1)
        Book.objects.create(title="Unavailable", author="B", total_copies=1, available_copies=0)
        self.assertEqual(Book.objects.available().count(), 1)

    def test_inventory_constraint(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Book.objects.create(title="Invalid", author="A", total_copies=1, available_copies=2)

    def test_invalid_isbn_fails_validation(self):
        from django.core.exceptions import ValidationError
        book = Book(title="ISBN test", author="A", isbn="12345")
        with self.assertRaises(ValidationError):
            book.full_clean()

    def test_duplicate_isbn_fails_validation(self):
        from django.core.exceptions import ValidationError
        Book.objects.create(title="First", author="A", isbn="0306406152")
        book = Book(title="Second", author="B", isbn="0306406152")
        with self.assertRaises(ValidationError):
            book.full_clean()

    def test_database_rejects_duplicate_nonempty_isbn(self):
        Book.objects.create(title="First", author="A", isbn="0306406152")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Book.objects.create(title="Second", author="B", isbn="0306406152")

    def test_multiple_blank_isbns_allowed(self):
        Book.objects.create(title="First", author="A", isbn="")
        Book.objects.create(title="Second", author="B", isbn="")


class BookFormAndViewTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        self.member = User.objects.create_user("m", password="StrongTestPass123!")
        self.staff = User.objects.create_user("s", password="StrongTestPass123!", is_staff=True)
        self.data = {"title": "T", "author": "A", "publisher": "P", "isbn": "978-0-306-40615-7",
                     "category": "C", "published_year": 2020, "total_copies": 3, "description": ""}

    def test_form_create_sets_available_equal_total(self):
        from .forms import BookForm
        form = BookForm(self.data)
        self.assertTrue(form.is_valid(), form.errors)
        book = form.save()
        self.assertEqual((book.total_copies, book.available_copies), (3, 3))
        self.assertEqual(book.isbn, "9780306406157")

    def test_form_edit_keeps_borrowed_count(self):
        from .forms import BookForm
        book = Book.objects.create(title="T", author="A", total_copies=3, available_copies=1)
        form = BookForm({**self.data, "isbn": "", "total_copies": 5}, instance=book)
        self.assertTrue(form.is_valid(), form.errors)
        book = form.save()
        self.assertEqual((book.total_copies, book.available_copies), (5, 3))
        bad = BookForm({**self.data, "isbn": "", "total_copies": 1}, instance=book)
        self.assertFalse(bad.is_valid())
        self.assertIn("total_copies", bad.errors)

    def test_form_rejects_bad_isbn(self):
        from .forms import BookForm
        self.assertFalse(BookForm({**self.data, "isbn": "12345"}).is_valid())

    def test_member_cannot_create_book(self):
        from django.urls import reverse
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse("books:create")).status_code, 403)
        self.client.post(reverse("books:create"), self.data)
        self.assertFalse(Book.objects.exists())

    def test_anonymous_redirected_to_login(self):
        from django.urls import reverse
        self.assertEqual(self.client.get(reverse("books:create")).status_code, 302)

    def test_staff_creates_and_edits_book(self):
        from django.urls import reverse
        self.client.force_login(self.staff)
        r = self.client.post(reverse("books:create"), self.data)
        book = Book.objects.get()
        self.assertRedirects(r, reverse("books:detail", args=[book.pk]))
        self.client.post(reverse("books:update", args=[book.pk]), {**self.data, "title": "New"})
        book.refresh_from_db()
        self.assertEqual(book.title, "New")

    def test_search_filters(self):
        from django.urls import reverse
        Book.objects.create(title="Django", author="X", publisher="Pub", category="CS", total_copies=1, available_copies=1)
        Book.objects.create(title="Novel", author="Y", category="Lit", total_copies=1, available_copies=0)
        url = reverse("books:list")
        self.assertEqual(len(self.client.get(url, {"q": "django"}).context["books"]), 1)
        self.assertEqual(len(self.client.get(url, {"q": "Pub"}).context["books"]), 1)
        self.assertEqual(len(self.client.get(url, {"category": "Lit"}).context["books"]), 1)
        self.assertEqual(len(self.client.get(url, {"only_available": "on"}).context["books"]), 1)

    def test_delete_requires_post_and_staff(self):
        from django.urls import reverse
        book = Book.objects.create(title="D", author="A")
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("books:delete", args=[book.pk])).status_code, 405)
        self.client.post(reverse("books:delete", args=[book.pk]))
        self.assertFalse(Book.objects.exists())

    def test_staff_detail_page_has_no_loan_request_form(self):
        from django.urls import reverse
        book = Book.objects.create(title="R", author="A", total_copies=1, available_copies=1)
        url = reverse("books:detail", args=[book.pk])
        self.client.force_login(self.staff)
        self.assertNotContains(self.client.get(url), reverse("loans:request", args=[book.pk]))
        self.client.force_login(self.member)
        self.assertContains(self.client.get(url), reverse("loans:request", args=[book.pk]))
