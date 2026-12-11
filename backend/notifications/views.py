from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Notification


@login_required
def notifications_list_view(request):
    """
    Notifications inbox listing all status updates and alerts.
    """
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    # Mark unread as read
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return render(request, 'notifications/list.html', {'notifications': notifications})
