import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import ChatHistory
from .gemini_service import get_ai_response

@login_required
def chat_view(request):
    history = ChatHistory.objects.filter(user=request.user).order_by('created_at')[:50]
    return render(request, 'chatbot/chat.html', {'chat_history': history})

@login_required
@require_POST
def chat_api(request):
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        if not message:
            return JsonResponse({'error': 'Message is empty'}, status=400)
            
        # Get response from AI service
        response = get_ai_response(message, request.user)
        
        # Save to chat history
        ChatHistory.objects.create(
            user=request.user,
            message=message,
            response=response
        )
        
        return JsonResponse({'response': response})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
