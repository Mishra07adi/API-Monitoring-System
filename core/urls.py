from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/data/', views.dashboard_data, name='dashboard_data'),
    path('dashboard/check-all/', views.check_all, name='check_all'),
    path('settings/test-email/', views.test_email, name='test_email'),
    path('settings/', views.settings_page, name='settings'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/password/', auth_views.PasswordChangeView.as_view(
        template_name='core/password.html', success_url='/settings/'), name='password_change'),
]
