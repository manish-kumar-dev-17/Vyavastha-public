from django.db import models
from django.conf import settings
from issues.models import IssueTicket


class Notification(models.Model):
    """
    Real-time stakeholder alerts for status updates, assignments, and verification requests.
    """
    TYPE_STATUS_UPDATE = 'STATUS_UPDATE'
    TYPE_ASSIGNMENT = 'ASSIGNMENT'
    TYPE_SLA_WARNING = 'SLA_WARNING'
    TYPE_VERIFICATION = 'VERIFICATION'
    TYPE_SYSTEM = 'SYSTEM'

    TYPE_CHOICES = [
        (TYPE_STATUS_UPDATE, 'Issue Status Update'),
        (TYPE_ASSIGNMENT, 'Work Order Assignment'),
        (TYPE_SLA_WARNING, 'SLA Expiration Warning'),
        (TYPE_VERIFICATION, 'Resolution Verification Request'),
        (TYPE_SYSTEM, 'System Announcement'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    ticket = models.ForeignKey(
        IssueTicket,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=25, choices=TYPE_CHOICES, default=TYPE_STATUS_UPDATE)
    action_url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.title}"
