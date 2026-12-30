from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.teacher_list, name='teacher_list'),
    path('add/', views.teacher_add, name='teacher_add'),
    path('edit/<int:pk>/', views.teacher_edit, name='teacher_edit'),
    path('import/', views.teacher_bulk_import, name='teacher_bulk_import'),
]