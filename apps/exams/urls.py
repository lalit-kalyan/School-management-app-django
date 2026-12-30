from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.exam_list, name='exam_list'),
    path('add/', views.exam_add, name='exam_add'),
    path('<int:exam_id>/schedules/add/', views.exam_schedule_add, name='exam_schedule_add'),
    path('<int:exam_id>/toggle-publish/', views.exam_toggle_publish, name='exam_toggle_publish'),
    path('enter/', views.enter_marks, name='enter_marks'),
    path('result/', views.view_result, name='view_result'),
]
