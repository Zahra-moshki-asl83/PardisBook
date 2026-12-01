from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from books.models import Book
from core.decorators import librarian_required
from .forms import FineForm, LoanFilterForm
from .models import Fine, Loan, Renewal

@login_required
def my_loans(request):
    return render(request, "loans/my_loans.html", {"loans": Loan.objects.filter(user=request.user).select_related("book", "fine").prefetch_related("renewals"), "now": timezone.now()})

@login_required
@require_POST
def request_loan(request, book_id):
    if request.user.is_staff:
        messages.error(request, "حساب کتابدار نمی‌تواند درخواست امانت عضو ثبت کند.")
        return redirect("books:detail", pk=book_id)
    book = get_object_or_404(Book, pk=book_id)
    try:
        with transaction.atomic():
            book = Book.objects.select_for_update().get(pk=book.pk)
            if book.available_copies == 0:
                messages.error(request, "این کتاب فعلاً موجود نیست.")
            elif Loan.objects.filter(user=request.user, book=book, status__in=["pending", "active"]).exists():
                messages.warning(request, "برای این کتاب درخواست یا امانت باز دارید.")
            else:
                Loan.objects.create(user=request.user, book=book)
                messages.success(request, "درخواست امانت ثبت شد و منتظر تأیید کتابدار است.")
    except IntegrityError:
        messages.warning(request, "درخواست تکراری ثبت نشد.")
    return redirect("loans:mine")

@login_required
@require_POST
def request_renewal(request, pk):
    with transaction.atomic():
        loan = get_object_or_404(Loan.objects.select_for_update(), pk=pk, user=request.user)
        if loan.status != "active" or loan.due_date is None or loan.due_date < timezone.now():
            messages.error(request, "امکان درخواست تمدید برای این امانت وجود ندارد.")
        elif loan.renewals.filter(status="pending").exists():
            messages.warning(request, "درخواست تمدید در انتظار بررسی است.")
        else:
            Renewal.objects.create(loan=loan)
            messages.success(request, "درخواست تمدید ثبت شد.")
    return redirect("loans:mine")

@librarian_required
def manage(request):
    form = LoanFilterForm(request.GET or None)
    loans = Loan.objects.select_related("book", "user").all()
    if form.is_valid():
        q, status = form.cleaned_data["q"].strip(), form.cleaned_data["status"]
        if q:
            loans = loans.filter(Q(book__title__icontains=q) | Q(user__username__icontains=q))
        if status:
            loans = loans.filter(status=status)
    renewals = Renewal.objects.filter(status="pending").select_related("loan__user", "loan__book")
    return render(request, "loans/manage.html", {"loans": loans, "renewals": renewals, "form": form})


@librarian_required
@require_POST
def decide(request, pk, action):
    with transaction.atomic():
        loan = get_object_or_404(Loan.objects.select_for_update(), pk=pk)
        book = Book.objects.select_for_update().get(pk=loan.book_id)
        if action not in ("approve", "reject", "return"):
            messages.error(request, "عملیات نامعتبر است.")
        elif action == "approve" and loan.status == "pending":
            changed = Book.objects.filter(pk=book.pk, available_copies__gt=0).update(available_copies=F("available_copies") - 1)
            if changed:
                loan.status = "active"; loan.loan_date = timezone.now(); loan.due_date = loan.loan_date + timedelta(days=14)
                loan.save(update_fields=["status", "loan_date", "due_date"])
                messages.success(request, "امانت تأیید شد.")
            else: messages.error(request, "موجودی کتاب کافی نیست.")
        elif action == "reject" and loan.status == "pending":
            loan.status = "rejected"; loan.save(update_fields=["status"])
            messages.success(request, "درخواست امانت رد شد.")
        elif action == "return" and loan.status == "active":
            updated = Book.objects.filter(pk=book.pk, available_copies__lt=F("total_copies")).update(available_copies=F("available_copies") + 1)
            if not updated:
                messages.error(request, "موجودی ناسازگار است؛ بازگشت ثبت نشد. ابتدا موجودی را بررسی کنید.")
                return redirect("loans:manage")
            loan.status = "returned"; loan.return_date = timezone.now(); loan.save(update_fields=["status", "return_date"])
            messages.success(request, "بازگشت کتاب ثبت شد.")
            Renewal.objects.filter(loan=loan, status="pending").update(status="rejected")
        else: messages.error(request, "این عملیات برای وضعیت فعلی مجاز نیست.")
    return redirect("loans:manage")

@librarian_required
@require_POST
def decide_renewal(request, pk, action):
    with transaction.atomic():
        renewal = get_object_or_404(Renewal.objects.select_for_update(), pk=pk)
        loan = Loan.objects.select_for_update().get(pk=renewal.loan_id)
        if action not in ("approve", "reject"):
            messages.error(request, "عملیات نامعتبر است.")
        elif renewal.status != "pending" or loan.status != "active":
            messages.error(request, "این درخواست دیگر قابل بررسی نیست.")
        elif action == "approve" and loan.due_date and loan.due_date >= timezone.now():
            loan.due_date += timedelta(days=7); loan.save(update_fields=["due_date"])
            renewal.status = "approved"; renewal.save(update_fields=["status"])
            messages.success(request, "تمدید تأیید شد.")
        elif action == "reject":
            renewal.status = "rejected"; renewal.save(update_fields=["status"])
            messages.success(request, "درخواست تمدید رد شد.")
        else: messages.error(request, "عملیات نامعتبر است.")
    return redirect("loans:manage")

@librarian_required
@require_POST
def set_fine(request, pk):
    form = FineForm(request.POST)
    if not form.is_valid():
        messages.error(request, "مبلغ جریمه معتبر نیست.")
        return redirect("loans:manage")
    amount = form.cleaned_data["amount"]
    with transaction.atomic():
        loan = get_object_or_404(Loan.objects.select_for_update(), pk=pk)
        if loan.due_date and (loan.return_date or timezone.now()) > loan.due_date:
            Fine.objects.update_or_create(loan=loan, defaults={"amount": amount, "is_paid": False})
            messages.success(request, "جریمه ثبت شد.")
        else:
            messages.error(request, "این امانت تأخیر ثبت‌شده ندارد.")
    return redirect("loans:manage")
