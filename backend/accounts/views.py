from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import StudentRegistrationForm, FacultyRegistrationForm, UserLoginForm, UserProfileForm
from .models import User
from .security import (
    get_login_security_state,
    record_failed_login,
    clear_login_failures,
    ensure_login_captcha,
    verify_login_captcha,
    security_logger,
    get_client_ip,
)


def login_view(request):
    """
    Role-aware authentication portal hardened with brute-force lockout,
    adaptive CAPTCHA challenge, session rotation, and open-redirect protection.
    """
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    next_url = request.GET.get('next', '')
    identifier = request.POST.get('username', '').strip() if request.method == 'POST' else ''
    sec_state = get_login_security_state(request, identifier)
    captcha_question = None

    if request.method == 'POST':
        form = UserLoginForm(request.POST)

        # 1. Enforce 15-minute lockout if threshold exceeded
        if sec_state['is_locked']:
            security_logger.warning(f"BLOCKED_LOCKED_LOGIN ip={sec_state['ip']} identifier={identifier!r}")
            messages.error(
                request,
                "Account temporarily locked due to too many failed login attempts. Please wait 15 minutes and try again."
            )
            return render(request, 'accounts/login.html', {
                'form': form,
                'next': next_url,
                'is_locked': True,
                'remaining_attempts': 0,
            }, status=429)

        # 2. Enforce adaptive step-up security challenge after 2 failed attempts
        if sec_state['requires_captcha']:
            captcha_input = request.POST.get('captcha_answer', '')
            if not verify_login_captcha(request, captcha_input):
                sec_state = record_failed_login(request, identifier)
                captcha_question = ensure_login_captcha(request)
                messages.error(request, "Security verification failed. Please solve the math challenge accurately.")
                return render(request, 'accounts/login.html', {
                    'form': form,
                    'next': next_url,
                    'is_locked': sec_state['is_locked'],
                    'requires_captcha': sec_state['requires_captcha'],
                    'captcha_question': captcha_question,
                    'remaining_attempts': sec_state['remaining_attempts'],
                }, status=429 if sec_state['is_locked'] else 200)

        if form.is_valid():
            user = form.cleaned_data['user']
            clear_login_failures(request, identifier)
            login(request, user)
            request.session.cycle_key()
            request.session.pop('login_captcha_answer', None)
            request.session.pop('login_captcha_question', None)

            messages.success(request, f"Welcome back, {user.get_full_name() or user.username}! Signed in as {user.get_role_display()}.")

            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('dashboard_redirect')
        else:
            sec_state = record_failed_login(request, identifier)
            if sec_state['requires_captcha']:
                captcha_question = ensure_login_captcha(request)
            if sec_state['is_locked']:
                messages.error(
                    request,
                    "Too many failed login attempts. Access is temporarily locked for 15 minutes."
                )
            else:
                messages.error(
                    request,
                    f"Invalid credentials. {sec_state['remaining_attempts']} attempt(s) remaining before temporary lockout."
                )
    else:
        form = UserLoginForm()
        if sec_state['requires_captcha']:
            captcha_question = ensure_login_captcha(request)

    return render(request, 'accounts/login.html', {
        'form': form,
        'next': next_url,
        'is_locked': sec_state['is_locked'],
        'requires_captcha': sec_state['requires_captcha'],
        'captcha_question': captcha_question,
        'remaining_attempts': sec_state['remaining_attempts'],
    }, status=429 if sec_state['is_locked'] else 200)


def register_view(request):
    """
    Self-service registration for Students and Faculty members.
    """
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    account_type = request.GET.get('type', 'student')
    student_form = StudentRegistrationForm(prefix='student')
    faculty_form = FacultyRegistrationForm(prefix='faculty')

    if request.method == 'POST':
        action_type = request.POST.get('account_type', 'student')
        if action_type == 'faculty':
            faculty_form = FacultyRegistrationForm(request.POST, prefix='faculty')
            if faculty_form.is_valid():
                user = faculty_form.save()
                login(request, user)
                messages.success(request, f"Faculty registration successful! Welcome, Prof. {user.last_name or user.username}.")
                return redirect('dashboard_redirect')
            else:
                account_type = 'faculty'
                messages.error(request, "Please fix the errors in the faculty registration form.")
        else:
            student_form = StudentRegistrationForm(request.POST, prefix='student')
            if student_form.is_valid():
                user = student_form.save()
                login(request, user)
                messages.success(request, f"Student registration successful! Welcome, {user.first_name or user.username}.")
                return redirect('dashboard_redirect')
            else:
                account_type = 'student'
                messages.error(request, "Please fix the errors in the student registration form.")

    return render(request, 'accounts/register.html', {
        'student_form': student_form,
        'faculty_form': faculty_form,
        'account_type': account_type,
    })


def logout_view(request):
    """
    Secure logout termination with session flush and audit log.
    """
    if request.user.is_authenticated:
        security_logger.info(f"LOGOUT ip={get_client_ip(request)} user={request.user.username!r}")
    logout(request)
    request.session.flush()
    messages.info(request, "You have been logged out securely.")
    return redirect('login')


@login_required
def dashboard_redirect_view(request):
    """
    Dynamic role router dispatching authenticated users to their specific subsystem.
    """
    user = request.user
    if user.is_admin_user:
        return redirect('admin_dashboard')
    elif user.is_maintenance_staff:
        return redirect('maintenance_dashboard')
    else:
        return redirect('student_dashboard')


@login_required
def profile_view(request):
    """
    Stakeholder profile and contact settings view.
    """
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile details have been updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Please review the form errors below.")
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'user': request.user,
    })
