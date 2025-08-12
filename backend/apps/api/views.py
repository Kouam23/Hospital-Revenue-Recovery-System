"""
API Views for Hospital Revenue Recovery System
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q, Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta

from apps.users.models import User, UserProfile, UserActivity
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

from .serializers import (
    # Authentication
    LoginSerializer, RegisterSerializer, UserSerializer,
    UserProfileSerializer, ChangePasswordSerializer,
    
    # Patients
    InsuranceCompanySerializer, InsuredPatientSerializer,
    SelfPayingPatientSerializer, ThirdPartySerializer,
    PatientVisitSerializer,
    
    # Coverage
    ProformaInvoiceSerializer, CoverageGuaranteeSerializer,
    CoverageDocumentVersionSerializer,
    
    # Debts
    ThirdPatientDebtSerializer, SelfPayingPatientDebtSerializer,
    PaymentPlanSerializer, PaymentInstallmentSerializer,
    
    # Follow-ups
    FollowUpTemplateSerializer, FollowUpSerializer,
    FollowUpScheduleSerializer, CommunicationLogSerializer,
    EscalationRuleSerializer,
    
    # Recovery
    RecoveryCaseSerializer, RecoveryActionSerializer,
    CollectionAgencySerializer, LegalCaseSerializer,
    RecoveryPerformanceSerializer,
    
    # Reports
    ReportTemplateSerializer, GeneratedReportSerializer,
    AnalyticsMetricSerializer, DashboardWidgetSerializer,
    ReportScheduleSerializer,
)


class AuthViewSet(viewsets.ViewSet):
    """
    Authentication endpoints
    """
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def login(self, request):
        """User login endpoint"""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = authenticate(
                username=serializer.validated_data['username'],
                password=serializer.validated_data['password']
            )
            if user:
                refresh = RefreshToken.for_user(user)
                return Response({
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                    'user': UserSerializer(user).data
                })
            else:
                return Response(
                    {'error': 'Invalid credentials'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def register(self, request):
        """User registration endpoint"""
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def refresh(self, request):
        """Refresh token endpoint"""
        refresh_token = request.data.get('refresh_token')
        if refresh_token:
            try:
                refresh = RefreshToken(refresh_token)
                return Response({
                    'access_token': str(refresh.access_token),
                })
            except Exception:
                return Response(
                    {'error': 'Invalid refresh token'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
        return Response(
            {'error': 'Refresh token required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=False, methods=['post'])
    def logout(self, request):
        """User logout endpoint"""
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'message': 'Successfully logged out'})
        except Exception:
            return Response(
                {'error': 'Invalid token'},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserViewSet(viewsets.ModelViewSet):
    """
    User management endpoints
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_super_admin:
            return User.objects.all()
        elif user.is_admin:
            return User.objects.filter(role__in=['USER', 'ADMIN'])
        else:
            return User.objects.filter(id=user.id)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user information"""
        return Response(UserSerializer(request.user).data)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if user.check_password(serializer.validated_data['old_password']):
                user.set_password(serializer.validated_data['new_password'])
                user.save()
                return Response({'message': 'Password changed successfully'})
            else:
                return Response(
                    {'error': 'Invalid old password'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics for current user"""
        user = request.user
        today = timezone.now().date()
        
        # Get user-specific statistics based on role
        if user.is_super_admin:
            stats = {
                'total_patients': InsuredPatient.objects.count() + SelfPayingPatient.objects.count(),
                'total_debts': ThirdPatientDebt.objects.count() + SelfPayingPatientDebt.objects.count(),
                'total_recovery_cases': RecoveryCase.objects.count(),
                'total_followups': FollowUp.objects.count(),
            }
        elif user.is_admin:
            stats = {
                'total_patients': InsuredPatient.objects.count() + SelfPayingPatient.objects.count(),
                'total_debts': ThirdPatientDebt.objects.count() + SelfPayingPatientDebt.objects.count(),
                'total_recovery_cases': RecoveryCase.objects.count(),
                'total_followups': FollowUp.objects.count(),
            }
        else:
            stats = {
                'assigned_recovery_cases': RecoveryCase.objects.filter(assigned_to=user).count(),
                'assigned_followups': FollowUp.objects.filter(assigned_to=user).count(),
                'completed_actions': RecoveryAction.objects.filter(
                    assigned_to=user, 
                    action_status='COMPLETED'
                ).count(),
            }
        
        return Response(stats)


