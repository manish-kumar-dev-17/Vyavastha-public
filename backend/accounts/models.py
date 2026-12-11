from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver


class Department(models.Model):
    """
    Campus academic and operational departments.
    E.g., Plumbing & Water Systems, Electrical & Power, Civil Works, Computer Science.
    """
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_maintenance_dept = models.BooleanField(
        default=False,
        help_text="Designates whether this department handles facility maintenance tickets."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class User(AbstractUser):
    """
    Custom user model with explicit campus role-based access control.
    """
    ROLE_STUDENT = 'STUDENT'
    ROLE_FACULTY = 'FACULTY'
    ROLE_MAINTENANCE = 'MAINTENANCE'
    ROLE_ADMIN = 'ADMIN'

    ROLE_CHOICES = [
        (ROLE_STUDENT, 'Student'),
        (ROLE_FACULTY, 'Faculty'),
        (ROLE_MAINTENANCE, 'Maintenance Staff'),
        (ROLE_ADMIN, 'Administrator'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_STUDENT,
        db_index=True
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )
    roll_or_staff_id = models.CharField(
        max_length=50,
        blank=True,
        help_text="Student USN/Roll Number or Faculty/Staff Employee ID."
    )
    phone_number = models.CharField(max_length=20, blank=True)
    is_verified = models.BooleanField(default=True)

    class Meta:
        ordering = ['username']

    def __str__(self):
        return f"{self.username} [{self.get_role_display()}]"

    @property
    def is_student(self):
        return self.role == self.ROLE_STUDENT

    @property
    def is_faculty(self):
        return self.role == self.ROLE_FACULTY

    @property
    def is_maintenance_staff(self):
        return self.role == self.ROLE_MAINTENANCE

    @property
    def is_admin_user(self):
        return self.role == self.ROLE_ADMIN or self.is_superuser


class UserProfile(models.Model):
    """
    Extended user profile for additional biographical and preferences metadata.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    designation = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.username}"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()
