from django.urls import path

from . import views

urlpatterns = [
    path('logs/', views.logs, name='logs'),
    path('incidents/', views.incidents, name='incidents'),
    path('reports/', views.reports, name='reports'),
]
