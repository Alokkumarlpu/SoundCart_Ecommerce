from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect


def home(request):
    return render(request, 'pages/home.html')


def about(request):
    return render(request, 'pages/about.html')


def collections(request):
    return render(request, 'pages/collections.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if all([name, email, subject, message]):
            try:
                send_mail(
                    f'Contact Form: {subject}',
                    f'From: {name} <{email}>\n\n{message}',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
                messages.success(request, 'Your message has been sent successfully!')
            except:
                messages.error(request, 'Failed to send message. Please try again.')
        else:
            messages.error(request, 'Please fill all fields.')
        return redirect('pages:contact')
    
    return render(request, 'pages/contact.html')
