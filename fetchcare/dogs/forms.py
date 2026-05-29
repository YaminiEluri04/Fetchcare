from django import forms
from .models import Dog, VetAppointment, ActivityLog


class DogForm(forms.ModelForm):
    class Meta:
        model = Dog
        fields = ['name', 'breed', 'age', 'weight', 'gender', 'photo', 'medical_history', 'activity_level']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Dog name'}),
            'breed': forms.Select(attrs={'class': 'form-input'}),
            'age': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Age in years', 'step': '0.1'}),
            'weight': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Weight in kg', 'step': '0.1'}),
            'gender': forms.Select(attrs={'class': 'form-input'}),
            'photo': forms.FileInput(attrs={'class': 'form-input'}),
            'medical_history': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Medical history...'}),
            'activity_level': forms.Select(attrs={'class': 'form-input'}),
        }


class VetAppointmentForm(forms.ModelForm):
    class Meta:
        model = VetAppointment
        fields = ['dog', 'vet_name', 'vet_clinic', 'vet_phone', 'appointment_date', 'reason', 'notes']
        widgets = {
            'dog': forms.Select(attrs={'class': 'form-input'}),
            'vet_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Vet name'}),
            'vet_clinic': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Clinic name'}),
            'vet_phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Phone number'}),
            'appointment_date': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'reason': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'Reason for visit'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'Additional notes'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dog'].queryset = Dog.objects.filter(owner=user)


class ActivityLogForm(forms.ModelForm):
    class Meta:
        model = ActivityLog
        fields = ['dog', 'activity_type', 'duration_minutes', 'date', 'notes']
        widgets = {
            'dog': forms.Select(attrs={'class': 'form-input'}),
            'activity_type': forms.Select(attrs={'class': 'form-input'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': 'Duration in minutes'}),
            'date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dog'].queryset = Dog.objects.filter(owner=user)
