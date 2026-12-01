from decimal import Decimal

from django import forms

from .models import Loan


class FineForm(forms.Form):
    amount = forms.DecimalField(label="مبلغ جریمه", min_value=0, max_value=Decimal("99999999.99"),
                                max_digits=10, decimal_places=2)


class LoanFilterForm(forms.Form):
    q = forms.CharField(label="جست‌وجو", required=False, max_length=100)
    status = forms.ChoiceField(label="وضعیت", required=False,
                               choices=[("", "همه")] + Loan.STATUS)
