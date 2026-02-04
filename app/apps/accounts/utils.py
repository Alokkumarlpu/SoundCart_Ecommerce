import random

from django.core.mail import send_mail
from django.conf import settings


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp(email, otp):
    send_mail(
        'Your Login OTP',
        f'Your OTP is {otp}. It expires in 5 minutes.',
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
