from django.contrib import admin
from .models import Loan, Renewal, Fine
@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "status", "requested_at", "due_date", "return_date")
    list_filter = ("status",)
    search_fields = ("user__username", "book__title")
    readonly_fields = ("user", "book", "status", "requested_at", "loan_date", "due_date", "return_date")
    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False
@admin.register(Renewal)
class RenewalAdmin(admin.ModelAdmin):
    list_display = ("loan", "status", "requested_at")
    readonly_fields = ("loan", "status", "requested_at")
    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False
@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = ("loan", "amount", "is_paid")
    readonly_fields = ("loan", "amount", "is_paid")
    def has_add_permission(self, request): return False
    def has_delete_permission(self, request, obj=None): return False
