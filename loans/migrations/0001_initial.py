from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ("books", "0002_book_inventory_constraint")]
    operations = [
        migrations.CreateModel(name="Loan", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("requested_at", models.DateTimeField(auto_now_add=True)), ("loan_date", models.DateTimeField(blank=True, null=True)), ("due_date", models.DateTimeField(blank=True, null=True)), ("return_date", models.DateTimeField(blank=True, null=True)), ("status", models.CharField(choices=[("pending", "در انتظار تأیید"), ("active", "فعال"), ("returned", "بازگشت داده شده"), ("rejected", "رد شده")], default="pending", max_length=12)), ("book", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="loans", to="books.book")), ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="library_loans", to=settings.AUTH_USER_MODEL))], options={"ordering": ["-requested_at"]}),
        migrations.CreateModel(name="Renewal", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("requested_at", models.DateTimeField(auto_now_add=True)), ("status", models.CharField(choices=[("pending", "در انتظار"), ("approved", "تأیید"), ("rejected", "رد")], default="pending", max_length=12)), ("loan", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="renewals", to="loans.loan"))]),
        migrations.CreateModel(name="Fine", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("amount", models.DecimalField(decimal_places=2, default=0, max_digits=10)), ("is_paid", models.BooleanField(default=False)), ("loan", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="fine", to="loans.loan"))]),
        migrations.AddConstraint(model_name="loan", constraint=models.UniqueConstraint(condition=models.Q(status__in=["pending", "active"]), fields=("user", "book"), name="one_open_loan_per_user_book")),
        migrations.AddConstraint(model_name="renewal", constraint=models.UniqueConstraint(condition=models.Q(status="pending"), fields=("loan",), name="one_pending_renewal_per_loan")),
    ]
