from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from dogs.models import Dog, ActivityLog
from vaccinations.models import Vaccination
import json


@login_required
def analytics_view(request):
    user = request.user
    dogs = Dog.objects.filter(owner=user)

    # Vaccination analytics
    vaccinations = Vaccination.objects.filter(dog__owner=user)
    vacc_by_status = {
        'completed': vaccinations.filter(status='completed').count(),
        'upcoming': vaccinations.filter(status='upcoming').count(),
        'overdue': vaccinations.filter(status='overdue').count(),
    }

    # Vaccine types
    vaccine_names = {}
    for v in vaccinations:
        vaccine_names[v.vaccine_name] = vaccine_names.get(v.vaccine_name, 0) + 1

    # Activity analytics (last 30 days)
    thirty_days_ago = timezone.now().date() - timedelta(days=30)
    activities = ActivityLog.objects.filter(dog__owner=user, date__gte=thirty_days_ago)

    activity_by_type = {}
    activity_by_day = {}
    for a in activities:
        activity_by_type[a.get_activity_type_display()] = activity_by_type.get(a.get_activity_type_display(), 0) + a.duration_minutes
        day_str = a.date.strftime('%Y-%m-%d')
        activity_by_day[day_str] = activity_by_day.get(day_str, 0) + a.duration_minutes

    # Dog weight distribution
    weight_data = {}
    for dog in dogs:
        weight_data[dog.name] = float(dog.weight)

    # Dog breed distribution
    breed_data = {}
    for dog in dogs:
        breed = dog.get_breed_display()
        breed_data[breed] = breed_data.get(breed, 0) + 1

    context = {
        'total_dogs': dogs.count(),
        'total_vaccinations': vaccinations.count(),
        'total_activities': activities.count(),
        'vacc_by_status': json.dumps(vacc_by_status),
        'vaccine_names': json.dumps(vaccine_names),
        'activity_by_type': json.dumps(activity_by_type),
        'activity_by_day': json.dumps(activity_by_day),
        'weight_data': json.dumps(weight_data),
        'breed_data': json.dumps(breed_data),
    }
    return render(request, 'analytics/analytics.html', context)
