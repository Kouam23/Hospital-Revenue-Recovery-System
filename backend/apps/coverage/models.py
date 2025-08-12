"""
Coverage Guarantee Management Models for Hospital Revenue Recovery System
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords
from apps.patients.models import InsuredPatient, ThirdParty
from apps.users.models import User


def coverage_document_upload_path(instance, filename):
    return f"coverage_documents/{instance.coverage_guarantee.id}/{filename}"


class ProformaInvoice(models.Model):
    """
    Proforma invoice for prescribed medical tests
    """
    invoice_number = models.CharField(_('invoice number'), max_length=100, unique=True)
    insured_patient = models.ForeignKey(
        InsuredPatient,
        on_delete=models.CASCADE,
        related_name='proforma_invoices'
    )
    third_party = models.ForeignKey(
        ThirdParty,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='proforma_invoices'
    )
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    description = models.TextField(_('description'), blank=True)
    issued_date = models.DateTimeField(_('issued date'), auto_now_add=True)
    submitted_to_insurance = models.BooleanField(_('submitted to insurance'), default=False)
    submitted_date = models.DateTimeField(_('submitted date'), blank=True, null=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_proforma_invoices'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('proforma invoice')
        verbose_name_plural = _('proforma invoices')
        ordering = ['-issued_date']

    def __str__(self):
        return f"{self.invoice_number} - {self.insured_patient.name}"


class CoverageGuarantee(models.Model):
    """
    Coverage guarantee document and workflow
    """
    class GuaranteeStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        RECEIVED = 'RECEIVED', _('Received')
        VERIFIED = 'VERIFIED', _('Verified')
        APPROVED = 'APPROVED', _('Approved')
        REJECTED = 'REJECTED', _('Rejected')
        INVALID = 'INVALID', _('Invalid')

    guarantee_number = models.CharField(_('guarantee number'), max_length=100, unique=True)
    insured_patient = models.ForeignKey(
        InsuredPatient,
        on_delete=models.CASCADE,
        related_name='coverage_guarantees'
    )
    proforma_invoice = models.ForeignKey(
        ProformaInvoice,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='coverage_guarantees'
    )
    document = models.FileField(_('guarantee document'), upload_to=coverage_document_upload_path)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=GuaranteeStatus.choices,
        default=GuaranteeStatus.PENDING
    )
    received_date = models.DateTimeField(_('received date'), blank=True, null=True)
    verified_date = models.DateTimeField(_('verified date'), blank=True, null=True)
    approved_date = models.DateTimeField(_('approved date'), blank=True, null=True)
    rejected_date = models.DateTimeField(_('rejected date'), blank=True, null=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='verified_coverage_guarantees'
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='approved_coverage_guarantees'
    )
    rejection_reason = models.TextField(_('rejection reason'), blank=True)
    authenticity_verified = models.BooleanField(_('authenticity verified'), default=False)
    coverage_scope = models.TextField(_('coverage scope'), blank=True)
    version = models.PositiveIntegerField(_('version'), default=1)
    digital_signature = models.FileField(_('digital signature'), upload_to=coverage_document_upload_path, blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('coverage guarantee')
        verbose_name_plural = _('coverage guarantees')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.guarantee_number} - {self.insured_patient.name}"

    @property
    def is_verified(self):
        return self.status == self.GuaranteeStatus.VERIFIED

    @property
    def is_approved(self):
        return self.status == self.GuaranteeStatus.APPROVED

    @property
    def is_rejected(self):
        return self.status == self.GuaranteeStatus.REJECTED


class CoverageDocumentVersion(models.Model):
    """
    Version control for coverage guarantee documents
    """
    coverage_guarantee = models.ForeignKey(
        CoverageGuarantee,
        on_delete=models.CASCADE,
        related_name='document_versions'
    )
    version_number = models.PositiveIntegerField(_('version number'))
    document = models.FileField(_('document'), upload_to=coverage_document_upload_path)
    uploaded_at = models.DateTimeField(_('uploaded at'), auto_now_add=True)
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='uploaded_coverage_documents'
    )
    notes = models.TextField(_('notes'), blank=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('coverage document version')
        verbose_name_plural = _('coverage document versions')
        ordering = ['-uploaded_at']
        unique_together = ['coverage_guarantee', 'version_number']

    def __str__(self):
        return f"{self.coverage_guarantee.guarantee_number} - v{self.version_number}" 