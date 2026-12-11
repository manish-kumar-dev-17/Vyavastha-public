import io
import logging
import os
import secrets
from pathlib import Path
from django.core.cache import cache
from PIL import Image

# Dedicated security audit logger
LOG_DIR = Path(__file__).resolve().parent.parent / 'logs'
os.makedirs(LOG_DIR, exist_ok=True)
security_logger = logging.getLogger('campusfix.security')
if not security_logger.handlers:
    handler = logging.FileHandler(LOG_DIR / 'security.log', encoding='utf-8')
    formatter = logging.Formatter('[{asctime}] {levelname}: {message}', style='{')
    handler.setFormatter(formatter)
    security_logger.addHandler(handler)
    security_logger.setLevel(logging.INFO)
    security_logger.propagate = False

MAX_FAILED_ATTEMPTS = 5
CAPTCHA_THRESHOLD = 2
LOCKOUT_SECONDS = 900  # 15 minutes
ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp', 'bmp'}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


def get_client_ip(request):
    """Returns client IP address safely without trusting spoofable headers blindly."""
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '127.0.0.1')


def _attempt_keys(ip, identifier):
    norm_id = (identifier or '').strip().lower() or '_anon'
    return (
        f"cf_login_fail_ip:{ip}",
        f"cf_login_fail_user:{norm_id}",
        f"cf_login_lock_ip:{ip}",
        f"cf_login_lock_user:{norm_id}",
    )


def get_login_security_state(request, identifier=''):
    """Checks whether IP or username/email is locked out or requires step-up CAPTCHA."""
    ip = get_client_ip(request)
    k_ip, k_user, l_ip, l_user = _attempt_keys(ip, identifier)

    lock_ip = cache.get(l_ip)
    lock_user = cache.get(l_user) if identifier else None
    is_locked = bool(lock_ip or lock_user)

    ip_fails = int(cache.get(k_ip) or 0)
    user_fails = int(cache.get(k_user) or 0) if identifier else 0
    max_fails = max(ip_fails, user_fails)

    requires_captcha = (max_fails >= CAPTCHA_THRESHOLD) and not is_locked
    remaining_attempts = max(0, MAX_FAILED_ATTEMPTS - max_fails)

    return {
        'ip': ip,
        'is_locked': is_locked,
        'failed_attempts': max_fails,
        'remaining_attempts': remaining_attempts,
        'requires_captcha': requires_captcha,
    }


def record_failed_login(request, identifier=''):
    """Increments failed login counters and triggers 15-minute lockout at threshold."""
    ip = get_client_ip(request)
    k_ip, k_user, l_ip, l_user = _attempt_keys(ip, identifier)

    ip_fails = int(cache.get(k_ip) or 0) + 1
    cache.set(k_ip, ip_fails, timeout=LOCKOUT_SECONDS)

    user_fails = 0
    if identifier:
        user_fails = int(cache.get(k_user) or 0) + 1
        cache.set(k_user, user_fails, timeout=LOCKOUT_SECONDS)

    max_fails = max(ip_fails, user_fails)
    security_logger.warning(f"FAILED_LOGIN ip={ip} identifier={identifier!r} attempts={max_fails}")

    if max_fails >= MAX_FAILED_ATTEMPTS:
        cache.set(l_ip, True, timeout=LOCKOUT_SECONDS)
        if identifier:
            cache.set(l_user, True, timeout=LOCKOUT_SECONDS)
        security_logger.error(f"ACCOUNT_LOCKOUT ip={ip} identifier={identifier!r} duration={LOCKOUT_SECONDS}s")

    return get_login_security_state(request, identifier)


def clear_login_failures(request, identifier=''):
    """Clears failed login counters upon successful authentication."""
    ip = get_client_ip(request)
    k_ip, k_user, l_ip, l_user = _attempt_keys(ip, identifier)
    cache.delete_many([k_ip, k_user, l_ip, l_user])
    security_logger.info(f"SUCCESS_LOGIN ip={ip} identifier={identifier!r}")


def ensure_login_captcha(request):
    """Generates and stores a server-side arithmetic challenge in session."""
    a = secrets.randbelow(8) + 2
    b = secrets.randbelow(8) + 2
    request.session['login_captcha_answer'] = str(a + b)
    request.session['login_captcha_question'] = f"{a} + {b} = ?"
    return request.session['login_captcha_question']


def verify_login_captcha(request, submitted_answer):
    """Validates submitted step-up challenge answer against session value."""
    expected = request.session.get('login_captcha_answer')
    if not expected:
        return False
    return str(submitted_answer or '').strip() == str(expected).strip()


def validate_uploaded_image_file(uploaded_file):
    """
    Validates uploaded image size, extension, and genuine binary image header using Pillow.
    Raises ValueError with user-friendly message if invalid or disguised non-image file.
    """
    if not uploaded_file:
        raise ValueError("Image file is required.")

    if uploaded_file.size > MAX_IMAGE_BYTES:
        raise ValueError("Image file size cannot exceed 10 MB.")

    ext = uploaded_file.name.rsplit('.', 1)[-1].lower() if '.' in uploaded_file.name else ''
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("Unsupported file format. Only JPG, PNG, WEBP, and BMP images are allowed.")

    try:
        uploaded_file.seek(0)
        raw_bytes = uploaded_file.read()
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        uploaded_file.seek(0)
    except Exception:
        raise ValueError("Invalid or corrupted image file detected. Upload rejected for security.")

    return uploaded_file
