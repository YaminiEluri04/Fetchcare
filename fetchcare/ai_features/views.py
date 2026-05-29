from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from dogs.models import Dog
from .breed_detector import detect_breed
from .health_predictor import predict_health_risks
from .mood_detector import detect_mood
from .diet_planner import generate_diet_plan
from .report_generator import generate_health_report_pdf


@login_required
def breed_detection(request):
    result = None
    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']
        result = detect_breed(image)
        result['uploaded_image'] = image
    return render(request, 'ai_features/breed_detection.html', {'result': result})


@login_required
def health_prediction(request):
    result = None
    dogs = Dog.objects.filter(owner=request.user)
    selected_dog = None

    if request.method == 'POST':
        dog_id = request.POST.get('dog_id')
        if dog_id:
            selected_dog = get_object_or_404(Dog, pk=dog_id, owner=request.user)
            result = predict_health_risks(
                selected_dog.age, selected_dog.weight,
                selected_dog.breed, selected_dog.activity_level
            )
    return render(request, 'ai_features/health_prediction.html', {
        'result': result, 'dogs': dogs, 'selected_dog': selected_dog
    })


@login_required
def mood_detection(request):
    result = None
    if request.method == 'POST' and request.FILES.get('image'):
        image = request.FILES['image']
        result = detect_mood(image)
    return render(request, 'ai_features/mood_detection.html', {'result': result})


@login_required
def diet_planner_view(request):
    result = None
    dogs = Dog.objects.filter(owner=request.user)
    selected_dog = None

    if request.method == 'POST':
        dog_id = request.POST.get('dog_id')
        if dog_id:
            selected_dog = get_object_or_404(Dog, pk=dog_id, owner=request.user)
            result = generate_diet_plan(
                selected_dog.breed, selected_dog.age,
                selected_dog.weight, selected_dog.activity_level
            )
    return render(request, 'ai_features/diet_planner.html', {
        'result': result, 'dogs': dogs, 'selected_dog': selected_dog
    })


@login_required
def health_report(request, dog_id):
    dog = get_object_or_404(Dog, pk=dog_id, owner=request.user)
    vaccinations = dog.vaccinations.all()
    health_data = predict_health_risks(dog.age, dog.weight, dog.breed, dog.activity_level)
    return render(request, 'ai_features/health_report.html', {
        'dog': dog, 'vaccinations': vaccinations, 'health_data': health_data
    })


@login_required
def download_health_report(request, dog_id):
    dog = get_object_or_404(Dog, pk=dog_id, owner=request.user)
    vaccinations = dog.vaccinations.all()
    health_data = predict_health_risks(dog.age, dog.weight, dog.breed, dog.activity_level)

    buffer = generate_health_report_pdf(dog, vaccinations, health_data)
    if buffer:
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="FetchCare_HealthReport_{dog.name}.pdf"'
        return response
    else:
        return HttpResponse("PDF generation is not available. Please install reportlab.", status=500)
