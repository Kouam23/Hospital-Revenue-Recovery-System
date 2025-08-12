from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
import json

from .models import Patient, Coverage, Debt, FollowUp, Recovery, Report, Settings
from .serializers import (
    PatientSerializer, CoverageSerializer, DebtSerializer, FollowUpSerializer,
    RecoverySerializer, ReportSerializer, SettingsSerializer, DashboardStatsSerializer,
    PatientSearchSerializer, DebtFilterSerializer, FollowUpFilterSerializer
)

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['first_name', 'last_name', 'phone', 'email', 'insurance_provider']
    ordering_fields = ['first_name', 'last_name', 'created_at', 'date_of_birth']
    ordering = ['-created_at']

    @action(detail=False, methods=['get'])
    def search(self, request):
        serializer = PatientSearchSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        
        queryset = self.get_queryset()
        
        # Search by name, phone, or email
        search = serializer.validated_data.get('search')
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(phone__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Filter by gender
        gender = serializer.validated_data.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        # Filter by age range
        age_min = serializer.validated_data.get('age_min')
        age_max = serializer.validated_data.get('age_max')
        if age_min or age_max:
            today = timezone.now().date()
            if age_min:
                max_birth_date = today - timedelta(days=age_min*365)
                queryset = queryset.filter(date_of_birth__lte=max_birth_date)
            if age_max:
                min_birth_date = today - timedelta(days=age_max*365)
                queryset = queryset.filter(date_of_birth__gte=min_birth_date)
        
        # Filter by insurance status
        has_insurance = serializer.validated_data.get('has_insurance')
        if has_insurance is not None:
            if has_insurance:
                queryset = queryset.filter(insurance_provider__isnull=False).exclude(insurance_provider='')
            else:
                queryset = queryset.filter(Q(insurance_provider__isnull=True) | Q(insurance_provider=''))
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def debts(self, request, pk=None):
        patient = self.get_object()
        debts = Debt.objects.filter(patient=patient)
        serializer = DebtSerializer(debts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def coverages(self, request, pk=None):
        patient = self.get_object()
        coverages = Coverage.objects.filter(patient=patient)
        serializer = CoverageSerializer(coverages, many=True)
        return Response(serializer.data)

class CoverageViewSet(viewsets.ModelViewSet):
    queryset = Coverage.objects.all()
    serializer_class = CoverageSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['coverage_type', 'status', 'patient']
    search_fields = ['provider_name', 'policy_number', 'group_number']
    ordering_fields = ['effective_date', 'expiration_date', 'created_at']
    ordering = ['-created_at']

class DebtViewSet(viewsets.ModelViewSet):
    queryset = Debt.objects.all()
    serializer_class = DebtSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'debt_type', 'patient', 'coverage']
    search_fields = ['description', 'patient__first_name', 'patient__last_name']
    ordering_fields = ['amount', 'date_of_service', 'due_date', 'created_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['get'])
    def filter(self, request):
        serializer = DebtFilterSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        
        queryset = self.get_queryset()
        
        # Filter by status
        status_filter = serializer.validated_data.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by debt type
        debt_type = serializer.validated_data.get('debt_type')
        if debt_type:
            queryset = queryset.filter(debt_type=debt_type)
        
        # Filter by amount range
        amount_min = serializer.validated_data.get('amount_min')
        amount_max = serializer.validated_data.get('amount_max')
        if amount_min:
            queryset = queryset.filter(amount__gte=amount_min)
        if amount_max:
            queryset = queryset.filter(amount__lte=amount_max)
        
        # Filter by date range
        date_from = serializer.validated_data.get('date_from')
        date_to = serializer.validated_data.get('date_to')
        if date_from:
            queryset = queryset.filter(date_of_service__gte=date_from)
        if date_to:
            queryset = queryset.filter(date_of_service__lte=date_to)
        
        # Filter by patient
        patient_id = serializer.validated_data.get('patient_id')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def follow_ups(self, request, pk=None):
        debt = self.get_object()
        follow_ups = FollowUp.objects.filter(debt=debt)
        serializer = FollowUpSerializer(follow_ups, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def recoveries(self, request, pk=None):
        debt = self.get_object()
        recoveries = Recovery.objects.filter(debt=debt)
        serializer = RecoverySerializer(recoveries, many=True)
        return Response(serializer.data)

class FollowUpViewSet(viewsets.ModelViewSet):
    queryset = FollowUp.objects.all()
    serializer_class = FollowUpSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'follow_up_type', 'debt', 'created_by']
    search_fields = ['notes', 'outcome', 'debt__patient__first_name', 'debt__patient__last_name']
    ordering_fields = ['scheduled_date', 'completed_date', 'created_at']
    ordering = ['-scheduled_date']

    @action(detail=False, methods=['get'])
    def filter(self, request):
        serializer = FollowUpFilterSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        
        queryset = self.get_queryset()
        
        # Filter by status
        status_filter = serializer.validated_data.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by follow-up type
        follow_up_type = serializer.validated_data.get('follow_up_type')
        if follow_up_type:
            queryset = queryset.filter(follow_up_type=follow_up_type)
        
        # Filter by scheduled date range
        scheduled_date_from = serializer.validated_data.get('scheduled_date_from')
        scheduled_date_to = serializer.validated_data.get('scheduled_date_to')
        if scheduled_date_from:
            queryset = queryset.filter(scheduled_date__gte=scheduled_date_from)
        if scheduled_date_to:
            queryset = queryset.filter(scheduled_date__lte=scheduled_date_to)
        
        # Filter by debt
        debt_id = serializer.validated_data.get('debt_id')
        if debt_id:
            queryset = queryset.filter(debt_id=debt_id)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        queryset = self.get_queryset().filter(status='SCHEDULED')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        follow_up = self.get_object()
        follow_up.status = 'COMPLETED'
        follow_up.completed_date = timezone.now()
        follow_up.outcome = request.data.get('outcome', '')
        follow_up.save()
        serializer = self.get_serializer(follow_up)
        return Response(serializer.data)

class RecoveryViewSet(viewsets.ModelViewSet):
    queryset = Recovery.objects.all()
    serializer_class = RecoverySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['recovery_type', 'payment_method', 'debt', 'created_by']
    search_fields = ['reference_number', 'notes', 'debt__patient__first_name', 'debt__patient__last_name']
    ordering_fields = ['amount', 'payment_date', 'created_at']
    ordering = ['-payment_date']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['report_type', 'generated_by']
    search_fields = ['title', 'description']
    ordering_fields = ['start_date', 'end_date', 'created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)

class SettingsViewSet(viewsets.ModelViewSet):
    queryset = Settings.objects.all()
    serializer_class = SettingsSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        # Return the first settings object or create one
        settings_obj = Settings.objects.first()
        if not settings_obj:
            settings_obj = Settings.objects.create()
        serializer = self.get_serializer(settings_obj)
        return Response(serializer.data)

class DashboardViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def stats(self, request):
        # Calculate dashboard statistics
        total_patients = Patient.objects.count()
        total_debts = Debt.objects.count()
        total_recovered = Recovery.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        pending_follow_ups = FollowUp.objects.filter(status='SCHEDULED').count()
        active_coverages = Coverage.objects.filter(status='ACTIVE').count()

        # Monthly recovery trend (last 6 months)
        monthly_recovery_trend = []
        for i in range(6):
            month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
            month_end = month_start.replace(day=28) + timedelta(days=4)
            month_end = month_end.replace(day=1) - timedelta(days=1)
            
            month_recovery = Recovery.objects.filter(
                payment_date__gte=month_start,
                payment_date__lte=month_end
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
            
            monthly_recovery_trend.append({
                'month': month_start.strftime('%B %Y'),
                'amount': float(month_recovery)
            })

        # Debt status distribution
        debt_status_distribution = []
        for status_choice in Debt.STATUS_CHOICES:
            count = Debt.objects.filter(status=status_choice[0]).count()
            debt_status_distribution.append({
                'status': status_choice[1],
                'count': count
            })

        # Top patients by debt amount
        top_patients_by_debt = []
        patients_with_debt = Patient.objects.annotate(
            total_debt=Sum('debts__amount')
        ).filter(total_debt__gt=0).order_by('-total_debt')[:10]
        
        for patient in patients_with_debt:
            top_patients_by_debt.append({
                'patient_name': patient.full_name,
                'total_debt': float(patient.total_debt)
            })

        stats = {
            'total_patients': total_patients,
            'total_debts': total_debts,
            'total_recovered': float(total_recovered),
            'pending_follow_ups': pending_follow_ups,
            'active_coverages': active_coverages,
            'monthly_recovery_trend': monthly_recovery_trend,
            'debt_status_distribution': debt_status_distribution,
            'top_patients_by_debt': top_patients_by_debt
        }

        serializer = DashboardStatsSerializer(stats)
        return Response(serializer.data) 