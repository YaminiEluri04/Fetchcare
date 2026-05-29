"""
AI Vaccination Recommendation Engine
Provides smart vaccine suggestions based on dog age/breed and vaccination history.
"""
import random
from datetime import date, timedelta


# Vaccine schedules by age bracket (age in years)
VACCINE_SCHEDULE = {
    'puppy_6_8_weeks': {
        'age_range': (0, 0.17),  # 0-2 months
        'vaccines': [
            {'name': 'DHPP Vaccine (1st Dose)', 'description': 'Distemper, Hepatitis, Parainfluenza, Parvovirus'},
            {'name': 'Parvovirus Vaccine', 'description': 'Protection against canine parvovirus'},
            {'name': 'Distemper Vaccine', 'description': 'Protection against canine distemper'},
        ]
    },
    'puppy_10_12_weeks': {
        'age_range': (0.17, 0.25),  # 2-3 months
        'vaccines': [
            {'name': 'DHPP Vaccine (2nd Dose)', 'description': 'Booster for core protection'},
            {'name': 'Rabies Vaccine', 'description': 'First rabies vaccination'},
            {'name': 'Leptospirosis Vaccine', 'description': 'Protection against leptospira bacteria'},
        ]
    },
    'puppy_14_16_weeks': {
        'age_range': (0.25, 0.42),  # 3-5 months
        'vaccines': [
            {'name': 'DHPP Booster', 'description': 'Final puppy booster for core vaccines'},
            {'name': 'Rabies Booster', 'description': 'Rabies vaccine booster'},
            {'name': 'Bordetella Vaccine', 'description': 'Kennel cough prevention'},
        ]
    },
    'puppy_6_months': {
        'age_range': (0.42, 1.0),  # 5-12 months
        'vaccines': [
            {'name': 'DHPP Final Booster', 'description': 'Completing the puppy series'},
            {'name': 'Lyme Disease Vaccine', 'description': 'Protection against Borrelia burgdorferi'},
            {'name': 'Canine Influenza Vaccine', 'description': 'Protection against dog flu'},
        ]
    },
    'adult': {
        'age_range': (1.0, 100),  # 1+ years
        'vaccines': [
            {'name': 'Rabies Booster (Annual)', 'description': 'Annual rabies vaccination'},
            {'name': 'DHPP Annual Booster', 'description': 'Annual core vaccine booster'},
            {'name': 'Bordetella Vaccine (Annual)', 'description': 'Annual kennel cough prevention'},
            {'name': 'Lyme Disease Vaccine', 'description': 'Tick-borne disease prevention'},
            {'name': 'Canine Influenza Booster', 'description': 'Annual flu protection'},
            {'name': 'Leptospirosis Booster', 'description': 'Annual lepto booster'},
        ]
    }
}

# Breed-specific additional recommendations
BREED_SPECIFIC = {
    'labrador': ['Lyme Disease Vaccine', 'Canine Influenza Vaccine'],
    'golden': ['Lyme Disease Vaccine', 'Canine Influenza Vaccine'],
    'german_shepherd': ['DHPP Booster', 'Rabies Booster (Annual)'],
    'bulldog': ['Bordetella Vaccine', 'Canine Influenza Vaccine'],
    'beagle': ['Lyme Disease Vaccine', 'Leptospirosis Booster'],
    'husky': ['DHPP Annual Booster', 'Bordetella Vaccine (Annual)'],
    'pug': ['Bordetella Vaccine', 'Canine Influenza Vaccine'],
    'rottweiler': ['Rabies Booster (Annual)', 'DHPP Annual Booster'],
    'default': ['Rabies Booster (Annual)', 'DHPP Annual Booster'],
}

# Simulated veterinarian names for clinics
VET_NAMES_POOL = [
    'Dr. Rahul Sharma', 'Dr. Sneha Reddy', 'Dr. Akash Verma',
    'Dr. Priya Singh', 'Dr. Vikram Patel', 'Dr. Ananya Gupta',
    'Dr. Deepak Mehta', 'Dr. Kavya Nair', 'Dr. Suresh Kumar',
    'Dr. Isha Kapoor', 'Dr. Arjun Das', 'Dr. Meera Iyer',
    'Dr. Rohan Joshi', 'Dr. Neha Saxena', 'Dr. Aditya Rao',
]

