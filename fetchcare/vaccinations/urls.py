from django.urls import path
from . import views

urlpatterns = [
    path('', views.vaccination_list, name='vaccination_list'),
    path('add/', views.vaccination_create, name='vaccination_create'),
    path('smart-add/', views.smart_vaccination_create, name='smart_vaccination_create'),
    path('<int:pk>/edit/', views.vaccination_edit, name='vaccination_edit'),
    path('<int:pk>/delete/', views.vaccination_delete, name='vaccination_delete'),
    path('<int:pk>/complete/', views.mark_vaccination_complete, name='mark_vaccination_complete'),
    path('<int:pk>/certificate/', views.vaccination_certificate_view, name='vaccination_certificate'),
    path('<int:pk>/certificate/download/', views.download_certificate, name='download_certificate'),

    # AJAX API endpoints
    path('api/vaccine-suggestions/', views.get_vaccine_suggestions, name='vaccine_suggestions_api'),
    path('api/ai-recommendations/', views.get_ai_recommendations_api, name='ai_recommendations_api'),
    path('api/simulated-vets/', views.get_simulated_vets_api, name='simulated_vets_api'),

    # Nearby vets & booking
    path('nearby-vets/', views.nearby_vets, name='nearby_vets'),
    path('book/<str:clinic_name>/', views.book_vaccination, name='book_vaccination'),
    path('booking-success/<int:booking_id>/', views.booking_success, name='booking_success'),

    # Vet appointment booking
    path('appointments/book/', views.vet_appointment_book, name='vet_appointment_book'),
    path('appointments/', views.vet_appointment_list, name='vet_appointment_list'),

    # Timeline
    path('timeline/', views.vaccination_timeline, name='vaccination_timeline'),
]
