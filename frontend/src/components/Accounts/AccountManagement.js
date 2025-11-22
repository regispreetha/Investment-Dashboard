import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { accountsAPI } from '../../api/client';
import { FiPlus, FiRefreshCw, FiTrash2, FiCheck, FiAlertCircle } from 'react-icons/fi';
import AddAccountModal from './AddAccountModal';
import './Accounts.css';

function AccountManagement() {
  const [showAddModal, setShowAddModal] = useState(false);
  const queryClient = useQueryClient();

  const { data: accounts, isLoading } = useQuery({
    queryKey: ['accounts'],
    queryFn: accountsAPI.getAccounts,
  });

  const syncMutation = useMutation({
    mutationFn: accountsAPI.syncAccount,
    onSuccess: () => {
      queryClient.invalidateQueries(['accounts']);
      queryClient.invalidateQueries(['portfolio-overview']);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: accountsAPI.deleteAccount,
    onSuccess: () => {
      queryClient.invalidateQueries(['accounts']);
      queryClient.invalidateQueries(['portfolio-overview']);
    },
  });

  const handleSync = (accountId) => {
    syncMutation.mutate(accountId);
  };

  const handleDelete = (accountId, accountName) => {
    if (window.confirm(`Are you sure you want to delete the account "${accountName}"?`)) {
      deleteMutation.mutate(accountId);
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      success: { icon: FiCheck, class: 'success', text: 'Synced' },
      error: { icon: FiAlertCircle, class: 'error', text: 'Error' },
      syncing: { icon: FiRefreshCw, class: 'syncing', text: 'Syncing...' },
      pending: { icon: FiRefreshCw, class: 'pending', text: 'Pending' },
    };

    const config = statusConfig[status] || statusConfig.pending;
    const Icon = config.icon;

    return (
      <span className={`status-badge ${config.class}`}>
        <Icon size={14} />
        {config.text}
      </span>
    );
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Never';
    return new Date(dateString).toLocaleString();
  };

  if (isLoading) {
    return <div className="loading">Loading accounts...</div>;
  }

  return (
    <div className="accounts-page">
      <div className="page-header">
        <div>
          <h2>Account Management</h2>
          <p className="page-description">Manage your brokerage account connections</p>
        </div>
        <button className="btn-primary" onClick={() => setShowAddModal(true)}>
          <FiPlus size={20} />
          Add Account
        </button>
      </div>

      {accounts && accounts.length > 0 ? (
        <div className="accounts-list">
          {accounts.map((account) => (
            <div key={account.id} className="account-item">
              <div className="account-item-header">
                <div className="account-item-info">
                  <h3>{account.account_name}</h3>
                  <span className="broker-badge">{account.broker}</span>
                  {getStatusBadge(account.sync_status)}
                </div>

                <div className="account-item-actions">
                  <button
                    className="icon-button"
                    onClick={() => handleSync(account.id)}
                    disabled={syncMutation.isLoading}
                    title="Sync account"
                  >
                    <FiRefreshCw
                      size={18}
                      className={syncMutation.isLoading ? 'spinning' : ''}
                    />
                  </button>
                  <button
                    className="icon-button danger"
                    onClick={() => handleDelete(account.id, account.account_name)}
                    disabled={deleteMutation.isLoading}
                    title="Delete account"
                  >
                    <FiTrash2 size={18} />
                  </button>
                </div>
              </div>

              <div className="account-item-details">
                {account.account_number && (
                  <div className="detail-row">
                    <span className="detail-label">Account Number:</span>
                    <span className="detail-value">{account.account_number}</span>
                  </div>
                )}

                <div className="detail-row">
                  <span className="detail-label">Last Synced:</span>
                  <span className="detail-value">{formatDate(account.last_synced)}</span>
                </div>

                <div className="detail-row">
                  <span className="detail-label">Created:</span>
                  <span className="detail-value">{formatDate(account.created_at)}</span>
                </div>

                {account.sync_error && (
                  <div className="error-message-small">
                    <FiAlertCircle size={16} />
                    {account.sync_error}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <p>No accounts configured yet</p>
          <button className="btn-primary" onClick={() => setShowAddModal(true)}>
            <FiPlus size={20} />
            Add Your First Account
          </button>
        </div>
      )}

      {showAddModal && (
        <AddAccountModal
          onClose={() => setShowAddModal(false)}
          onSuccess={() => {
            setShowAddModal(false);
            queryClient.invalidateQueries(['accounts']);
          }}
        />
      )}
    </div>
  );
}

export default AccountManagement;