VET_SPECIALIZATIONS = [
    'General Veterinary', 'Small Animal Surgery', 'Canine Nutrition',
    'Emergency Care', 'Orthopedic Specialist', 'Dermatology',
    'Internal Medicine', 'Dental Care', 'Vaccination Specialist',
]


def get_recommended_vaccines(dog_age_years, breed='mixed'):
    """
    Returns recommended vaccines based on dog age bracket.
    dog_age_years: float (e.g., 0.25 = 3 months, 1.0 = 1 year)
    """
    age = float(dog_age_years)
    recommended = []

    for bracket_name, bracket_data in VACCINE_SCHEDULE.items():
        min_age, max_age = bracket_data['age_range']
        if min_age <= age < max_age:
            recommended = bracket_data['vaccines']
            break

    if not recommended:
        recommended = VACCINE_SCHEDULE['adult']['vaccines']

    return recommended


def get_age_bracket_label(dog_age_years):
    """Returns human-readable age bracket label."""
    age = float(dog_age_years)
    if age < 0.17:
        return 'Puppy (6-8 weeks)'
    elif age < 0.25:
        return 'Puppy (10-12 weeks)'
    elif age < 0.42:
        return 'Puppy (14-16 weeks)'
    elif age < 1.0:
        return 'Puppy (6-12 months)'
    else:
        return 'Adult Dog'


def get_ai_recommendation(dog):
    """
    AI recommendation engine that checks vaccination history and suggests
    what the dog needs next, with urgency levels.
    """
    from vaccinations.models import Vaccination

    recommendations = []
    vaccinations = Vaccination.objects.filter(dog=dog).order_by('-date_given')
    completed_vaccine_names = [v.vaccine_name.lower() for v in vaccinations.filter(status='completed')]

    # Get recommended vaccines for this age
    recommended = get_recommended_vaccines(dog.age, dog.breed)

    # Check what's missing
    for vaccine in recommended:
        vaccine_lower = vaccine['name'].lower()
        is_done = any(vaccine_lower in cv or cv in vaccine_lower for cv in completed_vaccine_names)
        if not is_done:
            recommendations.append({
                'vaccine': vaccine['name'],
                'description': vaccine['description'],
                'urgency': 'high' if 'rabies' in vaccine_lower else 'medium',
                'message': f"Your dog {dog.name} is due for {vaccine['name']}.",
            })

    # Check for overdue boosters
    overdue = vaccinations.filter(status='overdue')
    for vacc in overdue:
        recommendations.append({
            'vaccine': vacc.vaccine_name,
            'description': 'This vaccine is overdue and should be given immediately.',
            'urgency': 'critical',
            'message': f"⚠️ {dog.name}'s {vacc.vaccine_name} is overdue! Please schedule immediately.",
        })

    # Check upcoming due dates
    upcoming = vaccinations.filter(status='upcoming', next_due_date__isnull=False)
    for vacc in upcoming:
        if vacc.next_due_date:
            days_until = (vacc.next_due_date - date.today()).days
            if days_until <= 7:
                recommendations.append({
                    'vaccine': vacc.vaccine_name,
                    'description': f'Due in {days_until} day(s)',
                    'urgency': 'high',
                    'message': f"🔔 {dog.name}'s {vacc.vaccine_name} booster is due in {days_until} days.",
                })

    # If no specific recommendations, give a general one
    if not recommendations:
        age_bracket = get_age_bracket_label(dog.age)
        recommendations.append({
            'vaccine': 'All up to date',
            'description': f'{dog.name} ({age_bracket}) has all recommended vaccines.',
            'urgency': 'low',
            'message': f"✅ Great job! {dog.name}'s vaccinations are up to date.",
        })

    return recommendations


def get_simulated_vets(clinic_name=''):
    """
    Returns a list of simulated veterinarians for a clinic.
    Uses deterministic seeding based on clinic name for consistency.
    """
    if clinic_name:
        seed = sum(ord(c) for c in clinic_name)
        rng = random.Random(seed)
    else:
        rng = random.Random()

    num_vets = rng.randint(2, 4)
    selected_vets = rng.sample(VET_NAMES_POOL, min(num_vets, len(VET_NAMES_POOL)))

    vets = []
    for vet_name in selected_vets:
        vets.append({
            'name': vet_name,
            'specialization': rng.choice(VET_SPECIALIZATIONS),
            'experience': rng.randint(3, 20),
            'rating': round(rng.uniform(4.0, 5.0), 1),
        })
    return vets
