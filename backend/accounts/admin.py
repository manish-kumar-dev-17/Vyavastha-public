from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserProfile, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'contact_email', 'phone', 'is_maintenance_dept', 'created_at')
    list_filter = ('is_maintenance_dept',)
    search_fields = ('name', 'code')


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'role', 'department', 'roll_or_staff_id', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active', 'department')
    fieldsets = UserAdmin.fieldsets + (
        ('CampusFix Role & Identification', {
            'fields': ('role', 'department', 'roll_or_staff_id', 'phone_number', 'is_verified'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('CampusFix Role & Identification', {
            'fields': ('role', 'department', 'roll_or_staff_id', 'phone_number', 'is_verified'),
        }),
    )
