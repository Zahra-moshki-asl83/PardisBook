from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("books", "0003_unique_nonempty_isbn")]
    operations = [
        migrations.AddField(
            model_name="book",
            name="publisher",
            field=models.CharField(blank=True, max_length=160, verbose_name="ناشر"),
        ),
    ]
