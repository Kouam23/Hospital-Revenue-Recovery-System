from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
import uuid

from hospital.models import Patient, Coverage, Debt, FollowUp, Recovery, Settings

class Command(BaseCommand):
    help = 'Create sample data for the hospital revenue recovery system'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create a superuser if it doesn't exist
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@hospital.com', 'admin123')
            self.stdout.write('Created superuser: admin/admin123')
        
        # Create settings
        if not Settings.objects.exists():
            Settings.objects.create(
                hospital_name="General Hospital Revenue Recovery System",
                hospital_address="123 Medical Center Dr, Healthcare City, HC 12345",
                hospital_phone="+1 (555) 123-4567",
                hospital_email="info@generalhospital.com",
                default_currency="XAF",
                auto_follow_up_days=30,
                collection_agency_threshold=1000.00,
                max_payment_plan_months=12,
                interest_rate=5.00,
                late_fee_percentage=5.00
            )
            self.stdout.write('Created system settings')
        
        # Create sample patients
        patients_data = [
            {
                'first_name': 'John',
                'last_name': 'Smith',
                'date_of_birth': date(1985, 3, 15),
                'gender': 'M',
                'marital_status': 'M',
                'phone': '+1 (555) 123-4567',
                'email': 'john.smith@email.com',
                'address': '123 Main St, Anytown, AT 12345',
                'emergency_contact': 'Jane Smith',
                'emergency_phone': '+1 (555) 123-4568',
                'insurance_provider': 'Blue Cross Blue Shield',
                'insurance_policy_number': 'BCBS123456789'
            },
            {
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'date_of_birth': date(1990, 7, 22),
                'gender': 'F',
                'marital_status': 'S',
                'phone': '+1 (555) 234-5678',
                'email': 'sarah.johnson@email.com',
                'address': '456 Oak Ave, Somewhere, SW 23456',
                'emergency_contact': 'Mike Johnson',
                'emergency_phone': '+1 (555) 234-5679',
                'insurance_provider': 'Aetna',
                'insurance_policy_number': 'AETNA987654321'
            },
            {
                'first_name': 'Michael',
                'last_name': 'Brown',
                'date_of_birth': date(1978, 11, 8),
                'gender': 'M',
                'marital_status': 'D',
                'phone': '+1 (555) 345-6789',
                'email': 'michael.brown@email.com',
                'address': '789 Pine Rd, Elsewhere, EW 34567',
                'emergency_contact': 'Lisa Brown',
                'emergency_phone': '+1 (555) 345-6790',
                'insurance_provider': 'Cigna',
                'insurance_policy_number': 'CIGNA456789123'
            },
            {
                'first_name': 'Emily',
                'last_name': 'Davis',
                'date_of_birth': date(1995, 4, 12),
                'gender': 'F',
                'marital_status': 'M',
                'phone': '+1 (555) 456-7890',
                'email': 'emily.davis@email.com',
                'address': '321 Elm St, Nowhere, NW 45678',
                'emergency_contact': 'Robert Davis',
                'emergency_phone': '+1 (555) 456-7891',
                'insurance_provider': 'UnitedHealth',
                'insurance_policy_number': 'UHC789123456'
            },
            {
                'first_name': 'David',
                'last_name': 'Wilson',
                'date_of_birth': date(1982, 9, 30),
                'gender': 'M',
                'marital_status': 'M',
                'phone': '+1 (555) 567-8901',
                'email': 'david.wilson@email.com',
                'address': '654 Maple Dr, Anywhere, AW 56789',
                'emergency_contact': 'Jennifer Wilson',
                'emergency_phone': '+1 (555) 567-8902',
                'insurance_provider': 'Humana',
                'insurance_policy_number': 'HUMANA321654987'
            }
        ]
        
        patients = []
        for patient_data in patients_data:
            patient, created = Patient.objects.get_or_create(
                first_name=patient_data['first_name'],
                last_name=patient_data['last_name'],
                defaults=patient_data
            )
            if created:
                patients.append(patient)
                self.stdout.write(f'Created patient: {patient.full_name}')
        
        # Create sample coverages
        coverage_data = [
            {
                'coverage_type': 'HEALTH',
                'provider_name': 'Blue Cross Blue Shield',
                'policy_number': 'BCBS123456789',
                'group_number': 'GRP001',
                'effective_date': date(2023, 1, 1),
                'expiration_date': date(2024, 12, 31),
                'status': 'ACTIVE',
                'deductible': 500.00,
                'copay': 25.00,
                'coinsurance': 20.00,
                'max_benefit': 1000000.00
            },
            {
                'coverage_type': 'HEALTH',
                'provider_name': 'Aetna',
                'policy_number': 'AETNA987654321',
                'group_number': 'GRP002',
                'effective_date': date(2023, 3, 1),
                'expiration_date': date(2024, 2, 28),
                'status': 'ACTIVE',
                'deductible': 750.00,
                'copay': 30.00,
                'coinsurance': 25.00,
                'max_benefit': 2000000.00
            },
            {
                'coverage_type': 'HEALTH',
                'provider_name': 'Cigna',
                'policy_number': 'CIGNA456789123',
                'group_number': 'GRP003',
                'effective_date': date(2023, 6, 1),
                'expiration_date': date(2024, 5, 31),
                'status': 'ACTIVE',
                'deductible': 1000.00,
                'copay': 35.00,
                'coinsurance': 30.00,
                'max_benefit': 1500000.00
            }
        ]
        
        coverages = []
        for i, coverage_data in enumerate(coverage_data):
            if i < len(patients):
                coverage, created = Coverage.objects.get_or_create(
                    patient=patients[i],
                    policy_number=coverage_data['policy_number'],
                    defaults=coverage_data
                )
                if created:
                    coverages.append(coverage)
                    self.stdout.write(f'Created coverage for {coverage.patient.full_name}')
        
        # Create sample debts
        debt_data = [
            {
                'debt_type': 'MEDICAL',
                'description': 'Emergency room visit for chest pain',
                'amount': 2500.00,
                'date_of_service': date(2023, 12, 15),
                'due_date': date(2024, 1, 15),
                'status': 'PENDING',
                'insurance_paid': 2000.00,
                'patient_responsible': 500.00
            },
            {
                'debt_type': 'PROCEDURE',
                'description': 'Appendectomy surgery',
                'amount': 15000.00,
                'date_of_service': date(2023, 11, 20),
                'due_date': date(2023, 12, 20),
                'status': 'ACTIVE',
                'insurance_paid': 12000.00,
                'patient_responsible': 3000.00
            },
            {
                'debt_type': 'MEDICATION',
                'description': 'Prescription medications for diabetes',
                'amount': 800.00,
                'date_of_service': date(2023, 12, 1),
                'due_date': date(2024, 1, 1),
                'status': 'IN_COLLECTION',
                'insurance_paid': 600.00,
                'patient_responsible': 200.00
            },
            {
                'debt_type': 'CONSULTATION',
                'description': 'Cardiology consultation',
                'amount': 350.00,
                'date_of_service': date(2023, 12, 10),
                'due_date': date(2024, 1, 10),
                'status': 'PAID',
                'insurance_paid': 280.00,
                'patient_responsible': 70.00
            },
            {
                'debt_type': 'EQUIPMENT',
                'description': 'CPAP machine rental',
                'amount': 1200.00,
                'date_of_service': date(2023, 10, 15),
                'due_date': date(2023, 11, 15),
                'status': 'DISPUTED',
                'insurance_paid': 0.00,
                'patient_responsible': 1200.00
            }
        ]
        
        debts = []
        for i, debt_data in enumerate(debt_data):
            if i < len(patients):
                debt, created = Debt.objects.get_or_create(
                    patient=patients[i],
                    description=debt_data['description'],
                    date_of_service=debt_data['date_of_service'],
                    defaults=debt_data
                )
                if created:
                    debts.append(debt)
                    self.stdout.write(f'Created debt for {debt.patient.full_name}: ${debt.amount}')
        
        # Create sample follow-ups
        follow_up_data = [
            {
                'follow_up_type': 'PHONE',
                'scheduled_date': timezone.now() + timedelta(days=1),
                'status': 'SCHEDULED',
                'notes': 'Initial follow-up call to discuss payment options'
            },
            {
                'follow_up_type': 'EMAIL',
                'scheduled_date': timezone.now() + timedelta(days=3),
                'status': 'SCHEDULED',
                'notes': 'Send payment reminder email'
            },
            {
                'follow_up_type': 'LETTER',
                'scheduled_date': timezone.now() + timedelta(days=7),
                'status': 'SCHEDULED',
                'notes': 'Send formal payment demand letter'
            }
        ]
        
        for i, follow_up_data in enumerate(follow_up_data):
            if i < len(debts):
                follow_up, created = FollowUp.objects.get_or_create(
                    debt=debts[i],
                    follow_up_type=follow_up_data['follow_up_type'],
                    scheduled_date=follow_up_data['scheduled_date'],
                    defaults=follow_up_data
                )
                if created:
                    self.stdout.write(f'Created follow-up for {follow_up.debt.patient.full_name}')
        
        # Create sample recoveries
        recovery_data = [
            {
                'recovery_type': 'PAYMENT',
                'amount': 500.00,
                'payment_method': 'CREDIT_CARD',
                'payment_date': date(2024, 1, 5),
                'reference_number': 'CC123456789',
                'notes': 'Full payment received via credit card'
            },
            {
                'recovery_type': 'PAYMENT_PLAN',
                'amount': 150.00,
                'payment_method': 'BANK_TRANSFER',
                'payment_date': date(2024, 1, 10),
                'reference_number': 'BT987654321',
                'notes': 'First installment of payment plan'
            }
        ]
        
        for i, recovery_data in enumerate(recovery_data):
            if i < len(debts):
                recovery, created = Recovery.objects.get_or_create(
                    debt=debts[i],
                    recovery_type=recovery_data['recovery_type'],
                    payment_date=recovery_data['payment_date'],
                    defaults=recovery_data
                )
                if created:
                    self.stdout.write(f'Created recovery for {recovery.debt.patient.full_name}: ${recovery.amount}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created sample data:\n'
                f'- {len(patients)} patients\n'
                f'- {len(coverages)} coverages\n'
                f'- {len(debts)} debts\n'
                f'- {FollowUp.objects.count()} follow-ups\n'
                f'- {Recovery.objects.count()} recoveries\n'
                f'- System settings'
            )
        ) 