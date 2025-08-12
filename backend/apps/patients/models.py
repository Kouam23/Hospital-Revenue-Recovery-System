"""
Patient Management Models for Hospital Revenue Recovery System
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords
from apps.users.models import User


class InsuranceCompany(models.Model):
    """
    Insurance companies that provide coverage
    """
    name = models.CharField(_('company name'), max_length=200, unique=True)
    code = models.CharField(_('company code'), max_length=50, unique=True)
    contact_person = models.CharField(_('contact person'), max_length=100, blank=True)
    phone = models.CharField(_('phone'), max_length=20, blank=True)
    email = models.EmailField(_('email'), blank=True)
    address = models.TextField(_('address'), blank=True)
    website = models.URLField(_('website'), blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('insurance company')
        verbose_name_plural = _('insurance companies')
        ordering = ['name']

    def __str__(self):
        return self.name


class InsuredPatient(models.Model):
    """
    Patients with insurance coverage
    """
    class InsuranceType(models.TextChoices):
        INSURANCE_COMPANY = 'INSURANCE_COMPANY', _('Insurance Company Coverage')
        WORKPLACE = 'WORKPLACE', _('Workplace Insurance Coverage')
        MINISTRY = 'MINISTRY', _('Ministry Coverage')
        SELF_PAYING = 'SELF_PAYING', _('Self-paying with Payment Plan')

    class MinistryType(models.TextChoices):
        HEALTH = 'HEALTH', _('Ministry of Health')
        FINANCE = 'FINANCE', _('Ministry of Finance')
        DEFENSE = 'DEFENSE', _('Ministry of Defense')

    # Basic patient information
    insurance_number = models.CharField(_('insurance number'), max_length=100, unique=True)
    card_id = models.CharField(_('card ID'), max_length=100, unique=True)
    name = models.CharField(_('full name'), max_length=200)
    phone = models.CharField(_('phone number'), max_length=20)
    email = models.EmailField(_('email'), blank=True)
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
    
    # Insurance information
    insurance_type = models.CharField(
        _('insurance type'),
        max_length=20,
        choices=InsuranceType.choices,
        default=InsuranceType.INSURANCE_COMPANY
    )
    insurance_company = models.ForeignKey(
        InsuranceCompany,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='insured_patients'
    )
    contract_number = models.CharField(_('contract number'), max_length=100, blank=True)
    coverage_percentage = models.DecimalField(
        _('coverage percentage'),
        max_digits=5,
        decimal_places=2,
        default=100.00
    )
    coverage_limits = models.DecimalField(
        _('coverage limits'),
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Ministry specific fields
    ministry_type = models.CharField(
        _('ministry type'),
        max_length=20,
        choices=MinistryType.choices,
        blank=True
    )
    
    # Workplace specific fields
    employer_name = models.CharField(_('employer name'), max_length=200, blank=True)
    employee_id = models.CharField(_('employee ID'), max_length=100, blank=True)
    
    # Address information
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    state = models.CharField(_('state'), max_length=100, blank=True)
    country = models.CharField(_('country'), max_length=100, default='Cameroon')
    
    # Status and tracking
    is_active = models.BooleanField(_('active'), default=True)
    registration_date = models.DateTimeField(_('registration date'), auto_now_add=True)
    last_visit = models.DateTimeField(_('last visit'), blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('insured patient')
        verbose_name_plural = _('insured patients')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.insurance_number})"

    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None

    @property
    def requires_consultation_payment(self):
        return self.insurance_type == self.InsuranceType.INSURANCE_COMPANY

    @property
    def has_direct_coverage(self):
        return self.insurance_type in [
            self.InsuranceType.WORKPLACE,
            self.InsuranceType.MINISTRY
        ]


class SelfPayingPatient(models.Model):
    """
    Self-paying patients with payment plans
    """
    card_id = models.CharField(_('card ID'), max_length=100, unique=True)
    name = models.CharField(_('full name'), max_length=200)
    phone = models.CharField(_('phone number'), max_length=20)
    email = models.EmailField(_('email'), blank=True)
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
    
    # Emergency contact
    emergency_contact_name = models.CharField(_('emergency contact name'), max_length=200, blank=True)
    emergency_contact_phone = models.CharField(_('emergency contact phone'), max_length=20, blank=True)
    emergency_contact_relationship = models.CharField(_('emergency contact relationship'), max_length=100, blank=True)
    
    # Status and tracking
    is_active = models.BooleanField(_('active'), default=True)
    registration_date = models.DateTimeField(_('registration date'), auto_now_add=True)
    last_visit = models.DateTimeField(_('last visit'), blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('self-paying patient')
        verbose_name_plural = _('self-paying patients')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.card_id})"

    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None


class ThirdParty(models.Model):
    """
    Third-party entities for patient debt management
    """
    third_parties_number = models.CharField(_('third parties number'), max_length=100, unique=True)
    name = models.CharField(_('name'), max_length=200)
    coverage_percentage = models.DecimalField(
        _('coverage percentage'),
        max_digits=5,
        decimal_places=2,
        default=100.00
    )
    limits = models.DecimalField(
        _('limits'),
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )
    contract_number = models.CharField(_('contract number'), max_length=100, blank=True)
    
    # Contact information
    contact_person = models.CharField(_('contact person'), max_length=100, blank=True)
    phone = models.CharField(_('phone'), max_length=20, blank=True)
    email = models.EmailField(_('email'), blank=True)
    address = models.TextField(_('address'), blank=True)
    
    # Status
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('third party')
        verbose_name_plural = _('third parties')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.third_parties_number})"


class PatientVisit(models.Model):
    """
    Track patient visits and consultations
    """
    class VisitType(models.TextChoices):
        CONSULTATION = 'CONSULTATION', _('Consultation')
        EMERGENCY = 'EMERGENCY', _('Emergency')
        FOLLOW_UP = 'FOLLOW_UP', _('Follow-up')
        SPECIALIST = 'SPECIALIST', _('Specialist Consultation')

    # Patient reference (can be either insured or self-paying)
    insured_patient = models.ForeignKey(
        InsuredPatient,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='visits'
    )
    self_paying_patient = models.ForeignKey(
        SelfPayingPatient,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='visits'
    )
    
    # Visit details
    visit_type = models.CharField(_('visit type'), max_length=20, choices=VisitType.choices)
    visit_date = models.DateTimeField(_('visit date'), auto_now_add=True)
    doctor_name = models.CharField(_('doctor name'), max_length=200, blank=True)
    department = models.CharField(_('department'), max_length=100, blank=True)
    diagnosis = models.TextField(_('diagnosis'), blank=True)
    treatment_plan = models.TextField(_('treatment plan'), blank=True)
    
    # Payment information
    consultation_fee = models.DecimalField(
        _('consultation fee'),
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    paid_amount = models.DecimalField(
        _('paid amount'),
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    payment_method = models.CharField(
        _('payment method'),
        max_length=20,
        choices=[
            ('CASH', _('Cash')),
            ('CARD', _('Card')),
            ('INSURANCE', _('Insurance')),
            ('THIRD_PARTY', _('Third Party')),
        ],
        blank=True
    )
    
    # Status
    is_paid = models.BooleanField(_('is paid'), default=False)
    notes = models.TextField(_('notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('patient visit')
        verbose_name_plural = _('patient visits')
        ordering = ['-visit_date']

    def __str__(self):
        patient_name = self.insured_patient.name if self.insured_patient else self.self_paying_patient.name
        return f"{patient_name} - {self.visit_type} - {self.visit_date}"

    @property
    def patient(self):
        return self.insured_patient or self.self_paying_patient

    @property
    def outstanding_amount(self):
        return self.consultation_fee - self.paid_amount

    @property
    def is_fully_paid(self):
        return self.paid_amount >= self.consultation_fee 