from django.urls import path
from . import views
from django.contrib import admin

urlpatterns = [
    path('accounts/', views.account_list),
    path('transaction/<str:pk>/', views.account_transactions),
    # path('transactions/',views.transaction_detail),
    path('account/<int:pk>/',views.account_detail),
    path('deposit/', views.deposit),
    path('withdraw/', views.withdraw),
]

