import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Types
export interface Patient {
  id: string;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  gender: 'M' | 'F' | 'O';
  marital_status: 'S' | 'M' | 'D' | 'W';
  phone: string;
  email?: string;
  address: string;
  emergency_contact: string;
  emergency_phone: string;
  insurance_provider?: string;
  insurance_policy_number?: string;
  created_at: string;
  updated_at: string;
  age?: number;
  full_name?: string;
}

export interface Coverage {
  id: string;
  patient: string;
  patient_name?: string;
  coverage_type: 'HEALTH' | 'AUTO' | 'WORKERS_COMP' | 'LIABILITY' | 'OTHER';
  provider_name: string;
  policy_number: string;
  group_number?: string;
  effective_date: string;
  expiration_date: string;
  status: 'ACTIVE' | 'INACTIVE' | 'PENDING' | 'EXPIRED';
  deductible: number;
  copay: number;
  coinsurance: number;
  max_benefit?: number;
  notes?: string;
  created_at: string;
  updated_at: string;
}

export interface Debt {
  id: string;
  patient: string;
  patient_name?: string;
  coverage?: string;
  coverage_info?: string;
  debt_type: 'MEDICAL' | 'PROCEDURE' | 'MEDICATION' | 'EQUIPMENT' | 'CONSULTATION' | 'OTHER';
  description: string;
  amount: number;
  date_of_service: string;
  due_date: string;
  status: 'PENDING' | 'ACTIVE' | 'IN_COLLECTION' | 'PAID' | 'WRITTEN_OFF' | 'DISPUTED';
  insurance_paid: number;
  patient_responsible: number;
  notes?: string;
  created_at: string;
  updated_at: string;
}

export interface FollowUp {
  id: string;
  debt: string;
  patient_name?: string;
  debt_amount?: number;
  follow_up_type: 'PHONE' | 'EMAIL' | 'LETTER' | 'IN_PERSON' | 'PAYMENT_PLAN' | 'INSURANCE_FOLLOW_UP';
  scheduled_date: string;
  completed_date?: string;
  status: 'SCHEDULED' | 'COMPLETED' | 'NO_ANSWER' | 'CALLBACK' | 'RESCHEDULED';
  notes: string;
  outcome?: string;
  next_follow_up_date?: string;
  created_by?: string;
  created_by_name?: string;
  created_at: string;
  updated_at: string;
}

export interface Recovery {
  id: string;
  debt: string;
  patient_name?: string;
  debt_amount?: number;
  recovery_type: 'PAYMENT' | 'PAYMENT_PLAN' | 'INSURANCE_PAYMENT' | 'WRITE_OFF' | 'DISCOUNT';
  amount: number;
  payment_method: 'CASH' | 'CHECK' | 'CREDIT_CARD' | 'DEBIT_CARD' | 'BANK_TRANSFER' | 'INSURANCE' | 'OTHER';
  payment_date: string;
  reference_number?: string;
  notes?: string;
  created_by?: string;
  created_by_name?: string;
  created_at: string;
  updated_at: string;
}

export interface Report {
  id: string;
  report_type: 'DAILY' | 'WEEKLY' | 'MONTHLY' | 'QUARTERLY' | 'YEARLY' | 'CUSTOM';
  title: string;
  description?: string;
  start_date: string;
  end_date: string;
  generated_by?: string;
  generated_by_name?: string;
  file_path?: string;
  created_at: string;
}

export interface Settings {
  id: string;
  hospital_name: string;
  hospital_address?: string;
  hospital_phone?: string;
  hospital_email?: string;
  default_currency: string;
  auto_follow_up_days: number;
  collection_agency_threshold: number;
  max_payment_plan_months: number;
  interest_rate: number;
  late_fee_percentage: number;
  created_at: string;
  updated_at: string;
}

export interface DashboardStats {
  total_patients: number;
  total_debts: number;
  total_recovered: number;
  pending_follow_ups: number;
  active_coverages: number;
  monthly_recovery_trend: Array<{ month: string; amount: number }>;
  debt_status_distribution: Array<{ status: string; count: number }>;
  top_patients_by_debt: Array<{ patient_name: string; total_debt: number }>;
}

