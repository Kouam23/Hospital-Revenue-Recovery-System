import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Shield, 
  Plus, 
  Search, 
  Filter, 
  CheckCircle, 
  XCircle, 
  Clock, 
  AlertTriangle,
  FileText,
  Download,
  Eye,
  Edit,
  Trash2
} from 'lucide-react';
import toast from 'react-hot-toast';
import { apiService, Patient, Coverage as CoverageType } from '../../services/api';

const Coverage: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('all');
  const [addModalOpen, setAddModalOpen] = useState(false);
  const [modalType, setModalType] = useState<'add' | 'edit' | 'view' | null>(null);
  const [selectedCoverage, setSelectedCoverage] = useState<CoverageType | null>(null);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [coverages, setCoverages] = useState<CoverageType[]>([]);
  const [form, setForm] = useState<{
    patient: string;
    coverage_type: CoverageType['coverage_type'];
    provider_name: string;
    policy_number: string;
    group_number: string;
    effective_date: string;
    expiration_date: string;
    status: CoverageType['status'];
    deductible: string;
    copay: string;
    coinsurance: string;
    max_benefit: string;
    notes: string;
  }>({
    patient: '',
    coverage_type: 'HEALTH',
    provider_name: '',
    policy_number: '',
    group_number: '',
    effective_date: '',
    expiration_date: '',
    status: 'ACTIVE',
    deductible: '',
    copay: '',
    coinsurance: '',
    max_benefit: '',
    notes: '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);

  const formatCurrency = (amount: number | string | undefined) => {
    if (!amount || isNaN(Number(amount))) return '0 FCFA';
    return new Intl.NumberFormat('fr-CM', {
      style: 'currency',
      currency: 'XAF',
      currencyDisplay: 'symbol',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(Number(amount)) + ' FCFA';
  };

  const fetchCoverages = async () => {
    try {
      const res = await apiService.getCoverages();
      setCoverages(res.results || []);
    } catch {
      setCoverages([]);
    }
  };

  useEffect(() => {
    fetchCoverages();
  }, []);

  // Fetch patients for dropdown
  useEffect(() => {
    apiService.getPatients().then(res => setPatients(res.results || [])).catch(() => setPatients([]));
  }, [addModalOpen]);

  // After adding coverage, refresh list
  const handleAddCoverage = async (e: React.FormEvent) => {
    e.preventDefault();
    // Validate required fields
    if (!form.patient || !form.coverage_type || !form.provider_name || !form.policy_number || !form.effective_date || !form.expiration_date || !form.status || !form.deductible || !form.copay || !form.coinsurance) {
      toast.error('Please fill all required fields.');
      return;
    }
    setIsSubmitting(true);
    try {
      await apiService.createCoverage({
        ...form,
        coverage_type: form.coverage_type as CoverageType['coverage_type'],
        status: form.status as CoverageType['status'],
        deductible: parseFloat(form.deductible),
        copay: parseFloat(form.copay),
        coinsurance: parseFloat(form.coinsurance),
        max_benefit: form.max_benefit ? parseFloat(form.max_benefit) : undefined,
      });
      toast.success('Coverage added successfully!');
      setAddModalOpen(false);
      setForm({
        patient: '',
        coverage_type: 'HEALTH',
        provider_name: '',
        policy_number: '',
        group_number: '',
        effective_date: '',
        expiration_date: '',
        status: 'ACTIVE',
        deductible: '',
        copay: '',
        coinsurance: '',
        max_benefit: '',
        notes: '',
      });
      await fetchCoverages();
    } catch (err: any) {
      toast.error('Failed to add coverage.');
    } finally {
      setIsSubmitting(false);
    }
  };

  // Optionally, refresh coverages when modal closes
  useEffect(() => {
    if (!addModalOpen) fetchCoverages();
  }, [addModalOpen]);

  // After useEffect for fetching patients, add:
  useEffect(() => {
    if (modalType === 'add' && form.patient) {
      const selectedPatient = patients.find(p => p.id === form.patient);
      if (selectedPatient) {
        setForm(f => ({
          ...f,
          provider_name: selectedPatient.insurance_provider || '',
          policy_number: selectedPatient.insurance_policy_number || '',
        }));
      }
    }
    // Do not auto-fill on edit or if no patient selected
    // eslint-disable-next-line
  }, [form.patient, modalType]);

  // Open Add
  const openAddModal = () => {
    setForm({
      patient: '',
      coverage_type: 'HEALTH',
      provider_name: '',
      policy_number: '',
      group_number: '',
      effective_date: '',
      expiration_date: '',
      status: 'ACTIVE',
      deductible: '',
      copay: '',
      coinsurance: '',
      max_benefit: '',
      notes: '',
    });
    setModalType('add');
    setAddModalOpen(true);
    setSelectedCoverage(null);
  };

  // Open Edit
  const openEditModal = (coverage: CoverageType) => {
    setForm({
      patient: coverage.patient,
      coverage_type: coverage.coverage_type,
      provider_name: coverage.provider_name,
      policy_number: coverage.policy_number,
      group_number: coverage.group_number || '',
      effective_date: coverage.effective_date,
      expiration_date: coverage.expiration_date,
      status: coverage.status,
      deductible: String(coverage.deductible),
      copay: String(coverage.copay),
      coinsurance: String(coverage.coinsurance),
      max_benefit: coverage.max_benefit ? String(coverage.max_benefit) : '',
      notes: coverage.notes || '',
    });
    setSelectedCoverage(coverage);
    setModalType('edit');
    setAddModalOpen(true);
  };

  // Open View
  const openViewModal = (coverage: CoverageType) => {
    setSelectedCoverage(coverage);
    setModalType('view');
    setAddModalOpen(true);
  };

  // Delete
  const handleDeleteCoverage = async (coverage: CoverageType) => {
    if (!window.confirm('Are you sure you want to delete this coverage?')) return;
    try {
      await apiService.deleteCoverage(coverage.id);
      toast.success('Coverage deleted successfully!');
      await fetchCoverages();
    } catch {
      toast.error('Failed to delete coverage.');
    }
  };

  // Add/Edit Coverage handler
  const handleAddEditCoverage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.patient || !form.coverage_type || !form.provider_name || !form.policy_number || !form.effective_date || !form.expiration_date || !form.status || !form.deductible || !form.copay || !form.coinsurance) {
      toast.error('Please fill all required fields.');
      return;
    }
    setIsSubmitting(true);
    try {
      if (modalType === 'add') {
        await apiService.createCoverage({
          ...form,
          coverage_type: form.coverage_type as CoverageType['coverage_type'],
          status: form.status as CoverageType['status'],
          deductible: parseFloat(form.deductible),
          copay: parseFloat(form.copay),
          coinsurance: parseFloat(form.coinsurance),
          max_benefit: form.max_benefit ? parseFloat(form.max_benefit) : undefined,
        });
        toast.success('Coverage added successfully!');
      } else if (modalType === 'edit' && selectedCoverage) {
        await apiService.updateCoverage(selectedCoverage.id, {
          ...form,
          coverage_type: form.coverage_type as CoverageType['coverage_type'],
          status: form.status as CoverageType['status'],
          deductible: parseFloat(form.deductible),
          copay: parseFloat(form.copay),
          coinsurance: parseFloat(form.coinsurance),
          max_benefit: form.max_benefit ? parseFloat(form.max_benefit) : undefined,
        });
        toast.success('Coverage updated successfully!');
      }
      setAddModalOpen(false);
      setModalType(null);
      setSelectedCoverage(null);
      setForm({
        patient: '',
        coverage_type: 'HEALTH',
        provider_name: '',
        policy_number: '',
        group_number: '',
        effective_date: '',
        expiration_date: '',
        status: 'ACTIVE',
        deductible: '',
        copay: '',
        coinsurance: '',
        max_benefit: '',
        notes: '',
      });
      await fetchCoverages();
    } catch (err: any) {
      toast.error('Failed to save coverage.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const filteredCoverages = coverages.filter(coverage => {
    const matchesSearch = (coverage.patient_name?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
                         (coverage.provider_name?.toLowerCase() || '').includes(searchTerm.toLowerCase()) ||
                         (coverage.policy_number || '').includes(searchTerm);
    const matchesFilter = selectedFilter === 'all' || (coverage.status && coverage.status.toLowerCase() === selectedFilter);
    return matchesSearch && matchesFilter;
  });

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'ACTIVE': return 'bg-green-100 text-green-800';
      case 'PENDING': return 'bg-yellow-100 text-yellow-800';
      case 'EXPIRED': return 'bg-red-100 text-red-800';
      case 'INACTIVE': return 'bg-gray-200 text-gray-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'ACTIVE': return <CheckCircle className="h-4 w-4" />;
      case 'PENDING': return <Clock className="h-4 w-4" />;
      case 'EXPIRED': return <XCircle className="h-4 w-4" />;
      case 'INACTIVE': return <AlertTriangle className="h-4 w-4" />;
      default: return <AlertTriangle className="h-4 w-4" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex flex-col sm:flex-row sm:items-center sm:justify-between"
      >
        <div>
          <h1 className="text-3xl font-bold text-gray-900 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            Coverage Management
          </h1>
          <p className="mt-2 text-gray-600">
            Manage insurance coverage verification and documentation
          </p>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="mt-4 sm:mt-0 inline-flex items-center px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-medium rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 shadow-lg hover:shadow-xl"
          onClick={openAddModal}
        >
          <Plus className="w-5 h-5 mr-2" />
          Add Coverage
        </motion.button>
      </motion.div>

      {/* Add/Edit/View Coverage Modal */}
      {addModalOpen && modalType !== 'view' && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-40"
        >
          <motion.div
            initial={{ scale: 0.95, y: 40 }}
            animate={{ scale: 1, y: 0 }}
            exit={{ scale: 0.95, y: 40 }}
            transition={{ duration: 0.2 }}
            className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-lg relative"
          >
            <button
              className="absolute top-4 right-4 text-gray-400 hover:text-gray-700"
              onClick={() => { setAddModalOpen(false); setModalType(null); setSelectedCoverage(null); }}
              disabled={isSubmitting}
            >
              <XCircle className="w-5 h-5" />
            </button>
            <h2 className="text-2xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              {modalType === 'add' ? 'Add Coverage' : 'Edit Coverage'}
            </h2>
            <form onSubmit={handleAddEditCoverage} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-900">Patient <span className="text-red-500">*</span></label>
                <select
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                  value={form.patient}
                  onChange={e => setForm(f => ({ ...f, patient: e.target.value }))}
                  required
                >
                  <option value="">Select patient</option>
                  {patients.map((p: Patient) => (
                    <option key={p.id} value={p.id}>{p.full_name || `${p.first_name} ${p.last_name}`}</option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-900">Coverage Type <span className="text-red-500">*</span></label>
                  <select
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.coverage_type}
                    onChange={e => setForm(f => ({ ...f, coverage_type: e.target.value as CoverageType['coverage_type'] }))}
                    required
                  >
                    <option value="HEALTH">Health Insurance</option>
                    <option value="AUTO">Auto Insurance</option>
                    <option value="WORKERS_COMP">Workers Compensation</option>
                    <option value="LIABILITY">Liability Insurance</option>
                    <option value="OTHER">Other</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-900">Status <span className="text-red-500">*</span></label>
                  <select
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.status}
                    onChange={e => setForm(f => ({ ...f, status: e.target.value as CoverageType['status'] }))}
                    required
                  >
                    <option value="ACTIVE">Active</option>
                    <option value="INACTIVE">Inactive</option>
                    <option value="PENDING">Pending</option>
                    <option value="EXPIRED">Expired</option>
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-900">Provider Name <span className="text-red-500">*</span></label>
                  <input
                    type="text"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.provider_name}
                    onChange={e => setForm(f => ({ ...f, provider_name: e.target.value }))}
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-900">Policy Number <span className="text-red-500">*</span></label>
                  <input
                    type="text"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.policy_number}
                    onChange={e => setForm(f => ({ ...f, policy_number: e.target.value }))}
                    required
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-900">Group Number</label>
                  <input
                    type="text"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.group_number}
                    onChange={e => setForm(f => ({ ...f, group_number: e.target.value }))}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-900">Max Benefit</label>
                  <input
                    type="number"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.max_benefit}
                    onChange={e => setForm(f => ({ ...f, max_benefit: e.target.value }))}
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-900">Deductible <span className="text-red-500">*</span></label>
                  <input
                    type="number"
                    step="0.01"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.deductible}
                    onChange={e => setForm(f => ({ ...f, deductible: e.target.value }))}
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-900">Copay <span className="text-red-500">*</span></label>
                  <input
                    type="number"
                    step="0.01"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.copay}
                    onChange={e => setForm(f => ({ ...f, copay: e.target.value }))}
                    required
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-900">Coinsurance (%) <span className="text-red-500">*</span></label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="100"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.coinsurance}
                    onChange={e => setForm(f => ({ ...f, coinsurance: e.target.value }))}
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-900">Effective Date <span className="text-red-500">*</span></label>
                  <input
                    type="date"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.effective_date}
                    onChange={e => setForm(f => ({ ...f, effective_date: e.target.value }))}
                    required
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-900">Expiration Date <span className="text-red-500">*</span></label>
                  <input
                    type="date"
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.expiration_date}
                    onChange={e => setForm(f => ({ ...f, expiration_date: e.target.value }))}
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-900">Notes</label>
                  <textarea
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                    value={form.notes}
                    onChange={e => setForm(f => ({ ...f, notes: e.target.value }))}
                  />
                </div>
              </div>
              <div className="flex justify-end">
                <button
                  type="submit"
                  className="inline-flex items-center px-6 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-medium rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 shadow-lg hover:shadow-xl disabled:opacity-60"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? (modalType === 'add' ? 'Adding...' : 'Saving...') : (modalType === 'add' ? 'Add Coverage' : 'Save Changes')}
                </button>
              </div>
            </form>
          </motion.div>
        </motion.div>
      )}
      {/* View Details Modal */}
      {addModalOpen && modalType === 'view' && selectedCoverage && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-40"
        >
          <motion.div
            initial={{ scale: 0.95, y: 40 }}
            animate={{ scale: 1, y: 0 }}
            exit={{ scale: 0.95, y: 40 }}
            transition={{ duration: 0.2 }}
            className="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-lg relative"
          >
            <button
              className="absolute top-4 right-4 text-gray-400 hover:text-gray-700"
              onClick={() => { setAddModalOpen(false); setModalType(null); setSelectedCoverage(null); }}
            >
              <XCircle className="w-5 h-5" />
            </button>
            <h2 className="text-2xl font-bold mb-4 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">Coverage Details</h2>
            <div className="space-y-2">
              <div><span className="font-semibold">Patient:</span> {selectedCoverage.patient_name}</div>
              <div><span className="font-semibold">Coverage Type:</span> {selectedCoverage.coverage_type}</div>
              <div><span className="font-semibold">Provider Name:</span> {selectedCoverage.provider_name}</div>
              <div><span className="font-semibold">Policy Number:</span> {selectedCoverage.policy_number}</div>
              <div><span className="font-semibold">Group Number:</span> {selectedCoverage.group_number || 'N/A'}</div>
              <div><span className="font-semibold">Effective Date:</span> {selectedCoverage.effective_date}</div>
              <div><span className="font-semibold">Expiration Date:</span> {selectedCoverage.expiration_date}</div>
              <div><span className="font-semibold">Status:</span> {selectedCoverage.status}</div>
              <div><span className="font-semibold">Deductible:</span> {formatCurrency(selectedCoverage.deductible)}</div>
              <div><span className="font-semibold">Copay:</span> {formatCurrency(selectedCoverage.copay)}</div>
              <div><span className="font-semibold">Coinsurance:</span> {selectedCoverage.coinsurance}%</div>
              <div><span className="font-semibold">Max Benefit:</span> {formatCurrency(selectedCoverage.max_benefit)}</div>
              <div><span className="font-semibold">Notes:</span> {selectedCoverage.notes || 'N/A'}</div>
            </div>
          </motion.div>
        </motion.div>
      )}

      {/* Stats Cards */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-4 gap-6"
      >
        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-blue-500 to-blue-600">
              <Shield className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Coverage</p>
              <p className="text-2xl font-bold text-gray-900">{coverages.length}</p>
            </div>
          </div>
        </motion.div>

        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-green-500 to-green-600">
              <CheckCircle className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Verified</p>
              <p className="text-2xl font-bold text-gray-900">
                {coverages.filter(c => c.status === 'ACTIVE').length}
              </p>
            </div>
          </div>
        </motion.div>

        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-yellow-500 to-yellow-600">
              <Clock className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Pending</p>
              <p className="text-2xl font-bold text-gray-900">
                {coverages.filter(c => c.status === 'PENDING').length}
              </p>
            </div>
          </div>
        </motion.div>

        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-red-500 to-red-600">
              <XCircle className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Expired</p>
              <p className="text-2xl font-bold text-gray-900">
                {coverages.filter(c => c.status === 'EXPIRED').length}
              </p>
            </div>
          </div>
        </motion.div>
      </motion.div>

      {/* Search and Filters */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
      >
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search coverage..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-10 pr-4 py-2 w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
            />
          </div>
          <div className="flex items-center space-x-4">
            <select
              value={selectedFilter}
              onChange={(e) => setSelectedFilter(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
            >
              <option value="all">All Status</option>
              <option value="verified">Verified</option>
              <option value="pending">Pending</option>
              <option value="expired">Expired</option>
            </select>
            <button className="p-2 border border-gray-300 rounded-lg hover:bg-gray-50">
              <Filter className="h-4 w-4 text-gray-600" />
            </button>
          </div>
        </div>
      </motion.div>

      {/* Coverage Cards */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="grid grid-cols-1 lg:grid-cols-2 gap-6"
      >
        {filteredCoverages.map((coverage, index) => (
          <motion.div
            key={coverage.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            whileHover={{ scale: 1.02, y: -5 }}
            className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100 hover:shadow-xl transition-all duration-300"
          >
            <div className="flex items-start justify-between mb-4">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">{coverage.patient_name || 'N/A'}</h3>
                <p className="text-sm text-gray-600">{coverage.provider_name || 'N/A'}</p>
                <p className="text-xs text-gray-500">Policy: {coverage.policy_number || 'N/A'}</p>
              </div>
              <div className={`flex items-center space-x-2 px-3 py-1 rounded-full ${getStatusColor(coverage.status || '')}`}>
                {getStatusIcon(coverage.status || '')}
                <span className="text-xs font-medium capitalize">{coverage.status || 'N/A'}</span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-xs text-gray-500">Deductible</p>
                <p className="text-sm font-semibold text-gray-900">{formatCurrency(coverage.deductible)}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Copay</p>
                <p className="text-sm font-semibold text-gray-900">{formatCurrency(coverage.copay)}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Coinsurance</p>
                <p className="text-sm font-semibold text-gray-900">{coverage.coinsurance}%</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Effective Date</p>
                <p className="text-sm font-semibold text-gray-900">{coverage.effective_date || 'N/A'}</p>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <button className="p-1 text-gray-400 hover:text-blue-600 transition-colors" onClick={() => openViewModal(coverage)}>
                  <Eye className="h-4 w-4" />
                </button>
                <button className="p-1 text-gray-400 hover:text-green-600 transition-colors" onClick={() => openEditModal(coverage)}>
                  <Edit className="h-4 w-4" />
                </button>
                <button className="p-1 text-gray-400 hover:text-red-600 transition-colors" onClick={() => handleDeleteCoverage(coverage)}>
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          </motion.div>
        ))}
      </motion.div>
    </div>
  );
};

export default Coverage; 