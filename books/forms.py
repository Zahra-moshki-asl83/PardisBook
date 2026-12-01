from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    """Librarian form for registering / editing a book.

    The stock is derived, not typed: on create available = total; on edit the
    number of copies currently on loan is preserved, so inventory stays consistent.
    """

    class Meta:
        model = Book
        fields = ["title", "author", "publisher", "isbn", "category",
                  "published_year", "total_copies", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._borrowed = 0
        if self.instance.pk:
            self._borrowed = self.instance.total_copies - self.instance.available_copies
        self.fields["total_copies"].widget.attrs["min"] = 1

    def clean_total_copies(self):
        total = self.cleaned_data["total_copies"]
        if total < 1:
            raise forms.ValidationError("تعداد نسخه‌ها باید حداقل ۱ باشد.")
        if total < self._borrowed:
            raise forms.ValidationError(
                f"{self._borrowed} نسخه در حال حاضر امانت داده شده؛ تعداد کل نمی‌تواند کمتر از آن باشد.")
        return total

    def clean(self):
        cleaned = super().clean()
        total = cleaned.get("total_copies")
        if total is not None:
            # must be set before ModelForm._post_clean runs Book.clean()
            self.instance.available_copies = total - self._borrowed
        return cleaned

    def clean_published_year(self):
        year = self.cleaned_data.get("published_year")
        if year is not None and not (1 <= year <= 2100):
            raise forms.ValidationError("سال انتشار معتبر نیست.")
        return year


class BookSearchForm(forms.Form):
    q = forms.CharField(label="جست‌وجو", required=False, max_length=100,
                        widget=forms.TextInput(attrs={"placeholder": "عنوان، نویسنده، ناشر یا موضوع..."}))
    category = forms.ChoiceField(label="موضوع", required=False)
    only_available = forms.BooleanField(label="فقط کتاب‌های موجود", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        cats = (Book.objects.exclude(category="").order_by("category")
                .values_list("category", flat=True).distinct())
        self.fields["category"].choices = [("", "همه موضوع‌ها")] + [(c, c) for c in cats]
