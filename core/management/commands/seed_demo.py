"""Idempotent demo/test data:  python manage.py seed_demo

Creates a librarian, members, books, and loans in every state (pending, active,
overdue + fine, returned, renewal request) with consistent inventory.
Passwords are demo-only; never use this command in production.
"""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from books.models import Book
from loans.models import Fine, Loan, Renewal

DEMO_PASSWORD = "Demo12345!pass"


def isbn13(body9: str) -> str:
    digits = "978" + body9
    check = (-sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits))) % 10
    return digits + str(check)


BOOKS = [
    ("کلیدر", "محمود دولت‌آبادی", "فرهنگ معاصر", "رمان", 1357, 3),
    ("سووشون", "سیمین دانشور", "خوارزمی", "رمان", 1348, 2),
    ("بوف کور", "صادق هدایت", "جاویدان", "رمان", 1315, 2),
    ("شازده کوچولو", "آنتوان دو سنت‌اگزوپری", "نشر نو", "ادبیات کودک", 1943, 4),
    ("سرگذشت ندیمه", "مارگارت اتوود", "نیلوفر", "رمان", 1985, 1),
    ("تاریخ بیهقی", "ابوالفضل بیهقی", "هرمس", "تاریخ", 1050, 2),
    ("مبانی الگوریتم‌ها", "توماس کورمن", "دانشگاه تهران", "کامپیوتر", 2009, 3),
    ("آموزش جنگو", "جان‌دو", "پردیس", "کامپیوتر", 2022, 2),
    ("طراحی پایگاه داده", "ابراهیم صادقی", "علمی", "کامپیوتر", 2018, 2),
    ("هوش مصنوعی مدرن", "استوارت راسل", "نص", "کامپیوتر", 2020, 1),
    ("جامعه‌شناسی ایران", "غلامعباس توسلی", "سمت", "علوم اجتماعی", 1380, 2),
    ("فیزیک عمومی", "هالیدی", "مرکز نشر دانشگاهی", "علوم پایه", 2012, 3),
]


class Command(BaseCommand):
    help = "Create demo data (librarian, members, books, loans)."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        lib, _ = User.objects.get_or_create(username="librarian", defaults={
            "first_name": "مریم", "last_name": "کتابدار", "email": "librarian@example.com", "is_staff": True})
        members = []
        for i, (fn, ln) in enumerate([("علی", "رضایی"), ("سارا", "احمدی"), ("رضا", "محمدی"), ("نگار", "کریمی")], 1):
            u, _ = User.objects.get_or_create(username=f"member{i}", defaults={
                "first_name": fn, "last_name": ln, "email": f"member{i}@example.com"})
            members.append(u)
        for u in [lib] + members:
            u.set_password(DEMO_PASSWORD)
            u.save()

        books = []
        for n, (title, author, pub, cat, year, copies) in enumerate(BOOKS, 1):
            book, _ = Book.objects.get_or_create(title=title, defaults={
                "author": author, "publisher": pub, "category": cat, "published_year": year,
                "total_copies": copies, "available_copies": copies,
                "isbn": isbn13(f"{600000000 + n * 137:09d}"),
                "description": f"کتاب «{title}» نوشته {author}."})
            books.append(book)

        if not Loan.objects.exists():
            now = timezone.now()
            m1, m2, m3, m4 = members
            self._loan(m1, books[0], "pending")
            self._loan(m2, books[1], "active", now - timedelta(days=3))
            self._loan(m3, books[2], "active", now - timedelta(days=30))  # overdue
            late = Loan.objects.get(user=m3, book=books[2])
            Fine.objects.create(loan=late, amount=Decimal("32000"))
            self._loan(m4, books[3], "returned", now - timedelta(days=20))
            Renewal.objects.create(loan=Loan.objects.get(user=m2, book=books[1]))

        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready. Librarian: librarian / {DEMO_PASSWORD}  |  Members: member1..member4 / {DEMO_PASSWORD}"))

    def _loan(self, user, book, status, loan_date=None):
        loan = Loan.objects.create(user=user, book=book, status=status)
        if status in ("active", "returned"):
            loan.loan_date = loan_date
            loan.due_date = loan_date + timedelta(days=14)
            if status == "returned":
                loan.return_date = loan_date + timedelta(days=10)
            else:
                Book.objects.filter(pk=book.pk).update(available_copies=book.available_copies - 1)
                book.available_copies -= 1
            loan.save()
