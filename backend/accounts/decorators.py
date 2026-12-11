from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def role_required(*allowed_roles):
    """
    Decorator for views that checks whether a user has one of the specified roles.
    Redirects unauthenticated users to login, and unauthorized users to their own dashboard.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.warning(request, "Please log in to access this page.")
                return redirect('login')

            if request.user.role in allowed_roles or request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            messages.error(
                request,
                f"Access denied: Your account role ({request.user.get_role_display()}) does not have permission to view this resource."
            )
            return redirect('dashboard_redirect')
        return _wrapped_view
    return decorator


def student_required(view_func):
    return role_required('STUDENT', 'FACULTY')(view_func)


def faculty_required(view_func):
    return role_required('FACULTY')(view_func)


def maintenance_required(view_func):
    return role_required('MAINTENANCE')(view_func)


def admin_required(view_func):
    return role_required('ADMIN')(view_func)
