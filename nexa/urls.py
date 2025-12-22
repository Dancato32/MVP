from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
import landing.views as views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('landing/', include('landing.urls')),
    path('accounts/', include('accounts.urls')), 
    path('', include('dashboards.urls')),
    path('tutor/', include('tutor_api.urls')), 
   
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    
#     path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
#     path('accounts/logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
#     # You can add more auth URLs as needed
]


