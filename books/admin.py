from django.contrib import admin
from django import forms
from .models import Book

class BookAdminForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = "__all__"

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    form = BookAdminForm
    list_display = ("title", "author", "publisher", "category", "available_copies", "total_copies")
    search_fields = ("title", "author", "publisher", "category", "isbn")
    list_filter = ("category",)
