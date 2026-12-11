import re
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import User, UserProfile, Department


def _validate_strong_password(password, user=None):
    """Enforces Django validators plus complexity (upper, lower, digit, special)."""
    validate_password(password, user=user)
    if not re.search(r'[A-Z]', password):
        raise forms.ValidationError("Password must include at least one uppercase letter (A-Z).")
    if not re.search(r'[a-z]', password):
        raise forms.ValidationError("Password must include at least one lowercase letter (a-z).")
    if not re.search(r'\d', password):
        raise forms.ValidationError("Password must include at least one digit (0-9).")
    if not re.search(r'[^A-Za-z0-9]', password):
        raise forms.ValidationError("Password must include at least one special character (e.g., @, #, $, !).")


class StudentRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Min 8 chars, A-Z, 0-9, @#$'}),
        min_length=8
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm your password'}),
        min_length=8
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.filter(is_maintenance_dept=False)
        self.fields['department'].empty_label = "-- Select Academic Department --"

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'roll_or_staff_id', 'department', 'phone_number']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., aarav_sharma'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@campus.edu'}),
            'roll_or_staff_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'USN / Student ID (e.g. 1RV21AI045)'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
        }

    def clean_roll_or_staff_id(self):
        roll_id = self.cleaned_data.get('roll_or_staff_id')
        if not roll_id:
            raise forms.ValidationError("Student USN / Roll Number is required.")
        return roll_id

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this campus email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password:
            try:
                _validate_strong_password(password)
            except DjangoValidationError as e:
                self.add_error('password', e.messages[0])

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_STUDENT
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class FacultyRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Min 8 chars, A-Z, 0-9, @#$'}),
        min_length=8
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm your password'}),
        min_length=8
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.filter(is_maintenance_dept=False)
        self.fields['department'].empty_label = "-- Select Academic Department --"

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'roll_or_staff_id', 'department', 'phone_number']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., prof_ramesh'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'faculty@campus.edu'}),
            'roll_or_staff_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Faculty Employee ID (e.g. EMP-FAC-889)'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543222'}),
        }

    def clean_roll_or_staff_id(self):
        roll_id = self.cleaned_data.get('roll_or_staff_id')
        if not roll_id:
            raise forms.ValidationError("Faculty Employee ID is required.")
        return roll_id

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this campus email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password:
            try:
                _validate_strong_password(password)
            except DjangoValidationError as e:
                self.add_error('password', e.messages[0])

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_FACULTY
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username or Email', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter your password'})
    )

    def clean(self):
        cleaned_data = super().clean()
        username_or_email = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username_or_email and password:
            user = authenticate(username=username_or_email, password=password)
            # Safe case-insensitive email lookup if username auth fails
            if user is None:
                user_obj = User.objects.filter(email__iexact=username_or_email).first()
                if user_obj:
                    user = authenticate(username=user_obj.username, password=password)

            if user is None:
                raise forms.ValidationError("Invalid username/email or password.")
            elif not user.is_active:
                raise forms.ValidationError("This account has been deactivated. Please contact campus admin.")
            cleaned_data['user'] = user

        return cleaned_data


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    phone_number = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))

    # UserProfile fields
    avatar = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class': 'form-control'}))
    bio = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))
    email_notifications = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if hasattr(self.instance, 'profile'):
            self.fields['bio'].initial = self.instance.profile.bio
            self.fields['email_notifications'].initial = self.instance.profile.email_notifications

    def save(self, commit=True):
        user = super().save(commit=commit)
        profile = user.profile
        profile.bio = self.cleaned_data.get('bio', '')
        profile.email_notifications = self.cleaned_data.get('email_notifications', True)
        if self.cleaned_data.get('avatar'):
            profile.avatar = self.cleaned_data['avatar']
        if commit:
            profile.save()
        return user
