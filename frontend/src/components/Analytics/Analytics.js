import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { analyticsAPI } from '../../api/client';
import './Analytics.css';

function Analytics() {
  const [selectedPeriod, setSelectedPeriod] = useState('1M');

  const { data: diversification } = useQuery({
    queryKey: ['diversification'],
    queryFn: analyticsAPI.getDiversification,
  });

  const { data: riskMetrics } = useQuery({
    queryKey: ['risk-metrics', selectedPeriod],
    queryFn: () => analyticsAPI.getRiskMetrics(selectedPeriod),
  });

  const { data: dividends } = useQuery({
    queryKey: ['dividends', selectedPeriod],
    queryFn: () => analyticsAPI.getDividendSummary(selectedPeriod),
  });

  const { data: taxLoss } = useQuery({
    queryKey: ['tax-loss'],
    queryFn: () => analyticsAPI.getTaxLossOpportunities(-5.0),
  });

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(value || 0);
  };

  return (
    <div className="analytics-page">
      <div className="page-header">
        <div>
          <h2>Portfolio Analytics</h2>
          <p className="page-description">Advanced metrics and insights</p>
        </div>
        <div className="period-selector">
          {['1M', '3M', '6M', '1Y'].map((period) => (
            <button
              key={period}
              className={`period-btn ${selectedPeriod === period ? 'active' : ''}`}
              onClick={() => setSelectedPeriod(period)}
            >
              {period}
            </button>
          ))}
        </div>
      </div>

      {/* Diversification Metrics */}
      <div className="analytics-section">
        <h3>Diversification</h3>
        <div className="metrics-grid">
          <div className="metric-card">
            <span className="metric-label">Total Positions</span>
            <span className="metric-value">{diversification?.total_positions || 0}</span>
          </div>
          <div className="metric-card">
            <span className="metric-label">Unique Sectors</span>
            <span className="metric-value">{diversification?.unique_sectors || 0}</span>
          </div>
          <div className="metric-card">
            <span className="metric-label">Asset Types</span>
            <span className="metric-value">{diversification?.unique_asset_types || 0}</span>
          </div>
          <div className="metric-card">
            <span className="metric-label">Top 5 Concentration</span>
            <span className="metric-value">
              {diversification?.concentration_ratio?.toFixed(1)}%
            </span>
            <span className="metric-hint">
              {diversification?.concentration_ratio > 50 ? '⚠️ High' : '✓ Balanced'}
            </span>
          </div>
        </div>
      </div>

      {/* Risk Metrics */}
      <div className="analytics-section">
        <h3>Risk Analysis</h3>
        <div className="metrics-grid">
          <div className="metric-card">
            <span className="metric-label">Volatility</span>
            <span className="metric-value">{riskMetrics?.volatility?.toFixed(2)}%</span>
          </div>
          <div className="metric-card">
            <span className="metric-label">Sharpe Ratio</span>
            <span className="metric-value">{riskMetrics?.sharpe_ratio?.toFixed(2)}</span>
            <span className="metric-hint">
              {riskMetrics?.sharpe_ratio > 1 ? '✓ Good' : 'ℹ️ Low'}
            </span>
          </div>
          <div className="metric-card">
            <span className="metric-label">Max Drawdown</span>
            <span className="metric-value negative">
              {riskMetrics?.max_drawdown?.toFixed(2)}%
            </span>
          </div>
          <div className="metric-card">
            <span className="metric-label">Data Points</span>
            <span className="metric-value">{riskMetrics?.data_points || 0}</span>
          </div>
        </div>
      </div>

      {/* Dividend Summary */}
      <div className="analytics-section">
        <h3>Dividend Income ({selectedPeriod})</h3>
        <div className="dividend-summary">
          <div className="dividend-total">
            <span className="label">Total Dividends</span>
            <span className="value positive">{formatCurrency(dividends?.total_dividends)}</span>
          </div>
          <div className="dividend-count">
            <span className="label">Payments Received</span>
            <span className="value">{dividends?.dividend_count || 0}</span>
          </div>
        </div>

        {dividends?.by_symbol && Object.keys(dividends.by_symbol).length > 0 && (
          <div className="dividend-breakdown">
            <h4>By Symbol</h4>
            <div className="dividend-list">
              {Object.entries(dividends.by_symbol)
                .sort(([, a], [, b]) => b - a)
                .map(([symbol, amount]) => (
                  <div key={symbol} className="dividend-item">
                    <span className="symbol">{symbol}</span>
                    <span className="amount positive">{formatCurrency(amount)}</span>
                  </div>
                ))}
            </div>
          </div>
        )}
      </div>

      {/* Tax Loss Harvesting */}
      <div className="analytics-section">
        <h3>Tax-Loss Harvesting Opportunities</h3>
        <div className="tax-loss-summary">
          <div className="tax-stat">
            <span className="label">Potential Loss</span>
            <span className="value negative">
              {formatCurrency(taxLoss?.total_potential_loss)}
            </span>
          </div>
          <div className="tax-stat">
            <span className="label">Estimated Tax Savings</span>
            <span className="value positive">
              {formatCurrency(taxLoss?.total_potential_tax_savings)}
            </span>
          </div>
          <div className="tax-stat">
            <span className="label">Opportunities</span>
            <span className="value">{taxLoss?.count || 0}</span>
          </div>
        </div>

        {taxLoss?.opportunities && taxLoss.opportunities.length > 0 && (
          <div className="opportunities-table">
            <table>
              <thead>
                <tr>
                  <th>Symbol</th>
                  <th>Market Value</th>
                  <th>Unrealized Loss</th>
                  <th>Loss %</th>
                  <th>Tax Savings (15%)</th>
                </tr>
              </thead>
              <tbody>
                {taxLoss.opportunities.slice(0, 10).map((opp, index) => (
                  <tr key={index}>
                    <td className="symbol">{opp.symbol}</td>
                    <td>{formatCurrency(opp.market_value)}</td>
                    <td className="negative">{formatCurrency(opp.unrealized_loss)}</td>
                    <td className="negative">{opp.loss_percent.toFixed(2)}%</td>
                    <td className="positive">{formatCurrency(opp.potential_tax_savings)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default Analytics;
