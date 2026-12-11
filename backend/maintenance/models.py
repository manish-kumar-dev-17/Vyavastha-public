from django.db import models
from django.conf import settings
from issues.models import IssueTicket, IssueImage


class TicketAssignment(models.Model):
    """
    Formal delegation of maintenance tickets to specific staff members with SLAs.
    """
    ticket = models.ForeignKey(IssueTicket, on_delete=models.CASCADE, related_name='assignments')
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_assignments'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='maintenance_assignments'
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    sla_deadline = models.DateTimeField(null=True, blank=True)
    instructions = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-assigned_at']

    def __str__(self):
        return f"{self.ticket.ticket_id} assigned to {self.assigned_to.username}"


class MaintenanceRecord(models.Model):
    """
    Detailed log of technical work performed by maintenance personnel to fix an issue.
    """
    ticket = models.ForeignKey(IssueTicket, on_delete=models.CASCADE, related_name='maintenance_records')
    staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='logged_maintenance_works'
    )
    action_taken = models.TextField(help_text="Detailed description of corrective repairs executed.")
    materials_used = models.TextField(blank=True, help_text="Replacement parts, consumables, or equipment deployed.")
    cost_incurred = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    time_spent_hours = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']

    def __str__(self):
        return f"Work log for {self.ticket.ticket_id} by {self.staff.username}"


class ResolutionVerification(models.Model):
    """
    Closed-loop repair validation comparing original issue evidence against resolution photos.
    Can be confirmed by the reporting student or the campus administrator.
    """
    METHOD_STUDENT = 'STUDENT'
    METHOD_ADMIN = 'ADMIN'
    METHOD_HYBRID = 'HYBRID'

    METHOD_CHOICES = [
        (METHOD_STUDENT, 'Reporting Student Verification'),
        (METHOD_ADMIN, 'Facility Administrator Verification'),
        (METHOD_HYBRID, 'AI-Assisted Hybrid Verification'),
    ]

    ticket = models.OneToOneField(IssueTicket, on_delete=models.CASCADE, related_name='resolution_verification')
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conducted_verifications'
    )
    before_image = models.ForeignKey(
        IssueImage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_before_records'
    )
    after_image = models.ForeignKey(
        IssueImage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_after_records'
    )
    ai_similarity_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Structural / feature similarity between before and after images."
    )
    ai_verification_notes = models.TextField(blank=True)
    verification_method = models.CharField(max_length=20, choices=METHOD_CHOICES, default=METHOD_STUDENT)
    is_approved = models.BooleanField(
        default=False,
        help_text="True if repair is verified satisfactory; False if insufficient or rejected."
    )
    feedback_rating = models.PositiveSmallIntegerField(default=5, help_text="User rating from 1 (Poor) to 5 (Excellent)")
    feedback_comments = models.TextField(blank=True)
    verified_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status_text = "Approved" if self.is_approved else "Rejected"
        return f"Verification for {self.ticket.ticket_id}: {status_text}"
