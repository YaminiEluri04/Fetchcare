from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from dogs.models import Dog, Notification, VetAppointment, ActivityLog
from vaccinations.models import Vaccination, VetAppointmentBooking
from vaccinations.vaccine_engine import get_ai_recommendation


@login_required
def dashboard_view(request):
    user = request.user
    dogs = Dog.objects.filter(owner=user)
    total_dogs = dogs.count()

    # Vaccination stats
    all_vaccinations = Vaccination.objects.filter(dog__owner=user)
    upcoming_vaccines = all_vaccinations.filter(status='upcoming').count()
    overdue_vaccines = all_vaccinations.filter(status='overdue').count()
    completed_vaccines = all_vaccinations.filter(status='completed').count()

    # Upcoming appointments (both old model and new booking model)
    upcoming_appointments = VetAppointment.objects.filter(
        dog__owner=user, status='scheduled',
        appointment_date__gte=timezone.now()
    ).order_by('appointment_date')[:5]

    upcoming_vet_bookings = VetAppointmentBooking.objects.filter(
        user=user, status__in=['scheduled', 'confirmed'],
        appointment_date__gte=timezone.now().date()
    ).order_by('appointment_date')[:5]

    # Recent activities
    recent_activities = ActivityLog.objects.filter(dog__owner=user)[:7]

    # Notifications
    notifications = Notification.objects.filter(user=user, is_read=False)[:5]
    notification_count = Notification.objects.filter(user=user, is_read=False).count()

    # Chart data - activity by type (last 7 days)
    seven_days_ago = timezone.now().date() - timedelta(days=7)
    weekly_activities = ActivityLog.objects.filter(
        dog__owner=user, date__gte=seven_days_ago
    )
    activity_chart_data = {
        'walk': sum(a.duration_minutes for a in weekly_activities if a.activity_type == 'walk'),
        'exercise': sum(a.duration_minutes for a in weekly_activities if a.activity_type == 'exercise'),
        'play': sum(a.duration_minutes for a in weekly_activities if a.activity_type == 'play'),
        'training': sum(a.duration_minutes for a in weekly_activities if a.activity_type == 'training'),
        'grooming': sum(a.duration_minutes for a in weekly_activities if a.activity_type == 'grooming'),
    }

    # Vaccination progress
    vacc_chart_data = {
        'completed': completed_vaccines,
        'upcoming': upcoming_vaccines,
        'overdue': overdue_vaccines,
    }

    # AI Recommendations
    ai_recommendations = []
    for dog in dogs[:5]:
        recs = get_ai_recommendation(dog)
        for r in recs:
            r['dog_name'] = dog.name
        ai_recommendations.extend(recs)

    context = {
        'dogs': dogs,
        'total_dogs': total_dogs,
        'upcoming_vaccines': upcoming_vaccines,
        'overdue_vaccines': overdue_vaccines,
        'completed_vaccines': completed_vaccines,
        'upcoming_appointments': upcoming_appointments,
        'upcoming_vet_bookings': upcoming_vet_bookings,
        'recent_activities': recent_activities,
        'notifications': notifications,
        'notification_count': notification_count,
        'activity_chart_data': activity_chart_data,
        'vacc_chart_data': vacc_chart_data,
        'ai_recommendations': ai_recommendations,
    }
    return render(request, 'dashboard/dashboard.html', context)
