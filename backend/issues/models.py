import uuid
from django.db import models
from django.conf import settings
from accounts.models import Department


class Building(models.Model):
    """
    Campus buildings and blocks.
    """
    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=30, unique=True)
    total_floors = models.PositiveIntegerField(default=1)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class CampusLocation(models.Model):
    """
    Specific physical location inside a campus building (floor, room, area).
    """
    TYPE_CLASSROOM = 'CLASSROOM'
    TYPE_LAB = 'LAB'
    TYPE_RESTROOM = 'RESTROOM'
    TYPE_CORRIDOR = 'CORRIDOR'
    TYPE_CANTEEN = 'CANTEEN'
    TYPE_AUDITORIUM = 'AUDITORIUM'
    TYPE_LIBRARY = 'LIBRARY'
    TYPE_OFFICE = 'OFFICE'
    TYPE_OUTDOOR = 'OUTDOOR'
    TYPE_OTHER = 'OTHER'

    LOCATION_TYPE_CHOICES = [
        (TYPE_CLASSROOM, 'Classroom'),
        (TYPE_LAB, 'Laboratory'),
        (TYPE_RESTROOM, 'Restroom'),
        (TYPE_CORRIDOR, 'Corridor / Stairs'),
        (TYPE_CANTEEN, 'Canteen / Dining'),
        (TYPE_AUDITORIUM, 'Auditorium / Seminar Hall'),
        (TYPE_LIBRARY, 'Library'),
        (TYPE_OFFICE, 'Faculty / Admin Office'),
        (TYPE_OUTDOOR, 'Campus Grounds / Outdoor'),
        (TYPE_OTHER, 'Other'),
    ]

    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='locations')
    floor = models.IntegerField(default=0, help_text="0 for Ground floor, 1 for 1st floor, -1 for Basement.")
    room_or_area = models.CharField(max_length=100)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPE_CHOICES, default=TYPE_CLASSROOM)
    landmark = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['building', 'floor', 'room_or_area']
        unique_together = ('building', 'floor', 'room_or_area')

    def __str__(self):
        floor_label = "Ground Floor" if self.floor == 0 else f"Floor {self.floor}"
        return f"{self.building.name} - {floor_label} - {self.room_or_area}"


class InfrastructureAsset(models.Model):
    """
    Physical infrastructure assets tracked for maintenance and recurrent failure analysis.
    """
    STATUS_OPERATIONAL = 'OPERATIONAL'
    STATUS_NEEDS_REPAIR = 'NEEDS_REPAIR'
    STATUS_UNDER_MAINTENANCE = 'UNDER_MAINTENANCE'
    STATUS_DECOMMISSIONED = 'DECOMMISSIONED'

    STATUS_CHOICES = [
        (STATUS_OPERATIONAL, 'Operational'),
        (STATUS_NEEDS_REPAIR, 'Needs Repair'),
        (STATUS_UNDER_MAINTENANCE, 'Under Maintenance'),
        (STATUS_DECOMMISSIONED, 'Decommissioned'),
    ]

    asset_id = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=50, db_index=True)
    campus_location = models.ForeignKey(
        CampusLocation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assets'
    )
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default=STATUS_OPERATIONAL)
    installation_date = models.DateField(null=True, blank=True)
    last_inspected = models.DateField(null=True, blank=True)
    specifications = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['asset_id']

    def __str__(self):
        return f"{self.asset_id} - {self.name}"


