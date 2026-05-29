from rest_framework import serializers
from dogs.models import Dog, Notification, VetAppointment, ActivityLog
from vaccinations.models import Vaccination


class DogSerializer(serializers.ModelSerializer):
    breed_display = serializers.CharField(source='get_breed_display', read_only=True)

    class Meta:
        model = Dog
        fields = ['id', 'name', 'breed', 'breed_display', 'age', 'weight', 'gender',
                  'activity_level', 'medical_history', 'created_at']


class VaccinationSerializer(serializers.ModelSerializer):
    dog_name = serializers.CharField(source='dog.name', read_only=True)

    class Meta:
        model = Vaccination
        fields = ['id', 'dog', 'dog_name', 'vaccine_name', 'date_given',
                  'next_due_date', 'status', 'vet_name', 'notes']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'notification_type', 'is_read', 'created_at']


class VetAppointmentSerializer(serializers.ModelSerializer):
    dog_name = serializers.CharField(source='dog.name', read_only=True)

    class Meta:
        model = VetAppointment
        fields = ['id', 'dog', 'dog_name', 'vet_name', 'vet_clinic',
                  'appointment_date', 'reason', 'status']


class ActivityLogSerializer(serializers.ModelSerializer):
    dog_name = serializers.CharField(source='dog.name', read_only=True)

    class Meta:
        model = ActivityLog
        fields = ['id', 'dog', 'dog_name', 'activity_type', 'duration_minutes', 'date', 'notes']
