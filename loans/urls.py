from django.urls import path
from . import views
app_name = "loans"
urlpatterns = [path("", views.my_loans, name="mine"), 
               path("request/<int:book_id>/", views.request_loan, name="request"), path("renew/<int:pk>/", views.request_renewal, name="renew"), path("manage/", views.manage, name="manage"), path("manage/<int:pk>/<str:action>/", views.decide, name="decide"), path("manage/renewal/<int:pk>/<str:action>/", views.decide_renewal, name="decide_renewal"), path("manage/fine/<int:pk>/", views.set_fine, name="fine")]
