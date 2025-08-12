"""
Custom User model for Hospital Revenue Recovery System
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords


class User(AbstractUser):
    """
    Custom User model with role-based access control
    """
    class UserRole(models.TextChoices):
        SUPER_ADMIN = 'SUPER_ADMIN', _('Super Admin')
        ADMIN = 'ADMIN', _('Admin')
        USER = 'USER', _('User')

    # Basic fields
    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(_('phone number'), max_length=20, blank=True)
    role = models.CharField(
        _('role'),
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.USER
    )
    
    # Profile fields
    avatar = models.ImageField(_('avatar'), upload_to='avatars/', blank=True, null=True)
    department = models.CharField(_('department'), max_length=100, blank=True)
    employee_id = models.CharField(_('employee ID'), max_length=50, unique=True, blank=True)
    
    # Status fields
    is_active = models.BooleanField(_('active'), default=True)
    is_verified = models.BooleanField(_('verified'), default=False)
    last_login_ip = models.GenericIPAddressField(_('last login IP'), blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    REQUIRED_FIELDS = ['employee_id', 'email']

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    @property
    def full_name(self):
        return self.get_full_name()

    @property
    def is_super_admin(self):
        return self.role == self.UserRole.SUPER_ADMIN

    @property
    def is_admin(self):
        return self.role in [self.UserRole.SUPER_ADMIN, self.UserRole.ADMIN]

    def can_manage_users(self):
        return self.is_super_admin

    def can_manage_department(self):
        return self.is_admin

    def can_access_reports(self):
        return self.is_admin

    def can_manage_debts(self):
        return self.is_admin or self.role == self.UserRole.USER

    def can_manage_patients(self):
        return self.is_admin or self.role == self.UserRole.USER

    def can_manage_coverage(self):
        return self.is_admin or self.role == self.UserRole.USER

    def can_manage_followups(self):
        return self.is_admin or self.role == self.UserRole.USER

    def can_manage_recovery(self):
        return self.is_admin or self.role == self.UserRole.USER


class UserProfile(models.Model):
    """
    Extended user profile information
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Personal information
    date_of_birth = models.DateField(_('date of birth'), blank=True, null=True)
    gender = models.CharField(
        _('gender'),
        max_length=10,
        choices=[
            ('M', _('Male')),
            ('F', _('Female')),
            ('O', _('Other')),
        ],
        blank=True
    )
    
    # Address information
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    state = models.CharField(_('state'), max_length=100, blank=True)
    country = models.CharField(_('country'), max_length=100, default='Cameroon')
    postal_code = models.CharField(_('postal code'), max_length=20, blank=True)
    
    # Work information
    position = models.CharField(_('position'), max_length=100, blank=True)
    hire_date = models.DateField(_('hire date'), blank=True, null=True)
    supervisor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='subordinates'
    )
    
    # Preferences
    language = models.CharField(
        _('language'),
        max_length=10,
        choices=[
            ('en', _('English')),
            ('fr', _('French')),
        ],
        default='en'
    )
    timezone = models.CharField(_('timezone'), max_length=50, default='Africa/Douala')
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('user profile')
        verbose_name_plural = _('user profiles')

    def __str__(self):
        return f"Profile for {self.user.full_name}"

    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None


class UserSession(models.Model):
    """
    Track user sessions for security and analytics
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(_('session key'), max_length=40, unique=True)
    ip_address = models.GenericIPAddressField(_('IP address'))
    user_agent = models.TextField(_('user agent'), blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    last_activity = models.DateTimeField(_('last activity'), auto_now=True)
    is_active = models.BooleanField(_('active'), default=True)

    class Meta:
        verbose_name = _('user session')
        verbose_name_plural = _('user sessions')
        ordering = ['-created_at']

    def __str__(self):
        return f"Session for {self.user.full_name} - {self.created_at}"


class UserActivity(models.Model):
    """
    Track user activities for audit and analytics
    """
    class ActivityType(models.TextChoices):
        LOGIN = 'LOGIN', _('Login')
        LOGOUT = 'LOGOUT', _('Logout')
        CREATE = 'CREATE', _('Create')
        UPDATE = 'UPDATE', _('Update')
        DELETE = 'DELETE', _('Delete')
        VIEW = 'VIEW', _('View')
        EXPORT = 'EXPORT', _('Export')
        IMPORT = 'IMPORT', _('Import')

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(_('activity type'), max_length=20, choices=ActivityType.choices)
    model_name = models.CharField(_('model name'), max_length=100, blank=True)
    object_id = models.CharField(_('object ID'), max_length=100, blank=True)
    description = models.TextField(_('description'), blank=True)
    ip_address = models.GenericIPAddressField(_('IP address'), blank=True, null=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('user activity')
        verbose_name_plural = _('user activities')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.full_name} - {self.activity_type} - {self.created_at}" 