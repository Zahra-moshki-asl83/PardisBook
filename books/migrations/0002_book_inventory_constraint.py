from django.db import migrations, models
from django.db.models import F, Q

class Migration(migrations.Migration):
    dependencies = [("books", "0001_initial")]
    operations = [migrations.AddConstraint(model_name="book", constraint=models.CheckConstraint(condition=Q(available_copies__lte=F("total_copies")), name="book_available_lte_total"))]
