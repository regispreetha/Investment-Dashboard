import React from 'react';
import './Dashboard.css';

function AccountsOverview({ accounts }) {
  if (!accounts || accounts.length === 0) {
    return <div className="no-data">No accounts configured</div>;
  }

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(value || 0);
  };

  const formatPercent = (value) => {
    const sign = value >= 0 ? '+' : '';
    return `${sign}${value?.toFixed(2)}%`;
  };

  const getBrokerLogo = (broker) => {
    // You can add broker logos here
    return broker.charAt(0).toUpperCase() + broker.slice(1);
  };

  return (
    <div className="accounts-grid">
      {accounts.map((account) => (
        <div key={account.account_id} className="account-card">
          <div className="account-header">
            <div className="broker-logo">
              {getBrokerLogo(account.broker)}
            </div>
            <div className="account-info">
              <h4>{account.account_name}</h4>
              <span className="broker-name">{account.broker}</span>
            </div>
          </div>

          <div className="account-value">
            <span className="label">Total Value</span>
            <span className="value">{formatCurrency(account.total_value)}</span>
          </div>

          <div className="account-stats">
            <div className="stat">
              <span className="label">Invested</span>
              <span className="value">{formatCurrency(account.invested)}</span>
            </div>
            <div className="stat">
              <span className="label">Gain/Loss</span>
              <span className={`value ${account.gain_loss >= 0 ? 'positive' : 'negative'}`}>
                {formatCurrency(account.gain_loss)}
              </span>
            </div>
          </div>

          <div className="account-performance">
            <span className={account.gain_loss_percent >= 0 ? 'positive' : 'negative'}>
              {formatPercent(account.gain_loss_percent)}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}

export default AccountsOverview;
