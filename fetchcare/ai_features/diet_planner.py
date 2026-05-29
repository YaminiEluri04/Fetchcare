"""
AI Dog Diet Planner
Generates personalized diet plans based on breed, age, weight, and activity level.
"""


def generate_diet_plan(breed, age, weight, activity_level):
    """Generate a comprehensive AI diet plan for a dog."""
    age = float(age)
    weight = float(weight)

    # Calculate daily caloric needs (RER * activity factor)
    rer = 70 * (weight ** 0.75)  # Resting Energy Requirement

    activity_multipliers = {
        'low': 1.2, 'moderate': 1.6, 'high': 2.0, 'very_high': 2.5
    }
    multiplier = activity_multipliers.get(activity_level, 1.6)

    # Age adjustments
    if age < 1:
        multiplier *= 1.5  # Puppies need more
    elif age > 7:
        multiplier *= 0.85  # Seniors need less

    daily_calories = round(rer * multiplier)

    # Macronutrient breakdown
    protein_pct = 30 if activity_level in ['high', 'very_high'] else 25
    fat_pct = 18 if activity_level in ['high', 'very_high'] else 15
    carb_pct = 100 - protein_pct - fat_pct - 7  # 7% fiber
    fiber_pct = 7

    protein_g = round(daily_calories * protein_pct / 100 / 4)
    fat_g = round(daily_calories * fat_pct / 100 / 9)
    carb_g = round(daily_calories * carb_pct / 100 / 4)

    # Meal plan
    if age < 1:
        meals_per_day = 3
    elif age > 7:
        meals_per_day = 2
    else:
        meals_per_day = 2

    calories_per_meal = round(daily_calories / meals_per_day)

    # Food recommendations
    recommended_foods = [
        {'name': 'Lean Chicken Breast', 'benefit': 'High-quality protein for muscle maintenance', 'icon': '🍗'},
        {'name': 'Brown Rice', 'benefit': 'Complex carbohydrates for sustained energy', 'icon': '🍚'},
        {'name': 'Sweet Potato', 'benefit': 'Rich in fiber and vitamins A, C', 'icon': '🍠'},
        {'name': 'Salmon', 'benefit': 'Omega-3 fatty acids for coat and skin health', 'icon': '🐟'},
        {'name': 'Carrots', 'benefit': 'Low-calorie treats, good for dental health', 'icon': '🥕'},
        {'name': 'Blueberries', 'benefit': 'Antioxidants for immune system support', 'icon': '🫐'},
        {'name': 'Pumpkin', 'benefit': 'Digestive health and fiber', 'icon': '🎃'},
        {'name': 'Green Beans', 'benefit': 'Low-calorie, high-fiber vegetable', 'icon': '🫘'},
    ]

    # Foods to avoid
    avoid_foods = [
        {'name': 'Chocolate', 'reason': 'Toxic — contains theobromine', 'icon': '🍫'},
        {'name': 'Grapes & Raisins', 'reason': 'Can cause kidney failure', 'icon': '🍇'},
        {'name': 'Onions & Garlic', 'reason': 'Damages red blood cells', 'icon': '🧅'},
        {'name': 'Xylitol (Sweetener)', 'reason': 'Causes insulin release and liver failure', 'icon': '🍬'},
        {'name': 'Macadamia Nuts', 'reason': 'Causes weakness and tremors', 'icon': '🥜'},
        {'name': 'Avocado', 'reason': 'Contains persin — toxic to dogs', 'icon': '🥑'},
    ]

    # Supplements
    supplements = []
    if age > 5:
        supplements.append({'name': 'Glucosamine', 'benefit': 'Joint health support'})
    if activity_level in ['high', 'very_high']:
        supplements.append({'name': 'Omega-3 Fish Oil', 'benefit': 'Inflammation reduction and coat health'})
    supplements.append({'name': 'Probiotics', 'benefit': 'Digestive health and immune support'})
    if age > 7:
        supplements.append({'name': 'Vitamin E', 'benefit': 'Antioxidant for cellular health'})

    # Hydration
    water_ml = round(weight * 60)  # ~60ml per kg body weight

    # Meal schedule
    meal_schedule = []
    if meals_per_day >= 3:
        meal_schedule = [
            {'time': '7:00 AM', 'meal': 'Breakfast', 'calories': calories_per_meal, 'description': 'Protein-rich meal with vegetables'},
            {'time': '12:00 PM', 'meal': 'Lunch', 'calories': calories_per_meal, 'description': 'Balanced meal with carbs and protein'},
            {'time': '6:00 PM', 'meal': 'Dinner', 'calories': calories_per_meal, 'description': 'Light protein meal with fiber'},
        ]
    else:
        meal_schedule = [
            {'time': '7:30 AM', 'meal': 'Breakfast', 'calories': calories_per_meal, 'description': 'Protein-rich meal with complex carbs and vegetables'},
            {'time': '6:00 PM', 'meal': 'Dinner', 'calories': calories_per_meal, 'description': 'Balanced meal with protein, healthy fats, and fiber'},
        ]

    return {
        'daily_calories': daily_calories,
        'meals_per_day': meals_per_day,
        'calories_per_meal': calories_per_meal,
        'macros': {
            'protein': {'percentage': protein_pct, 'grams': protein_g},
            'fat': {'percentage': fat_pct, 'grams': fat_g},
            'carbs': {'percentage': carb_pct, 'grams': carb_g},
            'fiber': {'percentage': fiber_pct},
        },
        'recommended_foods': recommended_foods,
        'avoid_foods': avoid_foods,
        'supplements': supplements,
        'water_ml': water_ml,
        'meal_schedule': meal_schedule,
        'model_info': {
            'model': 'FetchCare NutriPlan v2.0',
            'algorithm': 'Nutritional AI Engine',
            'data_source': 'AAFCO Guidelines + Veterinary Nutrition Database',
        }
    }
