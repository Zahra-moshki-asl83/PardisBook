from django.db import migrations, models
from django.db.models import Q

def check_existing_isbns(apps, schema_editor):
    Book = apps.get_model("books", "Book")
    seen = set()
    for book in Book.objects.exclude(isbn="").order_by("pk").iterator():
        normalized = book.isbn.replace("-", "").replace(" ", "").upper()
        if normalized in seen:
            raise RuntimeError("Duplicate ISBN values exist. Resolve them before applying migration 0003.")
        seen.add(normalized)
        if book.isbn != normalized:
            Book.objects.filter(pk=book.pk).update(isbn=normalized)

class Migration(migrations.Migration):
    dependencies = [("books", "0002_book_inventory_constraint")]
    operations = [
        migrations.RunPython(check_existing_isbns, migrations.RunPython.noop),
        migrations.AddConstraint(model_name="book", constraint=models.UniqueConstraint(fields=["isbn"], condition=~Q(isbn=""), name="unique_nonempty_book_isbn")),
    ]
