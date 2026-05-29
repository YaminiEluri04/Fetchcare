from django import forms
from .models import Vaccination, VetAppointmentBooking
from dogs.models import Dog


class VaccinationForm(forms.ModelForm):
    class Meta:
        model = Vaccination
        fields = ['dog', 'vaccine_name', 'date_given', 'next_due_date', 'status', 'vet_name', 'notes']
        widgets = {
            'dog': forms.Select(attrs={'class': 'form-input'}),
            'vaccine_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g., Rabies, DHPP, Bordetella'}),
            'date_given': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'next_due_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'vet_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Veterinarian name'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dog'].queryset = Dog.objects.filter(owner=user)


class SmartVaccinationForm(forms.ModelForm):
    vet_clinic_name = forms.CharField(
        max_length=255, required=False,
        widget=forms.HiddenInput(attrs={'id': 'id_vet_clinic_name'})
    )
    veterinarian_name = forms.CharField(
        max_length=200, required=False,
        widget=forms.HiddenInput(attrs={'id': 'id_veterinarian_name'})
    )

    class Meta:
        model = Vaccination
        fields = ['dog', 'vaccine_name', 'booking_date', 'time_slot', 'notes']
        widgets = {
            'dog': forms.Select(attrs={'class': 'form-input smart-dog-select', 'id': 'smart-dog-select'}),
            'vaccine_name': forms.Select(attrs={'class': 'form-input', 'id': 'smart-vaccine-select'}),
            'booking_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date', 'id': 'id_booking_date'}),
            'time_slot': forms.Select(attrs={'class': 'form-input', 'id': 'id_time_slot'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'Additional notes...'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dog'].queryset = Dog.objects.filter(owner=user)
        # vaccine_name will be populated by JS, use a text field fallback
        self.fields['vaccine_name'] = forms.CharField(
            max_length=200,
            widget=forms.Select(attrs={
                'class': 'form-input', 'id': 'smart-vaccine-select',
            })
        )
        self.fields['vaccine_name'].widget.choices = [('', 'Select a dog first to see suggestions...')]

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.vet_clinic = self.cleaned_data.get('vet_clinic_name', '')
        instance.vet_name = self.cleaned_data.get('veterinarian_name', '')
        instance.status = 'upcoming'
        if commit:
            instance.save()
        return instance


class VetAppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = VetAppointmentBooking
        fields = ['dog', 'appointment_date', 'time_slot', 'reason']
        widgets = {
            'dog': forms.Select(attrs={'class': 'form-input'}),
            'appointment_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'time_slot': forms.Select(attrs={'class': 'form-input'}),
            'reason': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'Reason for visit...'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dog'].queryset = Dog.objects.filter(owner=user)
