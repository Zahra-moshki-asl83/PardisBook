# گزارش فاز دوم

## موارد انجام‌شده
- **View / URL / Template**: فهرست و جزئیات کتاب، ثبت/ویرایش/حذف کتاب (کتابدار)، لیست اعضا (کتابدار)، ثبت‌نام/ورود/خروج، امانت و تمدید و جریمه.
- **Form**: `RegisterForm` (نام، ایمیل یکتا)، `BookForm` (اعتبارسنجی شابک و موجودی)، `BookSearchForm` (عنوان/نویسنده/ناشر/موضوع/فقط موجود)، `MemberSearchForm`، `FineForm`، `LoanFilterForm`.
- **فیلد ناشر** به مدل کتاب اضافه شد (migration 0004).
- **داده تستی**: `python manage.py seed_demo` (کتابدار، ۴ عضو، ۱۲ کتاب، امانت در همه وضعیت‌ها).
- **تست‌ها**: books/accounts/loans/core.

## اجرا
    python manage.py migrate
    python manage.py seed_demo
    python manage.py test
    python manage.py runserver

## اصلاحات تکمیلی فاز دوم
- افزودن فایل گم‌شده `static/images/logo.png` (در base.html و home.html استفاده می‌شد).
- یکسان‌سازی کنترل دسترسی: viewهای کتابدارِ `loans` از `librarian_required` استفاده می‌کنند (ناشناس → ورود، عضو → ۴۰۳).
- افزودن قالب‌های `403.html` و `404.html`.
- پیام موفقیت برای رد/بازگشت/تمدید و نمایش هشدار تأخیر و وضعیت پرداخت جریمه در «امانت‌های من».
- دو تست جدید برای دسترسی و صفحهٔ امانت‌های من.
