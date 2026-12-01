from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from books.models import Book
from .models import Loan, Renewal, Fine

class LoanWorkflowTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.member = User.objects.create_user(username="member_test", password="StrongTestPass123!")
        self.staff = User.objects.create_user(username="staff_test", password="StrongTestPass123!", is_staff=True)
        self.book = Book.objects.create(title="Test Book", author="Author", total_copies=2, available_copies=2)

    def test_member_requests_and_duplicate_is_prevented(self):
        self.client.force_login(self.member)
        url = reverse("loans:request", args=[self.book.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(Loan.objects.filter(user=self.member, book=self.book).count(), 1)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

    def test_staff_approval_return_and_inventory(self):
        loan = Loan.objects.create(user=self.member, book=self.book)
        self.client.force_login(self.staff)
        self.client.post(reverse("loans:decide", args=[loan.pk, "approve"]))
        loan.refresh_from_db(); self.book.refresh_from_db()
        self.assertEqual(loan.status, "active")
        self.assertEqual(self.book.available_copies, 1)
        self.client.post(reverse("loans:decide", args=[loan.pk, "return"]))
        loan.refresh_from_db(); self.book.refresh_from_db()
        self.assertEqual(loan.status, "returned")
        self.assertEqual(self.book.available_copies, 2)
        self.client.post(reverse("loans:decide", args=[loan.pk, "return"]))
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

    def test_member_cannot_manage(self):
        loan = Loan.objects.create(user=self.member, book=self.book)
        self.client.force_login(self.member)
        response = self.client.post(reverse("loans:decide", args=[loan.pk, "approve"]))
        self.assertNotEqual(response.status_code, 200)
        loan.refresh_from_db()
        self.assertEqual(loan.status, "pending")

    def test_renewal_and_fine(self):
        now = timezone.now()
        loan = Loan.objects.create(user=self.member, book=self.book, status="active", loan_date=now-timedelta(days=10), due_date=now+timedelta(days=4))
        self.client.force_login(self.member)
        self.client.post(reverse("loans:renew", args=[loan.pk]))
        self.assertEqual(Renewal.objects.filter(loan=loan, status="pending").count(), 1)
        renewal = loan.renewals.get()
        self.client.force_login(self.staff)
        self.client.post(reverse("loans:decide_renewal", args=[renewal.pk, "approve"]))
        loan.refresh_from_db()
        self.assertEqual(loan.due_date.date(), (now+timedelta(days=11)).date())
        loan.due_date = now-timedelta(days=1)
        loan.save(update_fields=["due_date"])
        self.client.post(reverse("loans:fine", args=[loan.pk]), {"amount": "25000"})
        self.assertEqual(Fine.objects.get(loan=loan).amount, 25000)

    def test_out_of_stock_does_not_create_request(self):
        self.book.available_copies = 0
        self.book.save(update_fields=["available_copies"])
        self.client.force_login(self.member)
        self.client.post(reverse("loans:request", args=[self.book.pk]))
        self.assertFalse(Loan.objects.filter(user=self.member, book=self.book).exists())

    def test_anonymous_cannot_request(self):
        response = self.client.post(reverse("loans:request", args=[self.book.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Loan.objects.exists())

    def test_duplicate_renewal_is_prevented(self):
        now = timezone.now()
        loan = Loan.objects.create(user=self.member, book=self.book, status="active", loan_date=now, due_date=now+timedelta(days=14))
        self.client.force_login(self.member)
        url = reverse("loans:renew", args=[loan.pk])
        self.client.post(url)
        self.client.post(url)
        self.assertEqual(loan.renewals.filter(status="pending").count(), 1)

    def test_staff_cannot_request_member_loan(self):
        self.client.force_login(self.staff)
        self.client.post(reverse("loans:request", args=[self.book.pk]))
        self.assertFalse(Loan.objects.exists())

    def test_get_cannot_change_loan(self):
        loan = Loan.objects.create(user=self.member, book=self.book)
        self.client.force_login(self.staff)
        response = self.client.get(reverse("loans:decide", args=[loan.pk, "approve"]))
        self.assertEqual(response.status_code, 405)
        loan.refresh_from_db()
        self.assertEqual(loan.status, "pending")

    def test_return_rejects_inconsistent_inventory(self):
        now = timezone.now()
        loan = Loan.objects.create(user=self.member, book=self.book, status="active", loan_date=now, due_date=now+timedelta(days=14))
        self.client.force_login(self.staff)
        self.client.post(reverse("loans:decide", args=[loan.pk, "return"]))
        loan.refresh_from_db()
        self.assertEqual(loan.status, "active")

    def test_manage_page_access_levels(self):
        url = reverse("loans:manage")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_my_loans_page_renders_overdue_and_fine(self):
        now = timezone.now()
        loan = Loan.objects.create(user=self.member, book=self.book, status="active",
                                   loan_date=now-timedelta(days=20), due_date=now-timedelta(days=6))
        Fine.objects.create(loan=loan, amount=1000)
        self.client.force_login(self.member)
        response = self.client.get(reverse("loans:mine"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "موعد بازگشت گذشته است")
