from django.urls import path
from . import views

urlpatterns = [
    path('structures/', views.fee_structure_list, name='fee_structure_list'),
    path('structures/add/', views.fee_structure_add, name='fee_structure_add'),
    path('payments/', views.fee_payment_list, name='fee_payment_list'),
    path('payments/add/', views.fee_payment_add, name='fee_payment_add'),
    path('receipt/<int:pk>/', views.fee_receipt, name='fee_receipt'),
]