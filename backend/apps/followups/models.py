"""
Follow-up Management Models for Hospital Revenue Recovery System
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords
from apps.users.models import User
from apps.patients.models import InsuredPatient, SelfPayingPatient
from apps.debts.models import ThirdPatientDebt, SelfPayingPatientDebt


class FollowUpTemplate(models.Model):
    """
    Communication templates for different follow-up scenarios
    """
    class TemplateType(models.TextChoices):
        PAYMENT_REMINDER = 'PAYMENT_REMINDER', _('Payment Reminder')
        OVERDUE_NOTICE = 'OVERDUE_NOTICE', _('Overdue Notice')
        PAYMENT_PLAN = 'PAYMENT_PLAN', _('Payment Plan')
        COVERAGE_VERIFICATION = 'COVERAGE_VERIFICATION', _('Coverage Verification')
        GENERAL = 'GENERAL', _('General Communication')

    class CommunicationChannel(models.TextChoices):
        EMAIL = 'EMAIL', _('Email')
        SMS = 'SMS', _('SMS')
        PHONE = 'PHONE', _('Phone Call')
        LETTER = 'LETTER', _('Letter')

    name = models.CharField(_('template name'), max_length=200)
    template_type = models.CharField(_('template type'), max_length=30, choices=TemplateType.choices)
    communication_channel = models.CharField(_('communication channel'), max_length=20, choices=CommunicationChannel.choices)
    subject = models.CharField(_('subject'), max_length=200, blank=True)
    content = models.TextField(_('content'))
    is_active = models.BooleanField(_('active'), default=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_followup_templates'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('follow-up template')
        verbose_name_plural = _('follow-up templates')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_template_type_display()})"


class FollowUp(models.Model):
    """
    Individual follow-up communication records
    """
    class FollowUpStatus(models.TextChoices):
        SCHEDULED = 'SCHEDULED', _('Scheduled')
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')
        CANCELLED = 'CANCELLED', _('Cancelled')

    class FollowUpType(models.TextChoices):
        PAYMENT_REMINDER = 'PAYMENT_REMINDER', _('Payment Reminder')
        OVERDUE_NOTICE = 'OVERDUE_NOTICE', _('Overdue Notice')
        PAYMENT_PLAN_FOLLOW_UP = 'PAYMENT_PLAN_FOLLOW_UP', _('Payment Plan Follow-up')
        COVERAGE_VERIFICATION = 'COVERAGE_VERIFICATION', _('Coverage Verification')
        GENERAL = 'GENERAL', _('General Communication')

    class CommunicationChannel(models.TextChoices):
        EMAIL = 'EMAIL', _('Email')
        SMS = 'SMS', _('SMS')
        PHONE = 'PHONE', _('Phone Call')
        LETTER = 'LETTER', _('Letter')

    # Follow-up identification
    follow_up_number = models.CharField(_('follow-up number'), max_length=100, unique=True)
    follow_up_type = models.CharField(_('follow-up type'), max_length=30, choices=FollowUpType.choices)
    communication_channel = models.CharField(_('communication channel'), max_length=20, choices=CommunicationChannel.choices)
    
    # Patient references (can be either insured or self-paying)
    insured_patient = models.ForeignKey(
        InsuredPatient,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='follow_ups'
    )
    self_paying_patient = models.ForeignKey(
        SelfPayingPatient,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='follow_ups'
    )
    
    # Debt references (can be either third-party or self-paying)
    third_patient_debt = models.ForeignKey(
        ThirdPatientDebt,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='follow_ups'
    )
    self_paying_patient_debt = models.ForeignKey(
        SelfPayingPatientDebt,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='follow_ups'
    )
    
    # Template reference
    template = models.ForeignKey(
        FollowUpTemplate,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='follow_ups'
    )
    
    # Scheduling and execution
    scheduled_date = models.DateTimeField(_('scheduled date'))
    executed_date = models.DateTimeField(_('executed date'), blank=True, null=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=FollowUpStatus.choices,
        default=FollowUpStatus.SCHEDULED
    )
    
    # Communication details
    subject = models.CharField(_('subject'), max_length=200, blank=True)
    message_content = models.TextField(_('message content'), blank=True)
    recipient_email = models.EmailField(_('recipient email'), blank=True)
    recipient_phone = models.CharField(_('recipient phone'), max_length=20, blank=True)
    
    # Response tracking
    response_received = models.BooleanField(_('response received'), default=False)
    response_date = models.DateTimeField(_('response date'), blank=True, null=True)
    response_content = models.TextField(_('response content'), blank=True)
    response_notes = models.TextField(_('response notes'), blank=True)
    
    # Assignment and tracking
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='assigned_follow_ups'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_follow_ups'
    )
    
    # Notes and tracking
    notes = models.TextField(_('notes'), blank=True)
    failure_reason = models.TextField(_('failure reason'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('follow-up')
        verbose_name_plural = _('follow-ups')
        ordering = ['-scheduled_date']

    def __str__(self):
        patient_name = self.insured_patient.name if self.insured_patient else self.self_paying_patient.name
        return f"{patient_name} - {self.follow_up_type} - {self.scheduled_date}"

    @property
    def patient(self):
        return self.insured_patient or self.self_paying_patient

    @property
    def debt(self):
        return self.third_patient_debt or self.self_paying_patient_debt

    @property
    def is_overdue(self):
        from datetime import datetime
        return self.scheduled_date < datetime.now() and self.status == self.FollowUpStatus.SCHEDULED

    @property
    def is_completed(self):
        return self.status == self.FollowUpStatus.COMPLETED

    @property
    def is_failed(self):
        return self.status == self.FollowUpStatus.FAILED


class FollowUpSchedule(models.Model):
    """
    Automated follow-up scheduling rules
    """
    class ScheduleType(models.TextChoices):
        PAYMENT_REMINDER = 'PAYMENT_REMINDER', _('Payment Reminder')
        OVERDUE_NOTICE = 'OVERDUE_NOTICE', _('Overdue Notice')
        PAYMENT_PLAN = 'PAYMENT_PLAN', _('Payment Plan')
        COVERAGE_VERIFICATION = 'COVERAGE_VERIFICATION', _('Coverage Verification')

    class Frequency(models.TextChoices):
        DAILY = 'DAILY', _('Daily')
        WEEKLY = 'WEEKLY', _('Weekly')
        MONTHLY = 'MONTHLY', _('Monthly')
        CUSTOM = 'CUSTOM', _('Custom')

    name = models.CharField(_('schedule name'), max_length=200)
    schedule_type = models.CharField(_('schedule type'), max_length=30, choices=ScheduleType.choices)
    frequency = models.CharField(_('frequency'), max_length=20, choices=Frequency.choices)
    days_before_deadline = models.PositiveIntegerField(_('days before deadline'), default=7)
    is_active = models.BooleanField(_('active'), default=True)
    template = models.ForeignKey(
        FollowUpTemplate,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_followup_schedules'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('follow-up schedule')
        verbose_name_plural = _('follow-up schedules')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_schedule_type_display()})"


class CommunicationLog(models.Model):
    """
    Detailed communication history and logs
    """
    class CommunicationType(models.TextChoices):
        OUTBOUND = 'OUTBOUND', _('Outbound')
        INBOUND = 'INBOUND', _('Inbound')

    class CommunicationStatus(models.TextChoices):
        SENT = 'SENT', _('Sent')
        DELIVERED = 'DELIVERED', _('Delivered')
        READ = 'READ', _('Read')
        FAILED = 'FAILED', _('Failed')
        PENDING = 'PENDING', _('Pending')

    follow_up = models.ForeignKey(
        FollowUp,
        on_delete=models.CASCADE,
        related_name='communication_logs'
    )
    communication_type = models.CharField(_('communication type'), max_length=20, choices=CommunicationType.choices)
    communication_status = models.CharField(
        _('communication status'),
        max_length=20,
        choices=CommunicationStatus.choices,
        default=CommunicationStatus.PENDING
    )
    timestamp = models.DateTimeField(_('timestamp'), auto_now_add=True)
    message_id = models.CharField(_('message ID'), max_length=100, blank=True)
    delivery_receipt = models.TextField(_('delivery receipt'), blank=True)
    error_message = models.TextField(_('error message'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('communication log')
        verbose_name_plural = _('communication logs')
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.follow_up.follow_up_number} - {self.communication_type} - {self.timestamp}"


class EscalationRule(models.Model):
    """
    Escalation rules for overdue payments
    """
    class EscalationLevel(models.TextChoices):
        LEVEL_1 = 'LEVEL_1', _('Level 1 - Initial Reminder')
        LEVEL_2 = 'LEVEL_2', _('Level 2 - Follow-up Call')
        LEVEL_3 = 'LEVEL_3', _('Level 3 - Manager Intervention')
        LEVEL_4 = 'LEVEL_4', _('Level 4 - Legal Notice')
        LEVEL_5 = 'LEVEL_5', _('Level 5 - Collection Agency')

    name = models.CharField(_('rule name'), max_length=200)
    escalation_level = models.CharField(_('escalation level'), max_length=20, choices=EscalationLevel.choices)
    days_overdue = models.PositiveIntegerField(_('days overdue'))
    template = models.ForeignKey(
        FollowUpTemplate,
        on_delete=models.CASCADE,
        related_name='escalation_rules'
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='escalation_rules'
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_escalation_rules'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('escalation rule')
        verbose_name_plural = _('escalation rules')
        ordering = ['escalation_level', 'days_overdue']

    def __str__(self):
        return f"{self.name} - Level {self.escalation_level} ({self.days_overdue} days)" 