class UserProfileViewSet(viewsets.ModelViewSet):
    """
    User profile management endpoints
    """
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_super_admin:
            return UserProfile.objects.all()
        else:
            return UserProfile.objects.filter(user=user)


# Patient Management Viewsets
class InsuranceCompanyViewSet(viewsets.ModelViewSet):
    """Insurance company management"""
    queryset = InsuranceCompany.objects.all()
    serializer_class = InsuranceCompanySerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active insurance companies"""
        queryset = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class InsuredPatientViewSet(viewsets.ModelViewSet):
    """Insured patient management"""
    queryset = InsuredPatient.objects.all()
    serializer_class = InsuredPatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        # Add search functionality
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(insurance_number__icontains=search) |
                Q(phone__icontains=search)
            )
        return queryset

    @action(detail=False, methods=['get'])
    def by_insurance_type(self, request):
        """Get patients by insurance type"""
        insurance_type = request.query_params.get('type', None)
        if insurance_type:
            queryset = self.get_queryset().filter(insurance_type=insurance_type)
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data)
        return Response({'error': 'Insurance type required'}, status=400)


class SelfPayingPatientViewSet(viewsets.ModelViewSet):
    """Self-paying patient management"""
    queryset = SelfPayingPatient.objects.all()
    serializer_class = SelfPayingPatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(card_id__icontains=search) |
                Q(phone__icontains=search)
            )
        return queryset


class ThirdPartyViewSet(viewsets.ModelViewSet):
    """Third-party management"""
    queryset = ThirdParty.objects.all()
    serializer_class = ThirdPartySerializer
    permission_classes = [permissions.IsAuthenticated]


class PatientVisitViewSet(viewsets.ModelViewSet):
    """Patient visit management"""
    queryset = PatientVisit.objects.all()
    serializer_class = PatientVisitSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def unpaid_visits(self, request):
        """Get unpaid patient visits"""
        queryset = self.get_queryset().filter(is_paid=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


# Coverage Management Viewsets
class ProformaInvoiceViewSet(viewsets.ModelViewSet):
    """Proforma invoice management"""
    queryset = ProformaInvoice.objects.all()
    serializer_class = ProformaInvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]


class CoverageGuaranteeViewSet(viewsets.ModelViewSet):
    """Coverage guarantee management"""
    queryset = CoverageGuarantee.objects.all()
    serializer_class = CoverageGuaranteeSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def pending_verification(self, request):
        """Get coverage guarantees pending verification"""
        queryset = self.get_queryset().filter(status='RECEIVED')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CoverageDocumentVersionViewSet(viewsets.ModelViewSet):
    """Coverage document version management"""
    queryset = CoverageDocumentVersion.objects.all()
    serializer_class = CoverageDocumentVersionSerializer
    permission_classes = [permissions.IsAuthenticated]


# Debt Management Viewsets
class ThirdPatientDebtViewSet(viewsets.ModelViewSet):
    """Third-party patient debt management"""
    queryset = ThirdPatientDebt.objects.all()
    serializer_class = ThirdPatientDebtSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue third-party debts"""
        queryset = self.get_queryset().filter(status='OVERDUE')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class SelfPayingPatientDebtViewSet(viewsets.ModelViewSet):
    """Self-paying patient debt management"""
    queryset = SelfPayingPatientDebt.objects.all()
    serializer_class = SelfPayingPatientDebtSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue self-paying debts"""
        queryset = self.get_queryset().filter(status='OVERDUE')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class PaymentPlanViewSet(viewsets.ModelViewSet):
    """Payment plan management"""
    queryset = PaymentPlan.objects.all()
    serializer_class = PaymentPlanSerializer
    permission_classes = [permissions.IsAuthenticated]


class PaymentInstallmentViewSet(viewsets.ModelViewSet):
    """Payment installment management"""
    queryset = PaymentInstallment.objects.all()
    serializer_class = PaymentInstallmentSerializer
    permission_classes = [permissions.IsAuthenticated]


# Follow-up Management Viewsets
class FollowUpTemplateViewSet(viewsets.ModelViewSet):
    """Follow-up template management"""
    queryset = FollowUpTemplate.objects.all()
    serializer_class = FollowUpTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class FollowUpViewSet(viewsets.ModelViewSet):
    """Follow-up management"""
    queryset = FollowUp.objects.all()
    serializer_class = FollowUpSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def scheduled_today(self, request):
        """Get follow-ups scheduled for today"""
        today = timezone.now().date()
        queryset = self.get_queryset().filter(
            scheduled_date__date=today,
            status='SCHEDULED'
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class FollowUpScheduleViewSet(viewsets.ModelViewSet):
    """Follow-up schedule management"""
    queryset = FollowUpSchedule.objects.all()
    serializer_class = FollowUpScheduleSerializer
    permission_classes = [permissions.IsAuthenticated]


class CommunicationLogViewSet(viewsets.ModelViewSet):
    """Communication log management"""
    queryset = CommunicationLog.objects.all()
    serializer_class = CommunicationLogSerializer
    permission_classes = [permissions.IsAuthenticated]


class EscalationRuleViewSet(viewsets.ModelViewSet):
    """Escalation rule management"""
    queryset = EscalationRule.objects.all()
    serializer_class = EscalationRuleSerializer
    permission_classes = [permissions.IsAuthenticated]


# Recovery Management Viewsets
class RecoveryCaseViewSet(viewsets.ModelViewSet):
    """Recovery case management"""
    queryset = RecoveryCase.objects.all()
    serializer_class = RecoveryCaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def high_priority(self, request):
        """Get high priority recovery cases"""
        queryset = self.get_queryset().filter(priority__in=['HIGH', 'URGENT'])
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class RecoveryActionViewSet(viewsets.ModelViewSet):
    """Recovery action management"""
    queryset = RecoveryAction.objects.all()
    serializer_class = RecoveryActionSerializer
    permission_classes = [permissions.IsAuthenticated]


class CollectionAgencyViewSet(viewsets.ModelViewSet):
    """Collection agency management"""
    queryset = CollectionAgency.objects.all()
    serializer_class = CollectionAgencySerializer
    permission_classes = [permissions.IsAuthenticated]


class LegalCaseViewSet(viewsets.ModelViewSet):
    """Legal case management"""
    queryset = LegalCase.objects.all()
    serializer_class = LegalCaseSerializer
    permission_classes = [permissions.IsAuthenticated]


class RecoveryPerformanceViewSet(viewsets.ModelViewSet):
    """Recovery performance management"""
    queryset = RecoveryPerformance.objects.all()
    serializer_class = RecoveryPerformanceSerializer
    permission_classes = [permissions.IsAuthenticated]


# Reports and Analytics Viewsets
class ReportTemplateViewSet(viewsets.ModelViewSet):
    """Report template management"""
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class GeneratedReportViewSet(viewsets.ModelViewSet):
    """Generated report management"""
    queryset = GeneratedReport.objects.all()
    serializer_class = GeneratedReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class AnalyticsMetricViewSet(viewsets.ModelViewSet):
    """Analytics metric management"""
    queryset = AnalyticsMetric.objects.all()
    serializer_class = AnalyticsMetricSerializer
    permission_classes = [permissions.IsAuthenticated]


class DashboardWidgetViewSet(viewsets.ModelViewSet):
    """Dashboard widget management"""
    queryset = DashboardWidget.objects.all()
    serializer_class = DashboardWidgetSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportScheduleViewSet(viewsets.ModelViewSet):
    """Report schedule management"""
    queryset = ReportSchedule.objects.all()
    serializer_class = ReportScheduleSerializer
    permission_classes = [permissions.IsAuthenticated] 