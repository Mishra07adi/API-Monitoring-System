from django.urls import path

from . import views

urlpatterns = [
    path('', views.api_list, name='api_list'),
    path('add/', views.api_add, name='api_add'),
    path('<int:pk>/', views.api_detail, name='api_detail'),
    path('<int:pk>/edit/', views.api_edit, name='api_edit'),
    path('<int:pk>/delete/', views.api_delete, name='api_delete'),
    path('<int:pk>/check/', views.api_check, name='api_check'),
]
