"""
API URLs for Hospital Revenue Recovery System
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    # Authentication
    AuthViewSet,
    
    # Users
    UserViewSet,
    UserProfileViewSet,
    
    # Patients
    InsuranceCompanyViewSet,
    InsuredPatientViewSet,
    SelfPayingPatientViewSet,
    ThirdPartyViewSet,
    PatientVisitViewSet,
    
    # Coverage
    ProformaInvoiceViewSet,
    CoverageGuaranteeViewSet,
    CoverageDocumentVersionViewSet,
    
    # Debts
    ThirdPatientDebtViewSet,
    SelfPayingPatientDebtViewSet,
    PaymentPlanViewSet,
    PaymentInstallmentViewSet,
    
    # Follow-ups
    FollowUpTemplateViewSet,
    FollowUpViewSet,
    FollowUpScheduleViewSet,
    CommunicationLogViewSet,
    EscalationRuleViewSet,
    
    # Recovery
    RecoveryCaseViewSet,
    RecoveryActionViewSet,
    CollectionAgencyViewSet,
    LegalCaseViewSet,
    RecoveryPerformanceViewSet,
    
    # Reports
    ReportTemplateViewSet,
    GeneratedReportViewSet,
    AnalyticsMetricViewSet,
    DashboardWidgetViewSet,
    ReportScheduleViewSet,
)

# Create router and register viewsets
router = DefaultRouter()

# Authentication
router.register(r'auth', AuthViewSet, basename='auth')

# Users
router.register(r'users', UserViewSet, basename='users')
router.register(r'user-profiles', UserProfileViewSet, basename='user-profiles')

# Patients
router.register(r'insurance-companies', InsuranceCompanyViewSet, basename='insurance-companies')
router.register(r'insured-patients', InsuredPatientViewSet, basename='insured-patients')
router.register(r'self-paying-patients', SelfPayingPatientViewSet, basename='self-paying-patients')
router.register(r'third-parties', ThirdPartyViewSet, basename='third-parties')
router.register(r'patient-visits', PatientVisitViewSet, basename='patient-visits')

# Coverage
router.register(r'proforma-invoices', ProformaInvoiceViewSet, basename='proforma-invoices')
router.register(r'coverage-guarantees', CoverageGuaranteeViewSet, basename='coverage-guarantees')
router.register(r'coverage-document-versions', CoverageDocumentVersionViewSet, basename='coverage-document-versions')

# Debts
router.register(r'third-patient-debts', ThirdPatientDebtViewSet, basename='third-patient-debts')
router.register(r'self-paying-patient-debts', SelfPayingPatientDebtViewSet, basename='self-paying-patient-debts')
router.register(r'payment-plans', PaymentPlanViewSet, basename='payment-plans')
router.register(r'payment-installments', PaymentInstallmentViewSet, basename='payment-installments')

# Follow-ups
router.register(r'followup-templates', FollowUpTemplateViewSet, basename='followup-templates')
router.register(r'followups', FollowUpViewSet, basename='followups')
router.register(r'followup-schedules', FollowUpScheduleViewSet, basename='followup-schedules')
router.register(r'communication-logs', CommunicationLogViewSet, basename='communication-logs')
router.register(r'escalation-rules', EscalationRuleViewSet, basename='escalation-rules')

# Recovery
router.register(r'recovery-cases', RecoveryCaseViewSet, basename='recovery-cases')
router.register(r'recovery-actions', RecoveryActionViewSet, basename='recovery-actions')
router.register(r'collection-agencies', CollectionAgencyViewSet, basename='collection-agencies')
router.register(r'legal-cases', LegalCaseViewSet, basename='legal-cases')
router.register(r'recovery-performance', RecoveryPerformanceViewSet, basename='recovery-performance')

# Reports
router.register(r'report-templates', ReportTemplateViewSet, basename='report-templates')
router.register(r'generated-reports', GeneratedReportViewSet, basename='generated-reports')
router.register(r'analytics-metrics', AnalyticsMetricViewSet, basename='analytics-metrics')
router.register(r'dashboard-widgets', DashboardWidgetViewSet, basename='dashboard-widgets')
router.register(r'report-schedules', ReportScheduleViewSet, basename='report-schedules')

urlpatterns = [
    path('', include(router.urls)),
] 