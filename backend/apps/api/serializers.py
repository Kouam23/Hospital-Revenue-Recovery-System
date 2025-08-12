"""
Serializers for Hospital Revenue Recovery System API
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password

from apps.users.models import User, UserProfile
from apps.patients.models import (
    InsuranceCompany, InsuredPatient, SelfPayingPatient, 
    ThirdParty, PatientVisit
)
from apps.coverage.models import (
    ProformaInvoice, CoverageGuarantee, CoverageDocumentVersion
)
from apps.debts.models import (
    ThirdPatientDebt, SelfPayingPatientDebt, 
    PaymentPlan, PaymentInstallment
)
from apps.followups.models import (
    FollowUpTemplate, FollowUp, FollowUpSchedule,
    CommunicationLog, EscalationRule
)
from apps.recovery.models import (
    RecoveryCase, RecoveryAction, CollectionAgency,
    LegalCase, RecoveryPerformance
)
from apps.reports.models import (
    ReportTemplate, GeneratedReport, AnalyticsMetric,
    DashboardWidget, ReportSchedule
)


# Authentication Serializers
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=128, write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include username and password.')

        return attrs


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = (
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone', 'role'
        )

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    is_super_admin = serializers.ReadOnlyField()
    is_admin = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'phone', 'role', 'department', 'employee_id',
            'is_active', 'is_verified', 'is_super_admin', 'is_admin',
            'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    age = serializers.ReadOnlyField()

    class Meta:
        model = UserProfile
        fields = '__all__'


# Patient Management Serializers
class InsuranceCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceCompany
        fields = '__all__'


class InsuredPatientSerializer(serializers.ModelSerializer):
    insurance_company = InsuranceCompanySerializer(read_only=True)
    age = serializers.ReadOnlyField()
    requires_consultation_payment = serializers.ReadOnlyField()
    has_direct_coverage = serializers.ReadOnlyField()

    class Meta:
        model = InsuredPatient
        fields = '__all__'


class SelfPayingPatientSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()

    class Meta:
        model = SelfPayingPatient
        fields = '__all__'


class ThirdPartySerializer(serializers.ModelSerializer):
    class Meta:
        model = ThirdParty
        fields = '__all__'


class PatientVisitSerializer(serializers.ModelSerializer):
    insured_patient = InsuredPatientSerializer(read_only=True)
    self_paying_patient = SelfPayingPatientSerializer(read_only=True)
    patient = serializers.ReadOnlyField()
    outstanding_amount = serializers.ReadOnlyField()
    is_fully_paid = serializers.ReadOnlyField()

    class Meta:
        model = PatientVisit
        fields = '__all__'


# Coverage Management Serializers
class ProformaInvoiceSerializer(serializers.ModelSerializer):
    insured_patient = InsuredPatientSerializer(read_only=True)
    third_party = ThirdPartySerializer(read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = ProformaInvoice
        fields = '__all__'


class CoverageGuaranteeSerializer(serializers.ModelSerializer):
    insured_patient = InsuredPatientSerializer(read_only=True)
    proforma_invoice = ProformaInvoiceSerializer(read_only=True)
    verified_by = UserSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    is_verified = serializers.ReadOnlyField()
    is_approved = serializers.ReadOnlyField()
    is_rejected = serializers.ReadOnlyField()

    class Meta:
        model = CoverageGuarantee
        fields = '__all__'


class CoverageDocumentVersionSerializer(serializers.ModelSerializer):
    coverage_guarantee = CoverageGuaranteeSerializer(read_only=True)
    uploaded_by = UserSerializer(read_only=True)

    class Meta:
        model = CoverageDocumentVersion
        fields = '__all__'


# Debt Management Serializers
class ThirdPatientDebtSerializer(serializers.ModelSerializer):
    insured_patient = InsuredPatientSerializer(read_only=True)
    third_party = ThirdPartySerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    outstanding_amount = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    is_fully_paid = serializers.ReadOnlyField()
    payment_percentage = serializers.ReadOnlyField()

    class Meta:
        model = ThirdPatientDebt
        fields = '__all__'


class SelfPayingPatientDebtSerializer(serializers.ModelSerializer):
    self_paying_patient = SelfPayingPatientSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    outstanding_amount = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    is_fully_paid = serializers.ReadOnlyField()
    payment_percentage = serializers.ReadOnlyField()

    class Meta:
        model = SelfPayingPatientDebt
        fields = '__all__'


class PaymentInstallmentSerializer(serializers.ModelSerializer):
    payment_plan = serializers.PrimaryKeyRelatedField(read_only=True)
    outstanding_amount = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    payment_percentage = serializers.ReadOnlyField()

    class Meta:
        model = PaymentInstallment
        fields = '__all__'


class PaymentPlanSerializer(serializers.ModelSerializer):
    self_paying_patient = SelfPayingPatientSerializer(read_only=True)
    debt = SelfPayingPatientDebtSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    installments = PaymentInstallmentSerializer(many=True, read_only=True)
    total_paid_amount = serializers.ReadOnlyField()
    outstanding_amount = serializers.ReadOnlyField()
    completed_installments = serializers.ReadOnlyField()
    remaining_installments = serializers.ReadOnlyField()
    is_completed = serializers.ReadOnlyField()

    class Meta:
        model = PaymentPlan
        fields = '__all__'


# Follow-up Management Serializers
class FollowUpTemplateSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = FollowUpTemplate
        fields = '__all__'


class FollowUpSerializer(serializers.ModelSerializer):
    insured_patient = InsuredPatientSerializer(read_only=True)
    self_paying_patient = SelfPayingPatientSerializer(read_only=True)
    third_patient_debt = ThirdPatientDebtSerializer(read_only=True)
    self_paying_patient_debt = SelfPayingPatientDebtSerializer(read_only=True)
    template = FollowUpTemplateSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    patient = serializers.ReadOnlyField()
    debt = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    is_completed = serializers.ReadOnlyField()
    is_failed = serializers.ReadOnlyField()

    class Meta:
        model = FollowUp
        fields = '__all__'


class FollowUpScheduleSerializer(serializers.ModelSerializer):
    template = FollowUpTemplateSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = FollowUpSchedule
        fields = '__all__'


class CommunicationLogSerializer(serializers.ModelSerializer):
    follow_up = FollowUpSerializer(read_only=True)

    class Meta:
        model = CommunicationLog
        fields = '__all__'


class EscalationRuleSerializer(serializers.ModelSerializer):
    template = FollowUpTemplateSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = EscalationRule
        fields = '__all__'


# Recovery Management Serializers
class RecoveryCaseSerializer(serializers.ModelSerializer):
    insured_patient = InsuredPatientSerializer(read_only=True)
    self_paying_patient = SelfPayingPatientSerializer(read_only=True)
    third_patient_debt = ThirdPatientDebtSerializer(read_only=True)
    self_paying_patient_debt = SelfPayingPatientDebtSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    patient = serializers.ReadOnlyField()
    debt = serializers.ReadOnlyField()
    recovery_percentage = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    is_high_priority = serializers.ReadOnlyField()

    class Meta:
        model = RecoveryCase
        fields = '__all__'


class RecoveryActionSerializer(serializers.ModelSerializer):
    recovery_case = RecoveryCaseSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    is_completed = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()

    class Meta:
        model = RecoveryAction
        fields = '__all__'


class CollectionAgencySerializer(serializers.ModelSerializer):
    class Meta:
        model = CollectionAgency
        fields = '__all__'


class LegalCaseSerializer(serializers.ModelSerializer):
    recovery_case = RecoveryCaseSerializer(read_only=True)
    assigned_to = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    is_active = serializers.ReadOnlyField()
    is_resolved = serializers.ReadOnlyField()

    class Meta:
        model = LegalCase
        fields = '__all__'


class RecoveryPerformanceSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    completion_rate = serializers.ReadOnlyField()
    success_rate = serializers.ReadOnlyField()
    target_achievement = serializers.ReadOnlyField()

    class Meta:
        model = RecoveryPerformance
        fields = '__all__'


# Reports and Analytics Serializers
class ReportTemplateSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = ReportTemplate
        fields = '__all__'


class GeneratedReportSerializer(serializers.ModelSerializer):
    template = ReportTemplateSerializer(read_only=True)
    requested_by = UserSerializer(read_only=True)
    generation_time = serializers.ReadOnlyField()
    is_completed = serializers.ReadOnlyField()
    is_failed = serializers.ReadOnlyField()

    class Meta:
        model = GeneratedReport
        fields = '__all__'


class AnalyticsMetricSerializer(serializers.ModelSerializer):
    percentage_change = serializers.ReadOnlyField()
    target_achievement = serializers.ReadOnlyField()

    class Meta:
        model = AnalyticsMetric
        fields = '__all__'


class DashboardWidgetSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = DashboardWidget
        fields = '__all__'


class ReportScheduleSerializer(serializers.ModelSerializer):
    template = ReportTemplateSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = ReportSchedule
        fields = '__all__'