class IssueTicket(models.Model):
    """
    Primary closed-loop maintenance issue ticket reported by campus stakeholders.
    """
    # Categories
    CAT_PLUMBING = 'Plumbing'
    CAT_ELECTRICAL = 'Electrical'
    CAT_FURNITURE = 'Furniture'
    CAT_CLEANLINESS = 'Cleanliness'
    CAT_INFRASTRUCTURE = 'Infrastructure Damage'
    CAT_WATER_LEAKAGE = 'Water Leakage'
    CAT_OTHER = 'Other/Unknown'

    CATEGORY_CHOICES = [
        (CAT_PLUMBING, 'Plumbing'),
        (CAT_ELECTRICAL, 'Electrical'),
        (CAT_FURNITURE, 'Furniture'),
        (CAT_CLEANLINESS, 'Cleanliness'),
        (CAT_INFRASTRUCTURE, 'Infrastructure Damage'),
        (CAT_WATER_LEAKAGE, 'Water Leakage'),
        (CAT_OTHER, 'Other/Unknown'),
    ]

    # Statuses
    STATUS_SUBMITTED = 'Submitted'
    STATUS_AI_ANALYZED = 'AI Analyzed'
    STATUS_ASSIGNED = 'Assigned'
    STATUS_ACCEPTED = 'Accepted'
    STATUS_IN_PROGRESS = 'In Progress'
    STATUS_AWAITING_VERIFICATION = 'Awaiting Verification'
    STATUS_RESOLVED = 'Resolved'
    STATUS_REOPENED = 'Reopened'
    STATUS_CLOSED = 'Closed'
    STATUS_REJECTED = 'Rejected'

    STATUS_CHOICES = [
        (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_AI_ANALYZED, 'AI Analyzed'),
        (STATUS_ASSIGNED, 'Assigned'),
        (STATUS_ACCEPTED, 'Accepted'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_AWAITING_VERIFICATION, 'Awaiting Verification'),
        (STATUS_RESOLVED, 'Resolved'),
        (STATUS_REOPENED, 'Reopened'),
        (STATUS_CLOSED, 'Closed'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    # Severities
    SEV_LOW = 'Low'
    SEV_MEDIUM = 'Medium'
    SEV_HIGH = 'High'
    SEV_CRITICAL = 'Critical'

    SEVERITY_CHOICES = [
        (SEV_LOW, 'Low'),
        (SEV_MEDIUM, 'Medium'),
        (SEV_HIGH, 'High'),
        (SEV_CRITICAL, 'Critical'),
    ]

    # Verification status
    VERIF_PENDING = 'PENDING'
    VERIF_SUCCESS = 'VERIFIED_SUCCESS'
    VERIF_REJECTED = 'VERIFIED_REJECTED'

    VERIFICATION_STATUS_CHOICES = [
        (VERIF_PENDING, 'Pending Verification'),
        (VERIF_SUCCESS, 'Verified Successful'),
        (VERIF_REJECTED, 'Verification Failed / Reopened'),
    ]

    ticket_id = models.CharField(max_length=32, unique=True, db_index=True)
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reported_issues'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()

    # Location references
    building = models.ForeignKey(Building, on_delete=models.SET_NULL, null=True, related_name='issues')
    location = models.ForeignKey(CampusLocation, on_delete=models.SET_NULL, null=True, related_name='issues')
    asset = models.ForeignKey(
        InfrastructureAsset,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='issues'
    )

    # Classifications
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default=CAT_OTHER, db_index=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=STATUS_SUBMITTED, db_index=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default=SEV_MEDIUM, db_index=True)
    priority_score = models.FloatField(default=1.0, help_text="Calculated priority rating from 1 (Low) to 10 (Critical)")

    # Assignment
    assigned_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='department_issues'
    )
    assigned_staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_issues'
    )
    deadline = models.DateTimeField(null=True, blank=True)

    # Verification and lifecycle flags
    verification_status = models.CharField(
        max_length=30,
        choices=VERIFICATION_STATUS_CHOICES,
        default=VERIF_PENDING
    )
    is_duplicate = models.BooleanField(default=False)
    parent_ticket = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='duplicate_reports'
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.ticket_id} - {self.title} [{self.status}]"

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            # Generate standardized ticket ID e.g., CF-2026-0001
            import datetime
            year = datetime.datetime.now().year
            count = IssueTicket.objects.filter(ticket_id__startswith=f"CF-{year}-").count() + 1
            self.ticket_id = f"CF-{year}-{count:04d}"
        super().save(*args, **kwargs)

    @property
    def primary_before_image(self):
        img = self.images.filter(image_type=IssueImage.TYPE_BEFORE).first()
        return img.image if img else None

    @property
    def primary_after_image(self):
        img = self.images.filter(image_type=IssueImage.TYPE_AFTER).first()
        return img.image if img else None


class IssueImage(models.Model):
    """
    Photographic evidence attached to issues (before repair, after repair, progress updates).
    """
    TYPE_BEFORE = 'BEFORE'
    TYPE_AFTER = 'AFTER'
    TYPE_PROGRESS = 'PROGRESS'

    IMAGE_TYPE_CHOICES = [
        (TYPE_BEFORE, 'Before Repair (Report Evidence)'),
        (TYPE_AFTER, 'After Repair (Resolution Evidence)'),
        (TYPE_PROGRESS, 'Maintenance Progress Evidence'),
    ]

    ticket = models.ForeignKey(IssueTicket, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='issues/%Y/%m/')
    image_type = models.CharField(max_length=20, choices=IMAGE_TYPE_CHOICES, default=TYPE_BEFORE)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['uploaded_at']

    def __str__(self):
        return f"Image for {self.ticket.ticket_id} ({self.get_image_type_display()})"


class AIPrediction(models.Model):
    """
    AI inferences generated by the Computer Vision and Severity Engine for an issue ticket.
    """
    ticket = models.OneToOneField(IssueTicket, on_delete=models.CASCADE, related_name='ai_prediction')
    predicted_category = models.CharField(max_length=50)
    confidence_score = models.FloatField(default=0.0)
    top_predictions = models.JSONField(default=dict, blank=True)
    estimated_severity = models.CharField(max_length=20, default='Medium')
    severity_score = models.FloatField(default=5.0)
    duplicate_risk_score = models.FloatField(default=0.0)
    possible_duplicate_of = models.ForeignKey(
        IssueTicket,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_flagged_duplicates'
    )
    feature_vector = models.JSONField(
        null=True,
        blank=True,
        help_text="Extracted deep feature embeddings for similarity search."
    )
    inference_time_ms = models.FloatField(default=0.0)
    model_version = models.CharField(max_length=60, default='MobileNetV2-Transfer-v1.0')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AI Prediction for {self.ticket.ticket_id} -> {self.predicted_category} ({self.confidence_score*100:.1f}%)"


class IssueStatusHistory(models.Model):
    """
    Immutable audit trail tracking state transitions, timestamps, and actors throughout ticket lifecycle.
    """
    ticket = models.ForeignKey(IssueTicket, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=30)
    new_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    remarks = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.ticket.ticket_id}: {self.old_status} -> {self.new_status}"
