from django.contrib.auth import get_user_model, login
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from core.decorators import librarian_required
from .forms import MemberSearchForm, RegisterForm

User = get_user_model()


def register(request):
    if request.user.is_authenticated:
        return redirect("core:home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return redirect("core:home")
    return render(request, "accounts/register.html", {"form": form})


@librarian_required
def member_list(request):
    form = MemberSearchForm(request.GET or None)
    members = (User.objects.filter(is_staff=False)
               .annotate(active_loans=Count("library_loans", filter=Q(library_loans__status="active")),
                         total_loans=Count("library_loans"))
               .order_by("username"))
    if form.is_valid() and form.cleaned_data["q"].strip():
        q = form.cleaned_data["q"].strip()
        members = members.filter(Q(username__icontains=q) | Q(first_name__icontains=q)
                                 | Q(last_name__icontains=q) | Q(email__icontains=q))
    return render(request, "accounts/member_list.html", {"members": members, "form": form})
