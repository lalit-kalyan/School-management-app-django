from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.student_list, name='student_list'),
    path('add/', views.student_add, name='student_add'),
    path('edit/<int:pk>/', views.student_edit, name='student_edit'),
    path('my/', views.student_dashboard_data, name='student_my_dashboard'),
    path('import/', views.student_bulk_import, name='student_bulk_import'),
]