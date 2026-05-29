from django.urls import path
from . import views

urlpatterns = [
    path('breed-detection/', views.breed_detection, name='breed_detection'),
    path('health-prediction/', views.health_prediction, name='health_prediction'),
    path('mood-detection/', views.mood_detection, name='mood_detection'),
    path('diet-planner/', views.diet_planner_view, name='diet_planner'),
    path('health-report/<int:dog_id>/', views.health_report, name='health_report'),
    path('health-report/<int:dog_id>/download/', views.download_health_report, name='download_health_report'),
]
