from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

class BookQuerySet(models.QuerySet):
    def available(self):
        return self.filter(available_copies__gt=0)

class Book(models.Model):
    title = models.CharField("عنوان کتاب", max_length=200)
    author = models.CharField("نویسنده", max_length=160)
    publisher = models.CharField("ناشر", max_length=160, blank=True)
    isbn = models.CharField("شابک", max_length=20, blank=True)
    category = models.CharField("دسته‌بندی", max_length=100, blank=True)
    published_year = models.PositiveIntegerField("سال انتشار", null=True, blank=True)
    total_copies = models.PositiveIntegerField("تعداد کل نسخه‌ها", default=1)
    available_copies = models.PositiveIntegerField("نسخه‌های موجود", default=1)
    description = models.TextField("توضیحات", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ["title"]
        verbose_name = "کتاب"
        verbose_name_plural = "کتاب‌ها"
        constraints = [
            models.CheckConstraint(condition=Q(available_copies__lte=F("total_copies")), name="book_available_lte_total"),
            models.UniqueConstraint(fields=["isbn"], condition=~Q(isbn=""), name="unique_nonempty_book_isbn"),
        ]

    def clean(self):
        super().clean()
        if self.available_copies > self.total_copies:
            raise ValidationError({"available_copies": "موجودی نمی‌تواند بیشتر از تعداد کل باشد."})
        if self.isbn:
            normalized = self.isbn.replace("-", "").replace(" ", "")
            if not normalized.isascii() or len(normalized) not in (10, 13) or not (normalized.isdigit() if len(normalized) == 13 else normalized[:9].isdigit() and (normalized[-1].isdigit() or normalized[-1].upper() == "X")):
                raise ValidationError({"isbn": "شابک باید ۱۰ یا ۱۳ رقم باشد."})
            if normalized[:9].isdigit() and len(normalized) == 10:
                check = (11 - sum((10-i)*int(x) for i,x in enumerate(normalized[:9])) % 11) % 11
                expected = "X" if check == 10 else str(check)
                if expected != normalized[-1].upper():
                    raise ValidationError({"isbn": "رقم کنترل شابک نامعتبر است."})
            if len(normalized) == 13:
                expected = str((-sum(int(x)*(1 if i%2 == 0 else 3) for i,x in enumerate(normalized[:12]))) % 10)
                if expected != normalized[-1]:
                    raise ValidationError({"isbn": "رقم کنترل شابک نامعتبر است."})
            if Book.objects.exclude(pk=self.pk).filter(isbn=normalized).exists():
                raise ValidationError({"isbn": "این شابک قبلاً ثبت شده است."})
            self.isbn = normalized

    def __str__(self):
        return f"{self.title} — {self.author}"
