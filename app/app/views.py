from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings

def index(request):
    message_sent = False
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        send_mail(
            subject,
            f"Message from {name} <{email}>:\n\n{message}",
            settings.EMAIL_HOST_USER,
            [email],
            fail_silently=False,
        )
        message_sent = True
    
    return render(request, 'index.html', {'message_sent': message_sent})