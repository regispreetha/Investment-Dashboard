import React from 'react';
import { FiTrendingUp, FiTrendingDown } from 'react-icons/fi';
import './Dashboard.css';

function StatsCard({ title, value, change, isPositive, subtitle }) {
  return (
    <div className="stats-card">
      <div className="stats-header">
        <span className="stats-title">{title}</span>
      </div>
      <div className="stats-value">{value}</div>
      {change && (
        <div className={`stats-change ${isPositive ? 'positive' : 'negative'}`}>
          {isPositive ? <FiTrendingUp /> : <FiTrendingDown />}
          <span>{change}</span>
        </div>
      )}
      {subtitle && <div className="stats-subtitle">{subtitle}</div>}
    </div>
  );
}

export default StatsCard;
