from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("books/", include("books.urls")),
    path("accounts/", include("accounts.urls")),
    path("loans/", include("loans.urls")),
]
