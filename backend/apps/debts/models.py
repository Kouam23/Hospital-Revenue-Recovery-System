"""
Debt Management Models for Hospital Revenue Recovery System
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords
from apps.users.models import User
from apps.patients.models import InsuredPatient, SelfPayingPatient, ThirdParty


class ThirdPatientDebt(models.Model):
    """
    Third-party and subcontracted patient debt tracking
    """
    class DebtStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        APPROVED = 'APPROVED', _('Approved')
        IN_PAYMENT = 'IN_PAYMENT', _('In Payment')
        PAID = 'PAID', _('Paid')
        OVERDUE = 'OVERDUE', _('Overdue')
        CANCELLED = 'CANCELLED', _('Cancelled')

    class DebtType(models.TextChoices):
        CONSULTATION = 'CONSULTATION', _('Consultation')
        TREATMENT = 'TREATMENT', _('Treatment')
        MEDICATION = 'MEDICATION', _('Medication')
        LABORATORY = 'LABORATORY', _('Laboratory')
        RADIOLOGY = 'RADIOLOGY', _('Radiology')
        SURGERY = 'SURGERY', _('Surgery')
        OTHER = 'OTHER', _('Other')

    # Debt identification
    slip_number = models.CharField(_('slip number'), max_length=100, unique=True)
    recovery_number = models.CharField(_('recovery number'), max_length=100, unique=True)
    
    # Patient and third party references
    insured_patient = models.ForeignKey(
        InsuredPatient,
        on_delete=models.CASCADE,
        related_name='third_party_debts'
    )
    third_party = models.ForeignKey(
        ThirdParty,
        on_delete=models.CASCADE,
        related_name='patient_debts'
    )
    
    # Debt details
    debt_type = models.CharField(_('debt type'), max_length=20, choices=DebtType.choices)
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    period = models.CharField(_('period'), max_length=50)  # e.g., "January 2024"
    description = models.TextField(_('description'), blank=True)
    
    # Payment information
    payment_deadline = models.DateField(_('payment deadline'))
    paid_amount = models.DecimalField(
        _('paid amount'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    payment_date = models.DateField(_('payment date'), blank=True, null=True)
    
    # Status and tracking
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=DebtStatus.choices,
        default=DebtStatus.PENDING
    )
    is_approved = models.BooleanField(_('is approved'), default=False)
    approval_date = models.DateTimeField(_('approval date'), blank=True, null=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='approved_debts'
    )
    
    # Notes and tracking
    notes = models.TextField(_('notes'), blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_debts'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('third patient debt')
        verbose_name_plural = _('third patient debts')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.insured_patient.name} - {self.slip_number} - {self.amount}"

    @property
    def outstanding_amount(self):
        return self.amount - self.paid_amount

    @property
    def is_overdue(self):
        from datetime import date
        return self.payment_deadline < date.today() and self.status != self.DebtStatus.PAID

    @property
    def is_fully_paid(self):
        return self.paid_amount >= self.amount

    @property
    def payment_percentage(self):
        if self.amount > 0:
            return (self.paid_amount / self.amount) * 100
        return 0


class SelfPayingPatientDebt(models.Model):
    """
    Self-paying patient debt with payment plans
    """
    class DebtStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        APPROVED = 'APPROVED', _('Approved')
        IN_PAYMENT = 'IN_PAYMENT', _('In Payment')
        PAID = 'PAID', _('Paid')
        OVERDUE = 'OVERDUE', _('Overdue')
        CANCELLED = 'CANCELLED', _('Cancelled')

    class DebtType(models.TextChoices):
        CONSULTATION = 'CONSULTATION', _('Consultation')
        TREATMENT = 'TREATMENT', _('Treatment')
        MEDICATION = 'MEDICATION', _('Medication')
        LABORATORY = 'LABORATORY', _('Laboratory')
        RADIOLOGY = 'RADIOLOGY', _('Radiology')
        SURGERY = 'SURGERY', _('Surgery')
        OTHER = 'OTHER', _('Other')

    # Debt identification
    bill_number = models.CharField(_('bill number'), max_length=100, unique=True)
    recovery_number = models.CharField(_('recovery number'), max_length=100, unique=True)
    
    # Patient reference
    self_paying_patient = models.ForeignKey(
        SelfPayingPatient,
        on_delete=models.CASCADE,
        related_name='debts'
    )
    
    # Debt details
    debt_type = models.CharField(_('debt type'), max_length=20, choices=DebtType.choices)
    bill_amount = models.DecimalField(_('bill amount'), max_digits=12, decimal_places=2)
    description = models.TextField(_('description'), blank=True)
    
    # Payment information
    due_date = models.DateField(_('due date'))
    paid_amount = models.DecimalField(
        _('paid amount'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    payment_date = models.DateField(_('payment date'), blank=True, null=True)
    
    # Status and tracking
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=DebtStatus.choices,
        default=DebtStatus.PENDING
    )
    is_approved = models.BooleanField(_('is approved'), default=False)
    approval_date = models.DateTimeField(_('approval date'), blank=True, null=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='approved_self_paying_debts'
    )
    
    # Notes and tracking
    notes = models.TextField(_('notes'), blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_self_paying_debts'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('self-paying patient debt')
        verbose_name_plural = _('self-paying patient debts')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.self_paying_patient.name} - {self.bill_number} - {self.bill_amount}"

    @property
    def outstanding_amount(self):
        return self.bill_amount - self.paid_amount

    @property
    def is_overdue(self):
        from datetime import date
        return self.due_date < date.today() and self.status != self.DebtStatus.PAID

    @property
    def is_fully_paid(self):
        return self.paid_amount >= self.bill_amount

    @property
    def payment_percentage(self):
        if self.bill_amount > 0:
            return (self.paid_amount / self.bill_amount) * 100
        return 0


class PaymentPlan(models.Model):
    """
    Payment plans for self-paying patients
    """
    class PlanStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        APPROVED = 'APPROVED', _('Approved')
        ACTIVE = 'ACTIVE', _('Active')
        COMPLETED = 'COMPLETED', _('Completed')
        DEFAULTED = 'DEFAULTED', _('Defaulted')
        CANCELLED = 'CANCELLED', _('Cancelled')

    # Plan identification
    plan_number = models.CharField(_('plan number'), max_length=100, unique=True)
    
    # Patient and debt references
    self_paying_patient = models.ForeignKey(
        SelfPayingPatient,
        on_delete=models.CASCADE,
        related_name='payment_plans'
    )
    debt = models.ForeignKey(
        SelfPayingPatientDebt,
        on_delete=models.CASCADE,
        related_name='payment_plans'
    )
    
    # Plan details
    total_amount = models.DecimalField(_('total amount'), max_digits=12, decimal_places=2)
    number_of_installments = models.PositiveIntegerField(_('number of installments'))
    installment_amount = models.DecimalField(_('installment amount'), max_digits=12, decimal_places=2)
    start_date = models.DateField(_('start date'))
    end_date = models.DateField(_('end date'))
    
    # Status and tracking
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=PlanStatus.choices,
        default=PlanStatus.PENDING
    )
    is_approved = models.BooleanField(_('is approved'), default=False)
    approval_date = models.DateTimeField(_('approval date'), blank=True, null=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='approved_payment_plans'
    )
    
    # Notes
    notes = models.TextField(_('notes'), blank=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_payment_plans'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('payment plan')
        verbose_name_plural = _('payment plans')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.self_paying_patient.name} - {self.plan_number}"

    @property
    def total_paid_amount(self):
        return sum(installment.paid_amount for installment in self.installments.all())

    @property
    def outstanding_amount(self):
        return self.total_amount - self.total_paid_amount

    @property
    def completed_installments(self):
        return self.installments.filter(is_paid=True).count()

    @property
    def remaining_installments(self):
        return self.number_of_installments - self.completed_installments

    @property
    def is_completed(self):
        return self.total_paid_amount >= self.total_amount


class PaymentInstallment(models.Model):
    """
    Individual installments within a payment plan
    """
    class InstallmentStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        PAID = 'PAID', _('Paid')
        OVERDUE = 'OVERDUE', _('Overdue')
        PARTIAL = 'PARTIAL', _('Partial')

    # Installment details
    payment_plan = models.ForeignKey(
        PaymentPlan,
        on_delete=models.CASCADE,
        related_name='installments'
    )
    installment_number = models.PositiveIntegerField(_('installment number'))
    due_date = models.DateField(_('due date'))
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(
        _('paid amount'),
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    payment_date = models.DateField(_('payment date'), blank=True, null=True)
    
    # Status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=InstallmentStatus.choices,
        default=InstallmentStatus.PENDING
    )
    is_paid = models.BooleanField(_('is paid'), default=False)
    
    # Notes
    notes = models.TextField(_('notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('payment installment')
        verbose_name_plural = _('payment installments')
        ordering = ['installment_number']
        unique_together = ['payment_plan', 'installment_number']

    def __str__(self):
        return f"{self.payment_plan.plan_number} - Installment {self.installment_number}"

    @property
    def outstanding_amount(self):
        return self.amount - self.paid_amount

    @property
    def is_overdue(self):
        from datetime import date
        return self.due_date < date.today() and not self.is_paid

    @property
    def payment_percentage(self):
        if self.amount > 0:
            return (self.paid_amount / self.amount) * 100
        return 0

    def save(self, *args, **kwargs):
        # Update status based on payment
        if self.paid_amount >= self.amount:
            self.status = self.InstallmentStatus.PAID
            self.is_paid = True
        elif self.paid_amount > 0:
            self.status = self.InstallmentStatus.PARTIAL
        elif self.is_overdue:
            self.status = self.InstallmentStatus.OVERDUE
        else:
            self.status = self.InstallmentStatus.PENDING
        
        super().save(*args, **kwargs) 