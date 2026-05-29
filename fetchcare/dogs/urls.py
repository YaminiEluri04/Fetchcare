from django.urls import path
from . import views

urlpatterns = [
    path('', views.dog_list, name='dog_list'),
    path('add/', views.dog_create, name='dog_create'),
    path('<int:pk>/', views.dog_detail, name='dog_detail'),
    path('<int:pk>/edit/', views.dog_edit, name='dog_edit'),
    path('<int:pk>/delete/', views.dog_delete, name='dog_delete'),
    path('notifications/', views.notification_list, name='notifications'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('appointments/', views.appointment_list, name='appointments'),
    path('appointments/book/', views.appointment_create, name='appointment_create'),
    path('activities/', views.activity_list, name='activities'),
    path('activities/log/', views.activity_create, name='activity_create'),
]
