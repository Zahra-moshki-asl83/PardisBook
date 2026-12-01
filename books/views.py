from django.contrib import messages
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.decorators import librarian_required
from .forms import BookForm, BookSearchForm
from .models import Book


def book_list(request):
    form = BookSearchForm(request.GET or None)
    books = Book.objects.all()
    query = ""
    if form.is_valid():
        query = form.cleaned_data["q"].strip()
        if query:
            books = books.filter(
                Q(title__icontains=query) | Q(author__icontains=query)
                | Q(publisher__icontains=query) | Q(category__icontains=query)
                | Q(isbn__icontains=query.replace("-", "").replace(" ", ""))
            )
        if form.cleaned_data["category"]:
            books = books.filter(category=form.cleaned_data["category"])
        if form.cleaned_data["only_available"]:
            books = books.available()
    return render(request, "books/book_list.html", {"books": books, "query": query, "form": form})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "books/book_detail.html", {"book": book})


@librarian_required
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save()
        messages.success(request, "کتاب با موفقیت ثبت شد.")
        return redirect("books:detail", pk=book.pk)
    return render(request, "books/book_form.html", {"form": form, "title": "ثبت کتاب جدید"})


@librarian_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "اطلاعات کتاب ویرایش شد.")
        return redirect("books:detail", pk=book.pk)
    return render(request, "books/book_form.html", {"form": form, "title": "ویرایش کتاب", "book": book})


@librarian_required
@require_POST
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    try:
        book.delete()
        messages.success(request, "کتاب حذف شد.")
    except ProtectedError:
        messages.error(request, "این کتاب سابقه امانت دارد و قابل حذف نیست.")
        return redirect("books:detail", pk=pk)
    return redirect("books:list")
