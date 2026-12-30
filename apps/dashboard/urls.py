from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard'),
    path('classes/<int:pk>/', views.class_students, name='dashboard_class_students'),
    path('students/<int:pk>/', views.student_detail, name='dashboard_student_detail'),
    path('teachers/<int:pk>/', views.teacher_detail, name='dashboard_teacher_detail'),
]
