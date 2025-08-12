from rest_framework import serializers
from .models import Patient, Coverage, Debt, FollowUp, Recovery, Report, Settings
from django.contrib.auth.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']

class PatientSerializer(serializers.ModelSerializer):
    age = serializers.ReadOnlyField()
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = '__all__'

class CoverageSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    
    class Meta:
        model = Coverage
        fields = '__all__'

class DebtSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    coverage_info = serializers.CharField(source='coverage.provider_name', read_only=True)
    
    class Meta:
        model = Debt
        fields = '__all__'

class FollowUpSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='debt.patient.full_name', read_only=True)
    debt_amount = serializers.DecimalField(source='debt.amount', max_digits=12, decimal_places=2, read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = FollowUp
        fields = '__all__'

class RecoverySerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='debt.patient.full_name', read_only=True)
    debt_amount = serializers.DecimalField(source='debt.amount', max_digits=12, decimal_places=2, read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Recovery
        fields = '__all__'

class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(source='generated_by.username', read_only=True)
    
    class Meta:
        model = Report
        fields = '__all__'

class SettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settings
        fields = '__all__'

# Dashboard Statistics Serializers
class DashboardStatsSerializer(serializers.Serializer):
    total_patients = serializers.IntegerField()
    total_debts = serializers.IntegerField()
    total_recovered = serializers.DecimalField(max_digits=12, decimal_places=2)
    pending_follow_ups = serializers.IntegerField()
    active_coverages = serializers.IntegerField()
    monthly_recovery_trend = serializers.ListField(child=serializers.DictField())
    debt_status_distribution = serializers.ListField(child=serializers.DictField())
    top_patients_by_debt = serializers.ListField(child=serializers.DictField())

# Search and Filter Serializers
class PatientSearchSerializer(serializers.Serializer):
    search = serializers.CharField(required=False)
    gender = serializers.CharField(required=False)
    age_min = serializers.IntegerField(required=False)
    age_max = serializers.IntegerField(required=False)
    has_insurance = serializers.BooleanField(required=False)

class DebtFilterSerializer(serializers.Serializer):
    status = serializers.CharField(required=False)
    debt_type = serializers.CharField(required=False)
    amount_min = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    amount_max = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    patient_id = serializers.UUIDField(required=False)

class FollowUpFilterSerializer(serializers.Serializer):
    status = serializers.CharField(required=False)
    follow_up_type = serializers.CharField(required=False)
    scheduled_date_from = serializers.DateTimeField(required=False)
    scheduled_date_to = serializers.DateTimeField(required=False)
    debt_id = serializers.UUIDField(required=False) 