from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from .engine import get_chatbot_response


@csrf_exempt
def chat_message(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            if not message.strip():
                return JsonResponse({'error': 'Empty message'}, status=400)

            result = get_chatbot_response(message)
            return JsonResponse({
                'response': result['response'],
                'intent': result['intent'],
                'confidence': result['confidence'],
            })
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return JsonResponse({'error': 'POST method required'}, status=405)
