import React from 'react';
import './Dashboard.css';

function HoldingsTable({ holdings }) {
  if (!holdings || holdings.length === 0) {
    return <div className="no-data">No holdings available</div>;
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

  return (
    <div className="table-container">
      <table className="holdings-table">
        <thead>
          <tr>
            <th>Symbol</th>
            <th>Name</th>
            <th>Quantity</th>
            <th>Avg Cost</th>
            <th>Current Price</th>
            <th>Market Value</th>
            <th>Gain/Loss</th>
            <th>Gain/Loss %</th>
          </tr>
        </thead>
        <tbody>
          {holdings.map((holding, index) => (
            <tr key={index}>
              <td className="symbol">{holding.symbol}</td>
              <td className="name">{holding.name}</td>
              <td>{holding.quantity?.toFixed(4)}</td>
              <td>{formatCurrency(holding.average_cost)}</td>
              <td>{formatCurrency(holding.current_price)}</td>
              <td>{formatCurrency(holding.market_value)}</td>
              <td className={holding.unrealized_gain_loss >= 0 ? 'positive' : 'negative'}>
                {formatCurrency(holding.unrealized_gain_loss)}
              </td>
              <td className={holding.unrealized_gain_loss_percent >= 0 ? 'positive' : 'negative'}>
                {formatPercent(holding.unrealized_gain_loss_percent)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default HoldingsTable;
