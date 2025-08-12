"""
Recovery Management Models for Hospital Revenue Recovery System
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords
from apps.users.models import User
from apps.patients.models import InsuredPatient, SelfPayingPatient
from apps.debts.models import ThirdPatientDebt, SelfPayingPatientDebt


class RecoveryCase(models.Model):
    """
    Recovery case management for outstanding debts
    """
    class CaseStatus(models.TextChoices):
        OPEN = 'OPEN', _('Open')
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')
        PENDING_PAYMENT = 'PENDING_PAYMENT', _('Pending Payment')
        PARTIALLY_PAID = 'PARTIALLY_PAID', _('Partially Paid')
        PAID = 'PAID', _('Paid')
        CLOSED = 'CLOSED', _('Closed')
        ESCALATED = 'ESCALATED', _('Escalated')
        LEGAL = 'LEGAL', _('Legal Action')

    class Priority(models.TextChoices):
        LOW = 'LOW', _('Low')
        MEDIUM = 'MEDIUM', _('Medium')
        HIGH = 'HIGH', _('High')
        URGENT = 'URGENT', _('Urgent')

    # Case identification
    case_number = models.CharField(_('case number'), max_length=100, unique=True)
    case_status = models.CharField(
        _('case status'),
        max_length=20,
        choices=CaseStatus.choices,
        default=CaseStatus.OPEN
    )
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    
    # Patient references (can be either insured or self-paying)
    insured_patient = models.ForeignKey(
        InsuredPatient,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='recovery_cases'
    )
    self_paying_patient = models.ForeignKey(
        SelfPayingPatient,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='recovery_cases'
    )
    
    # Debt references (can be either third-party or self-paying)
    third_patient_debt = models.ForeignKey(
        ThirdPatientDebt,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='recovery_cases'
    )
    self_paying_patient_debt = models.ForeignKey(
        SelfPayingPatientDebt,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='recovery_cases'
    )
    
    # Case details
    total_amount = models.DecimalField(_('total amount'), max_digits=12, decimal_places=2)
    outstanding_amount = models.DecimalField(_('outstanding amount'), max_digits=12, decimal_places=2)
    recovery_target = models.DecimalField(_('recovery target'), max_digits=12, decimal_places=2)
    case_description = models.TextField(_('case description'), blank=True)
    
    # Assignment and tracking
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='assigned_recovery_cases'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_recovery_cases'
    )
    
    # Dates
    opened_date = models.DateTimeField(_('opened date'), auto_now_add=True)
    target_date = models.DateField(_('target date'), blank=True, null=True)
    closed_date = models.DateTimeField(_('closed date'), blank=True, null=True)
    
    # Notes and tracking
    notes = models.TextField(_('notes'), blank=True)
    internal_notes = models.TextField(_('internal notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('recovery case')
        verbose_name_plural = _('recovery cases')
        ordering = ['-opened_date']

    def __str__(self):
        patient_name = self.insured_patient.name if self.insured_patient else self.self_paying_patient.name
        return f"{self.case_number} - {patient_name} - {self.outstanding_amount}"

    @property
    def patient(self):
        return self.insured_patient or self.self_paying_patient

    @property
    def debt(self):
        return self.third_patient_debt or self.self_paying_patient_debt

    @property
    def recovery_percentage(self):
        if self.total_amount > 0:
            recovered = self.total_amount - self.outstanding_amount
            return (recovered / self.total_amount) * 100
        return 0

    @property
    def is_overdue(self):
        from datetime import date
        return self.target_date and self.target_date < date.today() and self.case_status != self.CaseStatus.CLOSED

    @property
    def is_high_priority(self):
        return self.priority in [self.Priority.HIGH, self.Priority.URGENT]


class RecoveryAction(models.Model):
    """
    Individual recovery actions taken on cases
    """
    class ActionType(models.TextChoices):
        PHONE_CALL = 'PHONE_CALL', _('Phone Call')
        EMAIL = 'EMAIL', _('Email')
        SMS = 'SMS', _('SMS')
        LETTER = 'LETTER', _('Letter')
        VISIT = 'VISIT', _('Visit')
        PAYMENT_ARRANGEMENT = 'PAYMENT_ARRANGEMENT', _('Payment Arrangement')
        LEGAL_NOTICE = 'LEGAL_NOTICE', _('Legal Notice')
        COLLECTION_AGENCY = 'COLLECTION_AGENCY', _('Collection Agency')
        OTHER = 'OTHER', _('Other')

    class ActionStatus(models.TextChoices):
        PLANNED = 'PLANNED', _('Planned')
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')
        CANCELLED = 'CANCELLED', _('Cancelled')

    recovery_case = models.ForeignKey(
        RecoveryCase,
        on_delete=models.CASCADE,
        related_name='actions'
    )
    action_type = models.CharField(_('action type'), max_length=30, choices=ActionType.choices)
    action_status = models.CharField(
        _('action status'),
        max_length=20,
        choices=ActionStatus.choices,
        default=ActionStatus.PLANNED
    )
    
    # Action details
    description = models.TextField(_('description'))
    planned_date = models.DateTimeField(_('planned date'))
    completed_date = models.DateTimeField(_('completed date'), blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(_('duration minutes'), blank=True, null=True)
    
    # Results
    result = models.TextField(_('result'), blank=True)
    amount_recovered = models.DecimalField(
        _('amount recovered'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    next_action_required = models.BooleanField(_('next action required'), default=False)
    next_action_date = models.DateTimeField(_('next action date'), blank=True, null=True)
    
    # Assignment
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='assigned_recovery_actions'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_recovery_actions'
    )
    
    # Notes
    notes = models.TextField(_('notes'), blank=True)
    failure_reason = models.TextField(_('failure reason'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('recovery action')
        verbose_name_plural = _('recovery actions')
        ordering = ['-planned_date']

    def __str__(self):
        return f"{self.recovery_case.case_number} - {self.action_type} - {self.planned_date}"

    @property
    def is_completed(self):
        return self.action_status == self.ActionStatus.COMPLETED

    @property
    def is_overdue(self):
        from datetime import datetime
        return self.planned_date < datetime.now() and self.action_status == self.ActionStatus.PLANNED


class CollectionAgency(models.Model):
    """
    External collection agencies for debt recovery
    """
    name = models.CharField(_('agency name'), max_length=200, unique=True)
    contact_person = models.CharField(_('contact person'), max_length=100, blank=True)
    phone = models.CharField(_('phone'), max_length=20, blank=True)
    email = models.EmailField(_('email'), blank=True)
    address = models.TextField(_('address'), blank=True)
    website = models.URLField(_('website'), blank=True)
    commission_rate = models.DecimalField(
        _('commission rate'),
        max_digits=5,
        decimal_places=2,
        default=0.00
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('collection agency')
        verbose_name_plural = _('collection agencies')
        ordering = ['name']

    def __str__(self):
        return self.name


class LegalCase(models.Model):
    """
    Legal cases for debt recovery
    """
    class CaseType(models.TextChoices):
        CIVIL_SUIT = 'CIVIL_SUIT', _('Civil Suit')
        SMALL_CLAIMS = 'SMALL_CLAIMS', _('Small Claims')
        ARBITRATION = 'ARBITRATION', _('Arbitration')
        MEDIATION = 'MEDIATION', _('Mediation')
        OTHER = 'OTHER', _('Other')

    class CaseStatus(models.TextChoices):
        FILED = 'FILED', _('Filed')
        PENDING = 'PENDING', _('Pending')
        IN_PROGRESS = 'IN_PROGRESS', _('In Progress')
        SETTLED = 'SETTLED', _('Settled')
        WON = 'WON', _('Won')
        LOST = 'LOST', _('Lost')
        DISMISSED = 'DISMISSED', _('Dismissed')

    recovery_case = models.OneToOneField(
        RecoveryCase,
        on_delete=models.CASCADE,
        related_name='legal_case'
    )
    case_type = models.CharField(_('case type'), max_length=20, choices=CaseType.choices)
    case_status = models.CharField(
        _('case status'),
        max_length=20,
        choices=CaseStatus.choices,
        default=CaseStatus.FILED
    )
    case_number = models.CharField(_('legal case number'), max_length=100, unique=True)
    court_name = models.CharField(_('court name'), max_length=200, blank=True)
    lawyer_name = models.CharField(_('lawyer name'), max_length=200, blank=True)
    lawyer_contact = models.CharField(_('lawyer contact'), max_length=200, blank=True)
    
    # Case details
    filing_date = models.DateField(_('filing date'), blank=True, null=True)
    hearing_date = models.DateField(_('hearing date'), blank=True, null=True)
    judgment_date = models.DateField(_('judgment date'), blank=True, null=True)
    amount_claimed = models.DecimalField(_('amount claimed'), max_digits=12, decimal_places=2)
    legal_fees = models.DecimalField(_('legal fees'), max_digits=12, decimal_places=2, default=0.00)
    
    # Notes
    case_notes = models.TextField(_('case notes'), blank=True)
    legal_notes = models.TextField(_('legal notes'), blank=True)
    
    # Assignment
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='assigned_legal_cases'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_legal_cases'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('legal case')
        verbose_name_plural = _('legal cases')
        ordering = ['-filing_date']

    def __str__(self):
        return f"{self.case_number} - {self.recovery_case.case_number}"

    @property
    def is_active(self):
        return self.case_status in [
            self.CaseStatus.FILED,
            self.CaseStatus.PENDING,
            self.CaseStatus.IN_PROGRESS
        ]

    @property
    def is_resolved(self):
        return self.case_status in [
            self.CaseStatus.SETTLED,
            self.CaseStatus.WON,
            self.CaseStatus.LOST,
            self.CaseStatus.DISMISSED
        ]


class RecoveryPerformance(models.Model):
    """
    Performance tracking for recovery agents and cases
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recovery_performance'
    )
    period_start = models.DateField(_('period start'))
    period_end = models.DateField(_('period end'))
    
    # Performance metrics
    total_cases_assigned = models.PositiveIntegerField(_('total cases assigned'), default=0)
    cases_completed = models.PositiveIntegerField(_('cases completed'), default=0)
    cases_in_progress = models.PositiveIntegerField(_('cases in progress'), default=0)
    total_amount_recovered = models.DecimalField(
        _('total amount recovered'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    target_amount = models.DecimalField(
        _('target amount'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    
    # Action metrics
    total_actions = models.PositiveIntegerField(_('total actions'), default=0)
    successful_actions = models.PositiveIntegerField(_('successful actions'), default=0)
    failed_actions = models.PositiveIntegerField(_('failed actions'), default=0)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('recovery performance')
        verbose_name_plural = _('recovery performance')
        ordering = ['-period_start']
        unique_together = ['user', 'period_start', 'period_end']

    def __str__(self):
        return f"{self.user.full_name} - {self.period_start} to {self.period_end}"

    @property
    def completion_rate(self):
        if self.total_cases_assigned > 0:
            return (self.cases_completed / self.total_cases_assigned) * 100
        return 0

    @property
    def success_rate(self):
        if self.total_actions > 0:
            return (self.successful_actions / self.total_actions) * 100
        return 0

    @property
    def target_achievement(self):
        if self.target_amount > 0:
            return (self.total_amount_recovered / self.target_amount) * 100
        return 0 