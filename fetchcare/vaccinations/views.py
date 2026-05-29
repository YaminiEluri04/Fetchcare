from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, FileResponse
from django.conf import settings
from django.utils import timezone
from datetime import date
import json
import os

from .models import Vaccination, VaccinationBooking, VaccinationCertificate, VetAppointmentBooking
from .forms import VaccinationForm, SmartVaccinationForm, VetAppointmentBookingForm
from .vaccine_engine import get_recommended_vaccines, get_ai_recommendation, get_simulated_vets, get_age_bracket_label
from .certificate_generator import generate_certificate_pdf
from dogs.models import Dog


@login_required
def vaccination_list(request):
    vaccinations = Vaccination.objects.filter(dog__owner=request.user)
    upcoming = vaccinations.filter(status='upcoming')
    completed = vaccinations.filter(status='completed')
    overdue = vaccinations.filter(status='overdue')

    # AI recommendations for all dogs
    dogs = Dog.objects.filter(owner=request.user)
    recommendations = []
    for dog in dogs:
        recs = get_ai_recommendation(dog)
        for r in recs:
            r['dog_name'] = dog.name
        recommendations.extend(recs)

    # Notification alerts
    alerts = []
    for v in upcoming:
        if v.next_due_date:
            days = (v.next_due_date - date.today()).days
            if days <= 7:
                alerts.append({
                    'type': 'warning',
                    'message': f"🔔 {v.dog.name}'s {v.vaccine_name} is due in {days} day(s)."
                })
    for v in overdue:
        alerts.append({
            'type': 'danger',
            'message': f"⚠️ {v.dog.name}'s {v.vaccine_name} is overdue! Schedule immediately."
        })

    return render(request, 'vaccinations/vaccination_list.html', {
        'vaccinations': vaccinations, 'upcoming': upcoming,
        'completed': completed, 'overdue': overdue,
        'recommendations': recommendations, 'alerts': alerts,
    })


@login_required
def vaccination_create(request):
    if request.method == 'POST':
        form = VaccinationForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vaccination record added! 💉')
            return redirect('vaccination_list')
    else:
        form = VaccinationForm(request.user)
    return render(request, 'vaccinations/vaccination_form.html', {'form': form, 'title': 'Add Vaccination'})


@login_required
def vaccination_edit(request, pk):
    vaccination = get_object_or_404(Vaccination, pk=pk, dog__owner=request.user)
    if request.method == 'POST':
        form = VaccinationForm(request.user, request.POST, instance=vaccination)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vaccination updated! ✅')
            return redirect('vaccination_list')
    else:
        form = VaccinationForm(request.user, instance=vaccination)
    return render(request, 'vaccinations/vaccination_form.html', {'form': form, 'title': 'Edit Vaccination'})


@login_required
def vaccination_delete(request, pk):
    vaccination = get_object_or_404(Vaccination, pk=pk, dog__owner=request.user)
    if request.method == 'POST':
        vaccination.delete()
        messages.success(request, 'Vaccination record deleted.')
        return redirect('vaccination_list')
    return render(request, 'vaccinations/vaccination_confirm_delete.html', {'vaccination': vaccination})


@login_required
def smart_vaccination_create(request):
    """Smart vaccination form with location-based vet detection and AI vaccine suggestions."""
    dogs = Dog.objects.filter(owner=request.user)

    if request.method == 'POST':
        form = SmartVaccinationForm(request.user, request.POST)
        if form.is_valid():
            vaccination = form.save()
            booking_date = vaccination.booking_date
            time_slot_display = vaccination.get_time_slot_display_value()
            messages.success(
                request,
                f'📅 Vaccination booked for {booking_date.strftime("%d %b %Y")} at {time_slot_display}! '
                f'Mark as completed after the vaccination to get the certificate.'
            )
            return redirect('vaccination_list')
    else:
        form = SmartVaccinationForm(request.user)

    user_lat = getattr(request.user, 'profile', None)
    lat = user_lat.latitude if user_lat else None
    lon = user_lat.longitude if user_lat else None

    return render(request, 'vaccinations/smart_vaccination_form.html', {
        'form': form,
        'dogs': dogs,
        'user_lat': lat,
        'user_lon': lon,
    })


