import React, { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { accountsAPI } from '../../api/client';
import { FiX } from 'react-icons/fi';
import './Accounts.css';

function AddAccountModal({ onClose, onSuccess }) {
  const [accountName, setAccountName] = useState('');
  const [selectedBroker, setSelectedBroker] = useState('');
  const [credentials, setCredentials] = useState({});
  const [error, setError] = useState('');

  const { data: supportedBrokers } = useQuery({
    queryKey: ['supported-brokers'],
    queryFn: accountsAPI.getSupportedBrokers,
  });

  const createMutation = useMutation({
    mutationFn: accountsAPI.createAccount,
    onSuccess: () => {
      onSuccess();
    },
    onError: (err) => {
      setError(err.response?.data?.detail || 'Failed to create account');
    },
  });

  const getCredentialFields = (broker) => {
    const fields = {
      robinhood: [
        { name: 'username', label: 'Username', type: 'text', required: true },
        { name: 'password', label: 'Password', type: 'password', required: true },
        { name: 'mfa_code', label: 'MFA Code (if enabled)', type: 'text', required: false },
      ],
      etrade: [
        { name: 'consumer_key', label: 'Consumer Key', type: 'text', required: true },
        { name: 'consumer_secret', label: 'Consumer Secret', type: 'password', required: true },
        { name: 'sandbox_mode', label: 'Sandbox Mode', type: 'checkbox', required: false },
      ],
      moomoo: [
        { name: 'api_key', label: 'API Key', type: 'text', required: true },
        { name: 'api_secret', label: 'API Secret', type: 'password', required: true },
      ],
      vanguard: [
        { name: 'username', label: 'Username', type: 'text', required: true },
        { name: 'password', label: 'Password', type: 'password', required: true },
      ],
    };

    return fields[broker] || [];
  };

  const handleCredentialChange = (fieldName, value) => {
    setCredentials((prev) => ({
      ...prev,
      [fieldName]: value,
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setError('');

    if (!accountName || !selectedBroker) {
      setError('Please fill in all required fields');
      return;
    }

    createMutation.mutate({
      account_name: accountName,
      broker: selectedBroker,
      credentials: credentials,
    });
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add Brokerage Account</h2>
          <button className="icon-button" onClick={onClose}>
            <FiX size={24} />
          </button>
        </div>

        {error && (
          <div className="error-message">{error}</div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="accountName">Account Name *</label>
            <input
              type="text"
              id="accountName"
              value={accountName}
              onChange={(e) => setAccountName(e.target.value)}
              placeholder="e.g., My Robinhood Account"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="broker">Broker *</label>
            <select
              id="broker"
              value={selectedBroker}
              onChange={(e) => {
                setSelectedBroker(e.target.value);
                setCredentials({});
              }}
              required
            >
              <option value="">Select a broker...</option>
              {supportedBrokers?.map((broker) => (
                <option key={broker} value={broker}>
                  {broker.charAt(0).toUpperCase() + broker.slice(1)}
                </option>
              ))}
            </select>
          </div>

          {selectedBroker && (
            <>
              <div className="form-divider">
                <span>Credentials</span>
              </div>

              {getCredentialFields(selectedBroker).map((field) => (
                <div key={field.name} className="form-group">
                  <label htmlFor={field.name}>
                    {field.label}
                    {field.required && ' *'}
                  </label>
                  {field.type === 'checkbox' ? (
                    <input
                      type="checkbox"
                      id={field.name}
                      checked={credentials[field.name] || false}
                      onChange={(e) => handleCredentialChange(field.name, e.target.checked)}
                    />
                  ) : (
                    <input
                      type={field.type}
                      id={field.name}
                      value={credentials[field.name] || ''}
                      onChange={(e) => handleCredentialChange(field.name, e.target.value)}
                      required={field.required}
                    />
                  )}
                </div>
              ))}

              <div className="info-message">
                Your credentials are encrypted and stored securely. They will only be used to sync your account data.
              </div>
            </>
          )}

          <div className="modal-actions">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
              disabled={createMutation.isLoading}
            >
              {createMutation.isLoading ? 'Adding...' : 'Add Account'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default AddAccountModal;
