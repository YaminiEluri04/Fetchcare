from django.db import models
from django.contrib.auth.models import User


GENDER_CHOICES = [('male', 'Male'), ('female', 'Female')]

BREED_CHOICES = [
    ('labrador', 'Labrador Retriever'), ('golden', 'Golden Retriever'),
    ('german_shepherd', 'German Shepherd'), ('bulldog', 'Bulldog'),
    ('poodle', 'Poodle'), ('beagle', 'Beagle'), ('rottweiler', 'Rottweiler'),
    ('husky', 'Siberian Husky'), ('dachshund', 'Dachshund'), ('boxer', 'Boxer'),
    ('shih_tzu', 'Shih Tzu'), ('doberman', 'Doberman'), ('pug', 'Pug'),
    ('chihuahua', 'Chihuahua'), ('pomeranian', 'Pomeranian'),
    ('dalmatian', 'Dalmatian'), ('corgi', 'Corgi'), ('cocker_spaniel', 'Cocker Spaniel'),
    ('border_collie', 'Border Collie'), ('mixed', 'Mixed Breed'), ('other', 'Other'),
]


class Dog(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dogs')
    name = models.CharField(max_length=100)
    breed = models.CharField(max_length=50, choices=BREED_CHOICES, default='mixed')
    age = models.DecimalField(max_digits=4, decimal_places=1, help_text="Age in years")
    weight = models.DecimalField(max_digits=5, decimal_places=1, help_text="Weight in kg")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    photo = models.ImageField(upload_to='dogs/', blank=True, null=True)
    medical_history = models.TextField(blank=True)
    activity_level = models.CharField(max_length=20, choices=[
        ('low', 'Low'), ('moderate', 'Moderate'), ('high', 'High'), ('very_high', 'Very High')
    ], default='moderate')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_breed_display()})"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=[
        ('vaccine', 'Vaccination'), ('appointment', 'Appointment'),
        ('health', 'Health Alert'), ('reminder', 'Reminder'),
    ])
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class VetAppointment(models.Model):
    dog = models.ForeignKey(Dog, on_delete=models.CASCADE, related_name='appointments')
    vet_name = models.CharField(max_length=200)
    vet_clinic = models.CharField(max_length=200, blank=True)
    vet_phone = models.CharField(max_length=15, blank=True)
    appointment_date = models.DateTimeField()
    reason = models.TextField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'), ('completed', 'Completed'), ('cancelled', 'Cancelled')
    ], default='scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-appointment_date']

    def __str__(self):
        return f"{self.dog.name} - {self.vet_name} ({self.appointment_date.strftime('%Y-%m-%d')})"


class ActivityLog(models.Model):
    dog = models.ForeignKey(Dog, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=[
        ('walk', 'Walk'), ('exercise', 'Exercise'), ('play', 'Play'),
        ('training', 'Training'), ('grooming', 'Grooming'),
    ])
    duration_minutes = models.PositiveIntegerField()
    date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.dog.name} - {self.get_activity_type_display()} ({self.duration_minutes}min)"
