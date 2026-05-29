from django.db import models
from django.contrib.auth.models import User
from dogs.models import Dog
import uuid


class VetClinic(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    area = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Veterinarian(models.Model):
    name = models.CharField(max_length=200)
    clinic = models.ForeignKey(VetClinic, on_delete=models.CASCADE, related_name='veterinarians', null=True, blank=True)
    specialization = models.CharField(max_length=200, blank=True, default='General Veterinary')
    experience_years = models.PositiveIntegerField(default=5)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"Dr. {self.name}"


class Vaccination(models.Model):
    TIME_SLOTS = [
        ('09:00', '9:00 AM'), ('09:30', '9:30 AM'), ('10:00', '10:00 AM'),
        ('10:30', '10:30 AM'), ('11:00', '11:00 AM'), ('11:30', '11:30 AM'),
        ('12:00', '12:00 PM'), ('14:00', '2:00 PM'), ('14:30', '2:30 PM'),
        ('15:00', '3:00 PM'), ('15:30', '3:30 PM'), ('16:00', '4:00 PM'),
        ('16:30', '4:30 PM'), ('17:00', '5:00 PM'),
    ]

    dog = models.ForeignKey(Dog, on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_name = models.CharField(max_length=200)
    date_given = models.DateField(null=True, blank=True)
    next_due_date = models.DateField(null=True, blank=True)
    booking_date = models.DateField(null=True, blank=True)
    time_slot = models.CharField(max_length=10, choices=TIME_SLOTS, blank=True, default='')
    status = models.CharField(max_length=20, choices=[
        ('completed', 'Completed'), ('upcoming', 'Upcoming'), ('overdue', 'Overdue')
    ], default='upcoming')
    vet_name = models.CharField(max_length=200, blank=True)
    vet_clinic = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    certificate_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-booking_date', '-created_at']

    def __str__(self):
        return f"{self.dog.name} - {self.vaccine_name}"

    def save(self, *args, **kwargs):
        if not self.certificate_id and self.status == 'completed':
            year = self.date_given.year if self.date_given else 2026
            unique_num = uuid.uuid4().hex[:6].upper()
            self.certificate_id = f"VC-{year}-{unique_num}"
        super().save(*args, **kwargs)

    def get_time_slot_display_value(self):
        return dict(self.TIME_SLOTS).get(self.time_slot, self.time_slot)


class VaccinationCertificate(models.Model):
    vaccination = models.OneToOneField(Vaccination, on_delete=models.CASCADE, related_name='certificate')
    certificate_id = models.CharField(max_length=50, unique=True)
    pdf_file = models.FileField(upload_to='certificates/', blank=True, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Certificate {self.certificate_id}"


class VaccinationBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vaccination_bookings')
    dog = models.ForeignKey(Dog, on_delete=models.CASCADE, related_name='vaccination_bookings')
    clinic_name = models.CharField(max_length=255)
    clinic_lat = models.FloatField(null=True, blank=True)
    clinic_lon = models.FloatField(null=True, blank=True)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'), ('confirmed', 'Confirmed'), ('completed', 'Completed'), ('cancelled', 'Cancelled')
    ], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-time']

    def __str__(self):
        return f"{self.dog.name} - {self.clinic_name} ({self.date})"


class VetAppointmentBooking(models.Model):
    TIME_SLOTS = [
        ('09:00', '9:00 AM'), ('09:30', '9:30 AM'), ('10:00', '10:00 AM'),
        ('10:30', '10:30 AM'), ('11:00', '11:00 AM'), ('11:30', '11:30 AM'),
        ('12:00', '12:00 PM'), ('14:00', '2:00 PM'), ('14:30', '2:30 PM'),
        ('15:00', '3:00 PM'), ('15:30', '3:30 PM'), ('16:00', '4:00 PM'),
        ('16:30', '4:30 PM'), ('17:00', '5:00 PM'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vet_appointments')
    dog = models.ForeignKey(Dog, on_delete=models.CASCADE, related_name='vet_bookings')
    clinic_name = models.CharField(max_length=255)
    clinic_lat = models.FloatField(null=True, blank=True)
    clinic_lon = models.FloatField(null=True, blank=True)
    vet_name = models.CharField(max_length=200)
    appointment_date = models.DateField()
    time_slot = models.CharField(max_length=10, choices=TIME_SLOTS)
    reason = models.TextField(blank=True, default='General Checkup')
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'), ('confirmed', 'Confirmed'),
        ('completed', 'Completed'), ('cancelled', 'Cancelled')
    ], default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-appointment_date', '-time_slot']

    def __str__(self):
        return f"{self.dog.name} - {self.clinic_name} ({self.appointment_date})"

    def get_time_display(self):
        return dict(self.TIME_SLOTS).get(self.time_slot, self.time_slot)
