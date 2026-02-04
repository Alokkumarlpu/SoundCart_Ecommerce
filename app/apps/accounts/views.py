from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, OTPForm, RegisterForm
from .models import EmailOTP, User
from .utils import generate_otp, send_otp


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('accounts:login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            otp = generate_otp()
            EmailOTP.objects.create(user=user, otp=otp)
            send_otp(user.email, otp)
            request.session['otp_user_id'] = user.id
            messages.info(request, 'OTP sent to your email.')
            return redirect('accounts:verify_otp')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@require_POST
def quick_login_view(request):
    """Quick login for demo accounts - bypasses OTP"""
    email = request.POST.get('email')
    password = request.POST.get('password')
    
    # Only allow specific test accounts
    test_accounts = [
        'admin@soundkart.com',
        'shopkeeper@soundkart.com',
        'user@soundkart.com'
    ]
    
    if email not in test_accounts:
        messages.error(request, 'Quick login only available for test accounts.')
        return redirect('accounts:login')
    
    user = authenticate(request, email=email, password=password)
    if user:
        login(request, user)
        messages.success(request, f'Welcome! Logged in as {user.user_type}.')
        return redirect('pages:home')
    else:
        messages.error(request, 'Invalid credentials.')
        return redirect('accounts:login')


def verify_otp_view(request):
    user_id = request.session.get('otp_user_id')
    if not user_id:
        messages.error(request, 'Please log in first.')
        return redirect('accounts:login')

    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            otp_qs = EmailOTP.objects.filter(user_id=user_id, otp=otp, is_used=False).order_by('-created_at')
            if otp_qs.exists():
                otp_obj = otp_qs.first()
                if otp_obj.is_expired():
                    messages.error(request, 'OTP expired. Please log in again.')
                    return redirect('accounts:login')
                otp_obj.is_used = True
                otp_obj.save()
                login(request, otp_obj.user)
                request.session.pop('otp_user_id', None)
                return redirect('pages:home')
            messages.error(request, 'Invalid OTP.')
    else:
        form = OTPForm()

    return render(request, 'accounts/otp_verify.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('pages:home')

