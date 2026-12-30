from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', RedirectView.as_view(pattern_name='dashboard', permanent=False)),
    path('profile/', views.profile_edit, name='profile_edit'),
    path('password/', views.change_password, name='change_password'),
]