@login_required
def mark_vaccination_complete(request, pk):
    """Mark an upcoming vaccination as completed and generate certificate."""
    vaccination = get_object_or_404(Vaccination, pk=pk, dog__owner=request.user)

    if request.method == 'POST' and vaccination.status == 'upcoming':
        vaccination.status = 'completed'
        vaccination.date_given = date.today()
        vaccination.save()

        # Auto-generate certificate
        try:
            pdf_path = generate_certificate_pdf(vaccination)
            VaccinationCertificate.objects.create(
                vaccination=vaccination,
                certificate_id=vaccination.certificate_id,
                pdf_file=pdf_path
            )
            messages.success(
                request,
                f'✅ Vaccination marked as completed! Certificate generated. '
                f'Certificate ID: {vaccination.certificate_id}'
            )
        except Exception as e:
            messages.success(
                request,
                f'✅ Vaccination marked as completed! (Certificate note: {str(e)})'
            )
    else:
        messages.error(request, 'This vaccination cannot be marked as completed.')

    return redirect('vaccination_list')


@login_required
def get_vaccine_suggestions(request):
    """AJAX endpoint: returns vaccine suggestions based on dog age/breed."""
    dog_id = request.GET.get('dog_id')
    if not dog_id:
        return JsonResponse({'vaccines': [], 'age_bracket': ''})

    try:
        dog = Dog.objects.get(pk=dog_id, owner=request.user)
    except Dog.DoesNotExist:
        return JsonResponse({'vaccines': [], 'age_bracket': ''})

    vaccines = get_recommended_vaccines(float(dog.age), dog.breed)
    age_bracket = get_age_bracket_label(float(dog.age))

    return JsonResponse({
        'vaccines': vaccines,
        'age_bracket': age_bracket,
        'dog_name': dog.name,
        'dog_breed': dog.get_breed_display(),
        'dog_age': str(dog.age),
    })


@login_required
def get_ai_recommendations_api(request):
    """AJAX endpoint: returns AI recommendations for a dog."""
    dog_id = request.GET.get('dog_id')
    if not dog_id:
        return JsonResponse({'recommendations': []})

    try:
        dog = Dog.objects.get(pk=dog_id, owner=request.user)
    except Dog.DoesNotExist:
        return JsonResponse({'recommendations': []})

    recommendations = get_ai_recommendation(dog)
    return JsonResponse({'recommendations': recommendations, 'dog_name': dog.name})


@login_required
def get_simulated_vets_api(request):
    """AJAX endpoint: returns simulated vets for a clinic name."""
    clinic_name = request.GET.get('clinic_name', '')
    vets = get_simulated_vets(clinic_name)
    return JsonResponse({'vets': vets})


@login_required
def download_certificate(request, pk):
    """Download vaccination certificate PDF."""
    vaccination = get_object_or_404(Vaccination, pk=pk, dog__owner=request.user)

    try:
        cert = vaccination.certificate
        if cert.pdf_file:
            filepath = os.path.join(settings.MEDIA_ROOT, str(cert.pdf_file))
            if os.path.exists(filepath):
                return FileResponse(open(filepath, 'rb'), content_type='application/pdf',
                                    as_attachment=True, filename=f'vaccination_certificate_{cert.certificate_id}.pdf')
    except VaccinationCertificate.DoesNotExist:
        pass

    # Generate on the fly if not exists
    try:
        pdf_path = generate_certificate_pdf(vaccination)
        cert, created = VaccinationCertificate.objects.get_or_create(
            vaccination=vaccination,
            defaults={'certificate_id': vaccination.certificate_id or f'VC-{date.today().year}-000000', 'pdf_file': pdf_path}
        )
        filepath = os.path.join(settings.MEDIA_ROOT, pdf_path)
        return FileResponse(open(filepath, 'rb'), content_type='application/pdf',
                            as_attachment=True, filename=f'vaccination_certificate_{cert.certificate_id}.pdf')
    except Exception as e:
        messages.error(request, f'Could not generate certificate: {str(e)}')
        return redirect('vaccination_list')


@login_required
def vaccination_certificate_view(request, pk):
    """View certificate details on-screen."""
    vaccination = get_object_or_404(Vaccination, pk=pk, dog__owner=request.user)
    return render(request, 'vaccinations/vaccination_certificate.html', {
        'vaccination': vaccination,
    })


@login_required
def nearby_vets(request):
    user_lat = getattr(request.user.profile, 'latitude', None)
    user_lon = getattr(request.user.profile, 'longitude', None)

    return render(request, 'vaccinations/nearby_vets.html', {
        'user_lat': user_lat,
        'user_lon': user_lon,
    })


