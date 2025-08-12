import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Phone, Edit, Trash2, Eye, Plus } from 'lucide-react';
import { apiService, FollowUp } from '../../services/api';

const FollowUps: React.FC = () => {
  const [followUps, setFollowUps] = useState<FollowUp[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showEditModal, setShowEditModal] = useState(false);
  const [editingFollowUp, setEditingFollowUp] = useState<FollowUp | null>(null);
  const [editForm, setEditForm] = useState<Partial<FollowUp>>({});
  const [successMsg, setSuccessMsg] = useState('');

  useEffect(() => {
    loadFollowUps();
  }, []);

  const loadFollowUps = async () => {
    try {
      setLoading(true);
      const response = await apiService.getFollowUps();
      setFollowUps(response.results || []);
      setError(null);
    } catch (err) {
      setError('Failed to load follow-ups');
    } finally {
      setLoading(false);
    }
  };

  const openEditModal = (followUp: FollowUp) => {
    setEditingFollowUp(followUp);
    setEditForm({
      follow_up_type: followUp.follow_up_type,
      scheduled_date: followUp.scheduled_date,
      notes: followUp.notes,
      status: followUp.status,
    });
    setShowEditModal(true);
  };

  const handleEditFollowUp = async () => {
    if (!editingFollowUp) return;
    try {
      await apiService.updateFollowUp(editingFollowUp.id, {
        ...editForm,
        debt: editingFollowUp.debt, // Always include debt field
      });
      setShowEditModal(false);
      setEditingFollowUp(null);
      setSuccessMsg('Follow-up updated successfully!');
      loadFollowUps();
      setTimeout(() => setSuccessMsg(''), 3000);
    } catch (err) {
      setSuccessMsg('Failed to update follow-up.');
      setTimeout(() => setSuccessMsg(''), 3000);
    }
  };

  const handleDeleteFollowUp = async (id: string) => {
    if (!window.confirm('Are you sure you want to delete this follow-up?')) return;
    try {
      await apiService.deleteFollowUp(id);
      setSuccessMsg('Follow-up deleted successfully!');
      loadFollowUps();
      setTimeout(() => setSuccessMsg(''), 3000);
    } catch (err) {
      setSuccessMsg('Failed to delete follow-up.');
      setTimeout(() => setSuccessMsg(''), 3000);
    }
  };

  // Calculate summary stats from followUps
  const totalFollowUps = followUps.length;
  const completedFollowUps = followUps.filter(fu => fu.status === 'COMPLETED').length;
  const pendingFollowUps = followUps.filter(fu => fu.status === 'SCHEDULED' || fu.status === 'CALLBACK' || fu.status === 'RESCHEDULED').length;
  const overdueFollowUps = followUps.filter(fu => {
    if (fu.status !== 'COMPLETED' && fu.scheduled_date) {
      const today = new Date();
      const scheduled = new Date(fu.scheduled_date);
      return scheduled < today;
    }
    return false;
  }).length;

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center mb-4">
        <h1 className="text-3xl font-bold text-gray-900">Follow-ups</h1>
      </div>
      {successMsg && (
        <div className="bg-green-500 text-white px-4 py-2 rounded shadow mb-4">{successMsg}</div>
      )}
      {error && (
        <div className="bg-red-500 text-white px-4 py-2 rounded shadow mb-4">{error}</div>
      )}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      ) : (
        <div className="overflow-x-auto bg-white rounded-xl shadow border border-gray-200">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">Patient</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">Type</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">Scheduled Date</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">Notes</th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-700 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {followUps.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-8 text-gray-500">No follow-ups found.</td>
                </tr>
              ) : (
                followUps.map((fu, idx) => (
                  <tr key={fu.id} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-900 text-base">{fu.patient_name || '-'}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-900 text-base">{fu.follow_up_type.replace('_', ' ')}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-900 text-base">{fu.scheduled_date}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-900 text-base">{fu.status}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-900 text-base">{fu.notes}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex items-center justify-end space-x-2">
                        <button
                          onClick={() => openEditModal(fu)}
                          className="text-blue-600 hover:text-blue-900 p-1"
                          title="Edit"
                        >
                          <Edit className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => handleDeleteFollowUp(fu.id)}
                          className="text-red-600 hover:text-red-900 p-1"
                          title="Delete"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => alert(JSON.stringify(fu, null, 2))}
                          className="text-gray-600 hover:text-gray-900 p-1"
                          title="View Details"
                        >
                          <Eye className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
      {/* Summary Cards */}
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
              <Phone className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Follow-ups</p>
              <p className="text-2xl font-bold text-gray-900">{totalFollowUps}</p>
            </div>
          </div>
        </motion.div>
        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-green-500 to-green-600">
              <Edit className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Completed</p>
              <p className="text-2xl font-bold text-gray-900">{completedFollowUps}</p>
            </div>
          </div>
        </motion.div>
        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-yellow-500 to-yellow-600">
              <Eye className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Pending</p>
              <p className="text-2xl font-bold text-gray-900">{pendingFollowUps}</p>
            </div>
          </div>
        </motion.div>
        <motion.div
          whileHover={{ scale: 1.02, y: -5 }}
          className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
        >
          <div className="flex items-center">
            <div className="p-3 rounded-xl bg-gradient-to-r from-red-500 to-red-600">
              <Trash2 className="h-6 w-6 text-white" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Overdue</p>
              <p className="text-2xl font-bold text-gray-900">{overdueFollowUps}</p>
            </div>
          </div>
        </motion.div>
      </motion.div>
      {/* Placeholder Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="bg-white rounded-2xl p-6 shadow-lg border border-gray-100"
      >
        <div className="text-center py-6">
          <Phone className="h-16 w-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Follow-up Management</h3>
          <p className="text-gray-600">Below is a list of all scheduled follow-ups. Use the actions to manage them.</p>
        </div>
      </motion.div>
      <AnimatePresence>
        {showEditModal && editingFollowUp && (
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
              className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4 p-6"
            >
              <h2 className="text-lg font-semibold mb-4 text-gray-900">Edit Follow-up</h2>
              <div className="mb-4">
                <label className="block text-sm font-medium mb-1 text-gray-900">Type</label>
                <select
                  value={editForm.follow_up_type}
                  onChange={e => setEditForm({ ...editForm, follow_up_type: e.target.value as any })}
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
                  value={editForm.scheduled_date}
                  onChange={e => setEditForm({ ...editForm, scheduled_date: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 bg-white"
                />
              </div>
              <div className="mb-4">
                <label className="block text-sm font-medium mb-1 text-gray-900">Notes</label>
                <textarea
                  value={editForm.notes}
                  onChange={e => setEditForm({ ...editForm, notes: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 bg-white"
                />
              </div>
              <div className="mb-4">
                <label className="block text-sm font-medium mb-1 text-gray-900">Status</label>
                <select
                  value={editForm.status}
                  onChange={e => setEditForm({ ...editForm, status: e.target.value as any })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 bg-white"
                >
                  <option value="SCHEDULED">Scheduled</option>
                  <option value="COMPLETED">Completed</option>
                  <option value="NO_ANSWER">No Answer</option>
                  <option value="CALLBACK">Callback</option>
                  <option value="RESCHEDULED">Rescheduled</option>
                </select>
              </div>
              <div className="flex justify-end space-x-2">
                <button
                  onClick={() => setShowEditModal(false)}
                  className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  onClick={handleEditFollowUp}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Update
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default FollowUps; 