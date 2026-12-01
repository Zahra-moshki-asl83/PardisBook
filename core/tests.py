from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from books.models import Book
from loans.models import Loan


class SeedAndPagesTests(TestCase):
    def test_seed_demo_is_idempotent_and_consistent(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Book.objects.count(), 12)
        self.assertEqual(Loan.objects.count(), 4)
        for b in Book.objects.all():
            active = b.loans.filter(status="active").count()
            self.assertEqual(b.available_copies, b.total_copies - active)
            b.full_clean()

    def test_public_pages_render(self):
        call_command("seed_demo", verbosity=0)
        book = Book.objects.first()
        for url in (reverse("core:home"), reverse("books:list"), reverse("books:detail", args=[book.pk]),
                    reverse("accounts:login"), reverse("accounts:register")):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_staff_pages_render_with_seed(self):
        call_command("seed_demo", verbosity=0)
        self.client.login(username="librarian", password="Demo12345!pass")
        for name in ("loans:manage", "accounts:members", "books:create"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