@login_required
def book_vaccination(request, clinic_name):
    user_dogs = request.user.dogs.all()
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')

    if request.method == 'POST':
        dog_id = request.POST.get('dog_id')
        date_val = request.POST.get('date')
        time_val = request.POST.get('time')

        if dog_id and date_val and time_val:
            booking = VaccinationBooking.objects.create(
                user=request.user,
                dog_id=dog_id,
                clinic_name=clinic_name,
                clinic_lat=lat if lat else None,
                clinic_lon=lon if lon else None,
                date=date_val,
                time=time_val,
                status='confirmed'
            )
            messages.success(request, 'Vaccination appointment booked successfully!')
            return redirect('booking_success', booking_id=booking.id)
        else:
            messages.error(request, 'Please fill all required fields.')

    return render(request, 'vaccinations/book_vaccination.html', {
        'clinic_name': clinic_name,
        'user_dogs': user_dogs,
        'lat': lat,
        'lon': lon
    })


@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(VaccinationBooking, id=booking_id, user=request.user)
    return render(request, 'vaccinations/booking_success.html', {
        'booking': booking
    })


# ── Vet Appointment Booking System ──────────────────────────────────
@login_required
def vet_appointment_book(request):
    """Multi-step vet appointment booking wizard."""
    dogs = Dog.objects.filter(owner=request.user)
    user_lat = getattr(request.user.profile, 'latitude', None)
    user_lon = getattr(request.user.profile, 'longitude', None)

    if request.method == 'POST':
        dog_id = request.POST.get('dog_id')
        clinic_name = request.POST.get('clinic_name', '')
        clinic_lat = request.POST.get('clinic_lat')
        clinic_lon = request.POST.get('clinic_lon')
        vet_name = request.POST.get('vet_name', '')
        appt_date = request.POST.get('appointment_date')
        time_slot = request.POST.get('time_slot')
        reason = request.POST.get('reason', 'General Checkup')

        if dog_id and clinic_name and vet_name and appt_date and time_slot:
            booking = VetAppointmentBooking.objects.create(
                user=request.user,
                dog_id=dog_id,
                clinic_name=clinic_name,
                clinic_lat=float(clinic_lat) if clinic_lat else None,
                clinic_lon=float(clinic_lon) if clinic_lon else None,
                vet_name=vet_name,
                appointment_date=appt_date,
                time_slot=time_slot,
                reason=reason,
                status='confirmed'
            )
            messages.success(request, f'✅ Vet appointment confirmed with {vet_name} at {clinic_name}!')
            return redirect('vet_appointment_list')
        else:
            messages.error(request, 'Please complete all booking steps.')

    return render(request, 'vaccinations/vet_appointment_book.html', {
        'dogs': dogs,
        'user_lat': user_lat,
        'user_lon': user_lon,
    })


@login_required
def vet_appointment_list(request):
    """List all vet appointment bookings."""
    appointments = VetAppointmentBooking.objects.filter(user=request.user)
    scheduled = appointments.filter(status__in=['scheduled', 'confirmed'])
    completed = appointments.filter(status='completed')
    cancelled = appointments.filter(status='cancelled')

    return render(request, 'vaccinations/vet_appointment_list.html', {
        'appointments': appointments,
        'scheduled': scheduled,
        'completed': completed,
        'cancelled': cancelled,
    })


# ── Vaccination Timeline Dashboard ──────────────────────────────────
@login_required
def vaccination_timeline(request):
    """Visual vaccination timeline with color coding and AI recommendations."""
    vaccinations = Vaccination.objects.filter(dog__owner=request.user)
    completed = vaccinations.filter(status='completed')
    upcoming = vaccinations.filter(status='upcoming')
    overdue = vaccinations.filter(status='overdue')

    dogs = Dog.objects.filter(owner=request.user)
    all_recommendations = []
    for dog in dogs:
        recs = get_ai_recommendation(dog)
        for r in recs:
            r['dog_name'] = dog.name
            r['dog_id'] = dog.id
        all_recommendations.extend(recs)

    # Notification alerts
    alerts = []
    for v in upcoming:
        if v.next_due_date:
            days = (v.next_due_date - date.today()).days
            if days <= 14:
                alerts.append({
                    'type': 'upcoming',
                    'icon': '🟡',
                    'message': f"{v.dog.name}'s {v.vaccine_name} is due in {days} day(s).",
                    'days': days,
                })
    for v in overdue:
        alerts.append({
            'type': 'overdue',
            'icon': '🔴',
            'message': f"{v.dog.name}'s {v.vaccine_name} is overdue!",
            'days': 0,
        })

    vacc_chart = {
        'completed': completed.count(),
        'upcoming': upcoming.count(),
        'overdue': overdue.count(),
    }

    return render(request, 'vaccinations/vaccination_timeline.html', {
        'vaccinations': vaccinations,
        'completed': completed,
        'upcoming': upcoming,
        'overdue': overdue,
        'recommendations': all_recommendations,
        'alerts': alerts,
        'vacc_chart': json.dumps(vacc_chart),
    })
