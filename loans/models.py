from django.conf import settings
from django.db import models
from django.db.models import Q

class LoanManager(models.Manager):
    def active(self):
        return self.filter(status="active")
    def pending(self):
        return self.filter(status="pending")

class Loan(models.Model):
    STATUS = [("pending", "در انتظار تأیید"), ("active", "فعال"), ("returned", "بازگشت داده شده"), ("rejected", "رد شده")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="library_loans")
    book = models.ForeignKey("books.Book", on_delete=models.PROTECT, related_name="loans")
    requested_at = models.DateTimeField(auto_now_add=True)
    loan_date = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    return_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default="pending")
    objects = LoanManager()
    class Meta:
        ordering = ["-requested_at"]
        constraints = [models.UniqueConstraint(fields=["user", "book"], condition=Q(status__in=["pending", "active"]), name="one_open_loan_per_user_book")]
    def __str__(self):
        return f"{self.user} / {self.book} / {self.get_status_display()}"

class Renewal(models.Model):
    STATUS = [("pending", "در انتظار"), ("approved", "تأیید"), ("rejected", "رد")]
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name="renewals")
    requested_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=STATUS, default="pending")
    class Meta:
        constraints = [models.UniqueConstraint(fields=["loan"], condition=Q(status="pending"), name="one_pending_renewal_per_loan")]

class Fine(models.Model):
    loan = models.OneToOneField(Loan, on_delete=models.PROTECT, related_name="fine")
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_paid = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.loan_id}: {self.amount}"
