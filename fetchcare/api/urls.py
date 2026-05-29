from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'dogs', views.DogViewSet, basename='api-dogs')
router.register(r'vaccinations', views.VaccinationViewSet, basename='api-vaccinations')
router.register(r'notifications', views.NotificationViewSet, basename='api-notifications')
router.register(r'appointments', views.VetAppointmentViewSet, basename='api-appointments')
router.register(r'activities', views.ActivityLogViewSet, basename='api-activities')

urlpatterns = [
    path('', include(router.urls)),
]
