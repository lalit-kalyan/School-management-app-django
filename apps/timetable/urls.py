from django.urls import path
from . import views

urlpatterns = [
    path('', views.timetable_view, name='timetable'),
    path('add/', views.timetable_add, name='timetable_add'),
    path('delete/<int:pk>/', views.timetable_delete, name='timetable_delete'),
]
