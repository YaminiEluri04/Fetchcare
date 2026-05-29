from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Dog, Notification, VetAppointment, ActivityLog
from .forms import DogForm, VetAppointmentForm, ActivityLogForm


@login_required
def dog_list(request):
    dogs = Dog.objects.filter(owner=request.user)
    return render(request, 'dogs/dog_list.html', {'dogs': dogs})


@login_required
def dog_detail(request, pk):
    dog = get_object_or_404(Dog, pk=pk, owner=request.user)
    vaccinations = dog.vaccinations.all()
    appointments = dog.appointments.all()[:5]
    activities = dog.activities.all()[:7]
    return render(request, 'dogs/dog_detail.html', {
        'dog': dog, 'vaccinations': vaccinations,
        'appointments': appointments, 'activities': activities
    })


@login_required
def dog_create(request):
    if request.method == 'POST':
        form = DogForm(request.POST, request.FILES)
        if form.is_valid():
            dog = form.save(commit=False)
            dog.owner = request.user
            dog.save()
            messages.success(request, f'{dog.name} has been added! 🐶')
            return redirect('dog_detail', pk=dog.pk)
    else:
        form = DogForm()
    return render(request, 'dogs/dog_form.html', {'form': form, 'title': 'Add New Dog'})


@login_required
def dog_edit(request, pk):
    dog = get_object_or_404(Dog, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = DogForm(request.POST, request.FILES, instance=dog)
        if form.is_valid():
            form.save()
            messages.success(request, f'{dog.name}\'s profile updated! 🎉')
            return redirect('dog_detail', pk=dog.pk)
    else:
        form = DogForm(instance=dog)
    return render(request, 'dogs/dog_form.html', {'form': form, 'title': f'Edit {dog.name}'})


@login_required
def dog_delete(request, pk):
    dog = get_object_or_404(Dog, pk=pk, owner=request.user)
    if request.method == 'POST':
        name = dog.name
        dog.delete()
        messages.success(request, f'{name} has been removed.')
        return redirect('dog_list')
    return render(request, 'dogs/dog_confirm_delete.html', {'dog': dog})


# Notifications
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user)
    return render(request, 'dogs/notifications.html', {'notifications': notifications})


@login_required
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notifications')


# Vet Appointments
@login_required
def appointment_list(request):
    appointments = VetAppointment.objects.filter(dog__owner=request.user)
    return render(request, 'dogs/appointment_list.html', {'appointments': appointments})


@login_required
def appointment_create(request):
    if request.method == 'POST':
        form = VetAppointmentForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Vet appointment booked! 🏥')
            return redirect('appointments')
    else:
        form = VetAppointmentForm(request.user)
    return render(request, 'dogs/appointment_form.html', {'form': form, 'title': 'Book Appointment'})


# Activity Tracker
@login_required
def activity_list(request):
    activities = ActivityLog.objects.filter(dog__owner=request.user)
    return render(request, 'dogs/activity_list.html', {'activities': activities})


@login_required
def activity_create(request):
    if request.method == 'POST':
        form = ActivityLogForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity logged! 🐕')
            return redirect('activities')
    else:
        form = ActivityLogForm(request.user)
    return render(request, 'dogs/activity_form.html', {'form': form, 'title': 'Log Activity'})
