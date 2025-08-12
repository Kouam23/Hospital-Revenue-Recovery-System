import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  DollarSign, 
  Plus, 
  Search, 
  Filter, 
  Edit, 
  Trash2, 
  Eye, 
  Calendar,
  AlertCircle,
  ChevronDown,
  ChevronUp,
  TrendingUp,
  TrendingDown,
  Clock,
  CheckCircle,
  XCircle,
  Phone
} from 'lucide-react';
import { apiService, Debt, Patient } from '../../services/api';

interface DebtFormData {
  patient: string;
  coverage?: string;
  debt_type: 'MEDICAL' | 'PROCEDURE' | 'MEDICATION' | 'EQUIPMENT' | 'CONSULTATION' | 'OTHER';
  description: string;
  amount: number;
  date_of_service: string;
  due_date: string;
  status: 'PENDING' | 'ACTIVE' | 'IN_COLLECTION' | 'PAID' | 'WRITTEN_OFF' | 'DISPUTED';
  insurance_paid: number;
  patient_responsible: number;
  notes: string;
}

const Debts: React.FC = () => {
  const [debts, setDebts] = useState<Debt[]>([]);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showFilters, setShowFilters] = useState(false);
  const [filters, setFilters] = useState({
    status: '',
    debt_type: '',
    amount_min: '',
    amount_max: '',
    date_from: '',
    date_to: ''
  });
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingDebt, setEditingDebt] = useState<Debt | null>(null);
  const [formData, setFormData] = useState<DebtFormData>({
    patient: '',
    coverage: '',
    debt_type: 'MEDICAL',
    description: '',
    amount: 0,
    date_of_service: '',
    due_date: '',
    status: 'PENDING',
    insurance_paid: 0,
    patient_responsible: 0,
    notes: ''
  });
  const [showFollowUpModal, setShowFollowUpModal] = useState(false);
  const [followUpDebt, setFollowUpDebt] = useState<Debt | null>(null);
  const [followUpType, setFollowUpType] = useState<'PHONE' | 'EMAIL' | 'LETTER' | 'IN_PERSON' | 'PAYMENT_PLAN' | 'INSURANCE_FOLLOW_UP'>('PHONE');
  const [scheduledDate, setScheduledDate] = useState('');
  const [followUpNotes, setFollowUpNotes] = useState('');
  const [followUpSuccess, setFollowUpSuccess] = useState('');

  useEffect(() => {
    loadDebts();
    loadPatients();
  }, []);

  const loadDebts = async () => {
    try {
      setLoading(true);
      const response = await apiService.getDebts();
      setDebts(response.results || []);
      setError(null);
    } catch (err) {
      setError('Failed to load debts');
      console.error('Debts load error:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadPatients = async () => {
    try {
      const response = await apiService.getPatients();
      setPatients(response.results || []);
    } catch (err) {
      console.error('Patients load error:', err);
    }
  };

  const handleSearch = async () => {
    try {
      setLoading(true);
      const params = {
        search: searchTerm,
        ...filters
      };
      const response = await apiService.filterDebts(params);
      setDebts(response.results || []);
    } catch (err) {
      setError('Search failed');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddDebt = async () => {
    try {
      await apiService.createDebt(formData);
      setShowAddModal(false);
      resetForm();
      loadDebts();
    } catch (err) {
      setError('Failed to add debt');
      console.error('Add debt error:', err);
    }
  };

  const handleEditDebt = async () => {
    if (!editingDebt) return;
    try {
      await apiService.updateDebt(editingDebt.id, formData);
      setEditingDebt(null);
      resetForm();
      loadDebts();
    } catch (err) {
      setError('Failed to update debt');
      console.error('Update debt error:', err);
    }
  };

  const handleDeleteDebt = async (id: string) => {
    if (!window.confirm('Are you sure you want to delete this debt?')) return;
    try {
      await apiService.deleteDebt(id);
      loadDebts();
    } catch (err) {
      setError('Failed to delete debt');
      console.error('Delete debt error:', err);
    }
  };

  const resetForm = () => {
    setFormData({
      patient: '',
      coverage: '',
      debt_type: 'MEDICAL',
      description: '',
      amount: 0,
      date_of_service: '',
      due_date: '',
      status: 'PENDING',
      insurance_paid: 0,
      patient_responsible: 0,
      notes: ''
    });
  };

  const openEditModal = (debt: Debt) => {
    setEditingDebt(debt);
    setFormData({
      patient: debt.patient,
      coverage: debt.coverage || '',
      debt_type: debt.debt_type,
      description: debt.description,
      amount: debt.amount,
      date_of_service: debt.date_of_service,
      due_date: debt.due_date,
      status: debt.status,
      insurance_paid: debt.insurance_paid,
      patient_responsible: debt.patient_responsible,
      notes: debt.notes || ''
    });
  };

  const openFollowUpModal = (debt: Debt) => {
    setFollowUpDebt(debt);
    setShowFollowUpModal(true);
    setScheduledDate('');
    setFollowUpNotes('');
    setFollowUpType('PHONE');
    setFollowUpSuccess('');
  };
  const handleScheduleFollowUp = async () => {
    if (!followUpDebt || !scheduledDate) return;
    try {
      await apiService.createFollowUp({
        debt: followUpDebt.id,
        follow_up_type: followUpType,
        scheduled_date: scheduledDate,
        status: 'SCHEDULED',
        notes: followUpNotes,
      });
      setShowFollowUpModal(false);
      setFollowUpSuccess('Follow-up scheduled successfully!');
      setTimeout(() => setFollowUpSuccess(''), 3000);
    } catch (err) {
      setFollowUpSuccess('Failed to schedule follow-up.');
      setTimeout(() => setFollowUpSuccess(''), 3000);
    }
  };

  const formatCurrency = (amount: number) => {
    if (typeof amount !== 'number' || isNaN(amount) || !isFinite(amount)) return '0 FCFA';
    return new Intl.NumberFormat('fr-CM', {
      style: 'currency',
      currency: 'XAF',
      currencyDisplay: 'symbol',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount) + ' FCFA';
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString();
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'PAID':
        return 'bg-green-100 text-green-800';
      case 'PENDING':
        return 'bg-yellow-100 text-yellow-800';
      case 'ACTIVE':
        return 'bg-blue-100 text-blue-800';
      case 'IN_COLLECTION':
        return 'bg-red-100 text-red-800';
      case 'DISPUTED':
        return 'bg-orange-100 text-orange-800';
      case 'WRITTEN_OFF':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'PAID':
        return <CheckCircle className="h-4 w-4" />;
      case 'PENDING':
        return <Clock className="h-4 w-4" />;
      case 'ACTIVE':
        return <TrendingUp className="h-4 w-4" />;
      case 'IN_COLLECTION':
        return <TrendingDown className="h-4 w-4" />;
      case 'DISPUTED':
        return <AlertCircle className="h-4 w-4" />;
      case 'WRITTEN_OFF':
        return <XCircle className="h-4 w-4" />;
      default:
        return <Clock className="h-4 w-4" />;
    }
  };

  const getDebtTypeLabel = (type: string) => {
    switch (type) {
      case 'MEDICAL': return 'Medical Services';
      case 'PROCEDURE': return 'Medical Procedure';
      case 'MEDICATION': return 'Medication';
      case 'EQUIPMENT': return 'Medical Equipment';
      case 'CONSULTATION': return 'Consultation';
      case 'OTHER': return 'Other';
      default: return type;
    }
  };

  const calculateTotalDebt = () => {
    if (!debts || debts.length === 0) return 0;
    return debts.reduce((sum, debt) => sum + (Number(debt.amount) || 0), 0);
  };

  const calculateTotalRecovered = () => {
    if (!debts || debts.length === 0) return 0;
    return debts.reduce((sum, debt) => sum + (Number(debt.insurance_paid) || 0), 0);
  };

  const calculateOutstandingDebt = () => {
    if (!debts || debts.length === 0) return 0;
    return debts.reduce((sum, debt) => sum + (Number(debt.patient_responsible) || 0), 0);
  };

  if (loading && debts.length === 0) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Debts</h1>
          <p className="text-gray-600">Manage patient debts and payment tracking</p>
        </div>
        <div className="flex space-x-3">
          <button
            onClick={() => setShowAddModal(true)}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center space-x-2"
          >
            <Plus className="h-4 w-4" />
            <span>Add Debt</span>
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="bg-white rounded-xl shadow-sm border border-gray-200 p-6"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Debt</p>
              <p className="text-3xl font-bold text-gray-900">{formatCurrency(calculateTotalDebt())}</p>
            </div>
            <div className="p-3 bg-red-100 rounded-lg">
              <DollarSign className="h-6 w-6 text-red-600" />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
          className="bg-white rounded-xl shadow-sm border border-gray-200 p-6"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Insurance Paid</p>
              <p className="text-3xl font-bold text-gray-900">{formatCurrency(calculateTotalRecovered())}</p>
            </div>
            <div className="p-3 bg-green-100 rounded-lg">
              <TrendingUp className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.2 }}
          className="bg-white rounded-xl shadow-sm border border-gray-200 p-6"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Outstanding</p>
              <p className="text-3xl font-bold text-gray-900">{formatCurrency(calculateOutstandingDebt())}</p>
            </div>
            <div className="p-3 bg-yellow-100 rounded-lg">
              <Clock className="h-6 w-6 text-yellow-600" />
            </div>
          </div>
        </motion.div>
      </div>

      {/* Search and Filters */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex flex-col lg:flex-row gap-4">
          <div className="flex-1">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
              <input
                type="text"
                placeholder="Search debts by description or patient name..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
              />
            </div>
          </div>
          <div className="flex space-x-3">
            <button
              onClick={() => setShowFilters(!showFilters)}
              className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors flex items-center space-x-2"
            >
              <Filter className="h-4 w-4" />
              <span>Filters</span>
              {showFilters ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
            </button>
            <button
              onClick={handleSearch}
              className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
            >
              Search
            </button>
          </div>
        </div>

        {/* Filters Panel */}
        <AnimatePresence>
          {showFilters && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mt-4 pt-4 border-t border-gray-200"
            >
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                  <select
                    value={filters.status}
                    onChange={(e) => setFilters({ ...filters, status: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900"
                  >
                    <option value="">All Status</option>
                    <option value="PENDING">Pending</option>
                    <option value="ACTIVE">Active</option>
                    <option value="IN_COLLECTION">In Collection</option>
                    <option value="PAID">Paid</option>
                    <option value="WRITTEN_OFF">Written Off</option>
                    <option value="DISPUTED">Disputed</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Debt Type</label>
                  <select
                    value={filters.debt_type}
                    onChange={(e) => setFilters({ ...filters, debt_type: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900"
                  >
                    <option value="">All Types</option>
                    <option value="MEDICAL">Medical Services</option>
                    <option value="PROCEDURE">Medical Procedure</option>
                    <option value="MEDICATION">Medication</option>
                    <option value="EQUIPMENT">Medical Equipment</option>
                    <option value="CONSULTATION">Consultation</option>
                    <option value="OTHER">Other</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Amount Range</label>
                  <div className="flex space-x-2">
                    <input
                      type="number"
                      value={filters.amount_min}
                      onChange={(e) => setFilters({ ...filters, amount_min: e.target.value })}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      placeholder="Min"
                    />
                    <input
                      type="number"
                      value={filters.amount_max}
                      onChange={(e) => setFilters({ ...filters, amount_max: e.target.value })}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      placeholder="Max"
                    />
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Error Message */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-center space-x-3">
          <AlertCircle className="h-5 w-5 text-red-500" />
          <span className="text-red-700">{error}</span>
        </div>
      )}

      {/* Debts Table */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Patient</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Debt Details</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Amount</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Dates</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {debts.map((debt) => (
                <motion.tr
                  key={debt.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="hover:bg-gray-50"
                >
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                        <span className="text-sm font-medium text-blue-600">
                          {debt.patient_name?.split(' ').map(n => n[0]).join('') || 'N/A'}
                        </span>
                      </div>
                      <div className="ml-4">
                        <div className="text-sm font-medium text-gray-900">
                          {debt.patient_name || 'Unknown Patient'}
                        </div>
                        <div className="text-sm text-gray-500">
                          {getDebtTypeLabel(debt.debt_type)}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="text-sm text-gray-900">
                      <div className="font-medium">{debt.description}</div>
                      {debt.notes && (
                        <div className="text-gray-500 text-xs mt-1">{debt.notes}</div>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm text-gray-900">
                      <div className="font-medium">{formatCurrency(debt.amount)}</div>
                      <div className="text-gray-500 text-xs">
                        Insurance: {formatCurrency(debt.insurance_paid)}
                      </div>
                      <div className="text-red-600 text-xs font-medium">
                        Patient: {formatCurrency(debt.patient_responsible)}
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(debt.status)}`}>
                      {getStatusIcon(debt.status)}
                      <span className="ml-1">{debt.status.replace('_', ' ')}</span>
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    <div>
                      <div>Service: {formatDate(debt.date_of_service)}</div>
                      <div>Due: {formatDate(debt.due_date)}</div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <div className="flex items-center justify-end space-x-2">
                      <button
                        onClick={() => openEditModal(debt)}
                        className="text-blue-600 hover:text-blue-900 p-1"
                        title="Edit Debt"
                      >
                        <Edit className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => handleDeleteDebt(debt.id)}
                        className="text-red-600 hover:text-red-900 p-1"
                        title="Delete Debt"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => openFollowUpModal(debt)}
                        className="text-purple-600 hover:text-purple-900 p-1"
                        title="Schedule Follow-up"
                      >
                        <Phone className="h-4 w-4" />
                      </button>
                    </div>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add/Edit Debt Modal */}
      <AnimatePresence>
        {(showAddModal || editingDebt) && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-white rounded-xl shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto"
            >
              <div className="p-6 border-b border-gray-200">
                <h2 className="text-xl font-semibold text-gray-900">
                  {editingDebt ? 'Edit Debt' : 'Add New Debt'}
                </h2>
              </div>
              <div className="p-6 space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Patient</label>
                    <select
                      value={formData.patient}
                      onChange={(e) => setFormData({ ...formData, patient: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900"
                      required
                    >
                      <option value="">Select Patient</option>
                      {patients.map((patient) => (
                        <option key={patient.id} value={patient.id}>
                          {patient.first_name} {patient.last_name}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Debt Type</label>
                    <select
                      value={formData.debt_type}
                      onChange={(e) => setFormData({ ...formData, debt_type: e.target.value as any })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900"
                    >
                      <option value="MEDICAL">Medical Services</option>
                      <option value="PROCEDURE">Medical Procedure</option>
                      <option value="MEDICATION">Medication</option>
                      <option value="EQUIPMENT">Medical Equipment</option>
                      <option value="CONSULTATION">Consultation</option>
                      <option value="OTHER">Other</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Total Amount</label>
                    <input
                      type="number"
                      step="0.01"
                      value={formData.amount}
                      onChange={(e) => setFormData({ ...formData, amount: parseFloat(e.target.value) || 0 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Insurance Paid</label>
                    <input
                      type="number"
                      step="0.01"
                      value={formData.insurance_paid}
                      onChange={(e) => setFormData({ ...formData, insurance_paid: parseFloat(e.target.value) || 0 })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Date of Service</label>
                    <input
                      type="date"
                      value={formData.date_of_service}
                      onChange={(e) => setFormData({ ...formData, date_of_service: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Due Date</label>
                    <input
                      type="date"
                      value={formData.due_date}
                      onChange={(e) => setFormData({ ...formData, due_date: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                    <select
                      value={formData.status}
                      onChange={(e) => setFormData({ ...formData, status: e.target.value as any })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900"
                    >
                      <option value="PENDING">Pending</option>
                      <option value="ACTIVE">Active</option>
                      <option value="IN_COLLECTION">In Collection</option>
                      <option value="PAID">Paid</option>
                      <option value="WRITTEN_OFF">Written Off</option>
                      <option value="DISPUTED">Disputed</option>
                    </select>
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                    <input
                      type="text"
                      value={formData.description}
                      onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      required
                    />
                  </div>
                  <div className="md:col-span-2">
                    <label className="block text-sm font-medium text-gray-700 mb-1">Notes</label>
                    <textarea
                      value={formData.notes}
                      onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                      rows={3}
                    />
                  </div>
                </div>
              </div>
              <div className="p-6 border-t border-gray-200 flex justify-end space-x-3">
                <button
                  onClick={() => {
                    setShowAddModal(false);
                    setEditingDebt(null);
                    resetForm();
                  }}
                  className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors"
                >
                  Cancel
                </button>
                <button
                  onClick={editingDebt ? handleEditDebt : handleAddDebt}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  {editingDebt ? 'Update Debt' : 'Add Debt'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {showFollowUpModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4 p-6">
            <h2 className="text-lg font-semibold mb-4 text-gray-900">Schedule Follow-up</h2>
            <div className="mb-4">
              <label className="block text-sm font-medium mb-1 text-gray-900">Type</label>
              <select
                value={followUpType}
                onChange={e => setFollowUpType(e.target.value as any)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 bg-white"
              >
                <option value="PHONE">Phone</option>
                <option value="EMAIL">Email</option>
                <option value="LETTER">Letter</option>
                <option value="IN_PERSON">In Person</option>
                <option value="PAYMENT_PLAN">Payment Plan</option>
                <option value="INSURANCE_FOLLOW_UP">Insurance Follow-up</option>
              </select>
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium mb-1 text-gray-900">Scheduled Date</label>
              <input
                type="date"
                value={scheduledDate}
                onChange={e => setScheduledDate(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 bg-white"
              />
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium mb-1 text-gray-900">Notes</label>
              <textarea
                value={followUpNotes}
                onChange={e => setFollowUpNotes(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 bg-white"
              />
            </div>
            <div className="flex justify-end space-x-2">
              <button
                onClick={() => setShowFollowUpModal(false)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={handleScheduleFollowUp}
                className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700"
                disabled={!scheduledDate}
              >
                Schedule
              </button>
            </div>
          </div>
        </div>
      )}
      {followUpSuccess && (
        <div className="fixed top-4 right-4 bg-green-500 text-white px-4 py-2 rounded shadow-lg z-50">{followUpSuccess}</div>
      )}
    </div>
  );
};

export default Debts; 