// API Functions
export const apiService = {
  // Dashboard
  getDashboardStats: (): Promise<DashboardStats> => 
    api.get('/dashboard/stats/').then(res => res.data),

  // Patients
  getPatients: (params?: any): Promise<{ results: Patient[]; count: number }> => 
    api.get('/patients/', { params }).then(res => res.data),
  
  getPatient: (id: string): Promise<Patient> => 
    api.get(`/patients/${id}/`).then(res => res.data),
  
  createPatient: (data: Partial<Patient>): Promise<Patient> => 
    api.post('/patients/', data).then(res => res.data),
  
  updatePatient: (id: string, data: Partial<Patient>): Promise<Patient> => 
    api.put(`/patients/${id}/`, data).then(res => res.data),
  
  deletePatient: (id: string): Promise<void> => 
    api.delete(`/patients/${id}/`).then(res => res.data),
  
  searchPatients: (params: any): Promise<{ results: Patient[]; count: number }> => 
    api.get('/patients/search/', { params }).then(res => res.data),
  
  getPatientDebts: (id: string): Promise<Debt[]> => 
    api.get(`/patients/${id}/debts/`).then(res => res.data),
  
  getPatientCoverages: (id: string): Promise<Coverage[]> => 
    api.get(`/patients/${id}/coverages/`).then(res => res.data),

  // Coverages
  getCoverages: (params?: any): Promise<{ results: Coverage[]; count: number }> => 
    api.get('/coverages/', { params }).then(res => res.data),
  
  getCoverage: (id: string): Promise<Coverage> => 
    api.get(`/coverages/${id}/`).then(res => res.data),
  
  createCoverage: (data: Partial<Coverage>): Promise<Coverage> => 
    api.post('/coverages/', data).then(res => res.data),
  
  updateCoverage: (id: string, data: Partial<Coverage>): Promise<Coverage> => 
    api.put(`/coverages/${id}/`, data).then(res => res.data),
  
  deleteCoverage: (id: string): Promise<void> => 
    api.delete(`/coverages/${id}/`).then(res => res.data),

  // Debts
  getDebts: (params?: any): Promise<{ results: Debt[]; count: number }> => 
    api.get('/debts/', { params }).then(res => res.data),
  
  getDebt: (id: string): Promise<Debt> => 
    api.get(`/debts/${id}/`).then(res => res.data),
  
  createDebt: (data: Partial<Debt>): Promise<Debt> => 
    api.post('/debts/', data).then(res => res.data),
  
  updateDebt: (id: string, data: Partial<Debt>): Promise<Debt> => 
    api.put(`/debts/${id}/`, data).then(res => res.data),
  
  deleteDebt: (id: string): Promise<void> => 
    api.delete(`/debts/${id}/`).then(res => res.data),
  
  filterDebts: (params: any): Promise<{ results: Debt[]; count: number }> => 
    api.get('/debts/filter/', { params }).then(res => res.data),
  
  getDebtFollowUps: (id: string): Promise<FollowUp[]> => 
    api.get(`/debts/${id}/follow_ups/`).then(res => res.data),
  
  getDebtRecoveries: (id: string): Promise<Recovery[]> => 
    api.get(`/debts/${id}/recoveries/`).then(res => res.data),

  // Follow-ups
  getFollowUps: (params?: any): Promise<{ results: FollowUp[]; count: number }> => 
    api.get('/follow-ups/', { params }).then(res => res.data),
  
  getFollowUp: (id: string): Promise<FollowUp> => 
    api.get(`/follow-ups/${id}/`).then(res => res.data),
  
  createFollowUp: (data: Partial<FollowUp>): Promise<FollowUp> => 
    api.post('/follow-ups/', data).then(res => res.data),
  
  updateFollowUp: (id: string, data: Partial<FollowUp>): Promise<FollowUp> => 
    api.put(`/follow-ups/${id}/`, data).then(res => res.data),
  
  deleteFollowUp: (id: string): Promise<void> => 
    api.delete(`/follow-ups/${id}/`).then(res => res.data),
  
  filterFollowUps: (params: any): Promise<{ results: FollowUp[]; count: number }> => 
    api.get('/follow-ups/filter/', { params }).then(res => res.data),
  
  getPendingFollowUps: (): Promise<FollowUp[]> => 
    api.get('/follow-ups/pending/').then(res => res.data),
  
  completeFollowUp: (id: string, outcome: string): Promise<FollowUp> => 
    api.post(`/follow-ups/${id}/complete/`, { outcome }).then(res => res.data),

  // Recoveries
  getRecoveries: (params?: any): Promise<{ results: Recovery[]; count: number }> => 
    api.get('/recoveries/', { params }).then(res => res.data),
  
  getRecovery: (id: string): Promise<Recovery> => 
    api.get(`/recoveries/${id}/`).then(res => res.data),
  
  createRecovery: (data: Partial<Recovery>): Promise<Recovery> => 
    api.post('/recoveries/', data).then(res => res.data),
  
  updateRecovery: (id: string, data: Partial<Recovery>): Promise<Recovery> => 
    api.put(`/recoveries/${id}/`, data).then(res => res.data),
  
  deleteRecovery: (id: string): Promise<void> => 
    api.delete(`/recoveries/${id}/`).then(res => res.data),

  // Reports
  getReports: (params?: any): Promise<{ results: Report[]; count: number }> => 
    api.get('/reports/', { params }).then(res => res.data),
  
  getReport: (id: string): Promise<Report> => 
    api.get(`/reports/${id}/`).then(res => res.data),
  
  createReport: (data: Partial<Report>): Promise<Report> => 
    api.post('/reports/', data).then(res => res.data),
  
  updateReport: (id: string, data: Partial<Report>): Promise<Report> => 
    api.put(`/reports/${id}/`, data).then(res => res.data),
  
  deleteReport: (id: string): Promise<void> => 
    api.delete(`/reports/${id}/`).then(res => res.data),

  // Settings
  getSettings: (): Promise<Settings> => 
    api.get('/settings/').then(res => res.data),
  
  updateSettings: (data: Partial<Settings>): Promise<Settings> => 
    api.put('/settings/', data).then(res => res.data),
};

export default api; 