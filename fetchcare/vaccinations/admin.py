from django.contrib import admin
from .models import Vaccination, VaccinationBooking, VetClinic, Veterinarian, VetAppointmentBooking, VaccinationCertificate


@admin.register(Vaccination)
class VaccinationAdmin(admin.ModelAdmin):
    list_display = ['dog', 'vaccine_name', 'date_given', 'next_due_date', 'status', 'vet_clinic', 'certificate_id']
    list_filter = ['status', 'vaccine_name']
    search_fields = ['dog__name', 'vaccine_name', 'certificate_id']


@admin.register(VaccinationBooking)
class VaccinationBookingAdmin(admin.ModelAdmin):
    list_display = ['dog', 'clinic_name', 'date', 'time', 'status']
    list_filter = ['status']


@admin.register(VetClinic)
class VetClinicAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'area', 'rating', 'is_active']
    list_filter = ['city', 'is_active']
    search_fields = ['name', 'city']


@admin.register(Veterinarian)
class VeterinarianAdmin(admin.ModelAdmin):
    list_display = ['name', 'clinic', 'specialization', 'is_available']
    list_filter = ['is_available', 'specialization']


@admin.register(VetAppointmentBooking)
class VetAppointmentBookingAdmin(admin.ModelAdmin):
    list_display = ['dog', 'clinic_name', 'vet_name', 'appointment_date', 'time_slot', 'status']
    list_filter = ['status', 'appointment_date']
    search_fields = ['dog__name', 'clinic_name', 'vet_name']


@admin.register(VaccinationCertificate)
class VaccinationCertificateAdmin(admin.ModelAdmin):
    list_display = ['vaccination', 'certificate_id', 'generated_at']
    search_fields = ['certificate_id']
