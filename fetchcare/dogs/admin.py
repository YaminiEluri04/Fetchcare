from django.contrib import admin
from .models import Dog, Notification, VetAppointment, ActivityLog

@admin.register(Dog)
class DogAdmin(admin.ModelAdmin):
    list_display = ['name', 'breed', 'owner', 'age', 'weight', 'gender']
    list_filter = ['breed', 'gender']
    search_fields = ['name', 'owner__username']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']

@admin.register(VetAppointment)
class VetAppointmentAdmin(admin.ModelAdmin):
    list_display = ['dog', 'vet_name', 'appointment_date', 'status']
    list_filter = ['status']

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['dog', 'activity_type', 'duration_minutes', 'date']
    list_filter = ['activity_type']
