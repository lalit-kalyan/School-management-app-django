from django.urls import path
from . import views

urlpatterns = [
    path('', views.academics_overview, name='academics_overview'),
    path('years/add/', views.academic_year_add, name='academic_year_add'),
    path('classes/add/', views.class_add, name='class_add'),
    path('sections/add/', views.section_add, name='section_add'),
    path('subjects/add/', views.subject_add, name='subject_add'),
]
