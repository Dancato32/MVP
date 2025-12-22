# landing/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    
    # REMOVE all accounts-related URLs from here:
    # path('accounts/login/', views.login_view, name='login'),  # REMOVE THIS
    # path('accounts/signup/', views.signup_view, name='signup'),  # REMOVE THIS
    # path('accounts/logout/', views.logout_view, name='logout'),  # REMOVE THIS
    # path('accounts/profile/', views.profile_view, name='profile'),  # REMOVE THIS
]

