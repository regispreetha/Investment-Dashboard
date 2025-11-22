import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { portfolioAPI, analyticsAPI } from '../../api/client';
import StatsCard from './StatsCard';
import PortfolioChart from './PortfolioChart';
import AllocationChart from './AllocationChart';
import HoldingsTable from './HoldingsTable';
import AccountsOverview from './AccountsOverview';
import './Dashboard.css';

function Dashboard() {
  const [selectedPeriod, setSelectedPeriod] = useState('1M');

  // Fetch data
  const { data: overview, isLoading: overviewLoading } = useQuery({
    queryKey: ['portfolio-overview'],
    queryFn: portfolioAPI.getOverview,
    refetchInterval: 60000, // Refetch every minute
  });

  const { data: accountBalances, isLoading: balancesLoading } = useQuery({
    queryKey: ['account-balances'],
    queryFn: portfolioAPI.getAccountBalances,
  });

  const { data: assetAllocation, isLoading: assetLoading } = useQuery({
    queryKey: ['asset-allocation'],
    queryFn: portfolioAPI.getAssetAllocation,
  });

  const { data: sectorAllocation, isLoading: sectorLoading } = useQuery({
    queryKey: ['sector-allocation'],
    queryFn: portfolioAPI.getSectorAllocation,
  });

  const { data: holdings, isLoading: holdingsLoading } = useQuery({
    queryKey: ['aggregated-holdings'],
    queryFn: portfolioAPI.getAggregatedHoldings,
  });

  const { data: performance } = useQuery({
    queryKey: ['performance', selectedPeriod],
    queryFn: () => analyticsAPI.getPerformance(selectedPeriod),
  });

  const { data: historicalValues } = useQuery({
    queryKey: ['historical-values', selectedPeriod],
    queryFn: () => analyticsAPI.getHistoricalValues(selectedPeriod),
  });

  const { data: topPerformers } = useQuery({
    queryKey: ['top-performers'],
    queryFn: () => portfolioAPI.getTopPerformers(5),
  });

  const { data: topLosers } = useQuery({
    queryKey: ['top-losers'],
    queryFn: () => portfolioAPI.getTopLosers(5),
  });

  if (overviewLoading) {
    return <div className="loading">Loading dashboard...</div>;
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
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>Portfolio Overview</h2>
        <div className="period-selector">
          {['1D', '1W', '1M', '3M', '6M', 'YTD', '1Y', 'ALL'].map((period) => (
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

      {/* Stats Cards */}
      <div className="stats-grid">
        <StatsCard
          title="Total Value"
          value={formatCurrency(overview?.total_value)}
          change={formatPercent(overview?.total_gain_loss_percent)}
          isPositive={overview?.total_gain_loss >= 0}
        />
        <StatsCard
          title="Total Gain/Loss"
          value={formatCurrency(overview?.total_gain_loss)}
          change={formatPercent(overview?.total_gain_loss_percent)}
          isPositive={overview?.total_gain_loss >= 0}
        />
        <StatsCard
          title="Accounts"
          value={overview?.account_count || 0}
          subtitle={`${overview?.holdings_count || 0} holdings`}
        />
        <StatsCard
          title="Period Return"
          value={formatCurrency(performance?.total_return)}
          change={formatPercent(performance?.total_return_percent)}
          isPositive={performance?.total_return >= 0}
        />
      </div>

      {/* Portfolio Chart */}
      <div className="chart-container">
        <h3>Portfolio Performance</h3>
        <PortfolioChart data={historicalValues} period={selectedPeriod} />
      </div>

      {/* Allocation Charts */}
      <div className="charts-row">
        <div className="chart-container">
          <h3>Asset Allocation</h3>
          {assetLoading ? (
            <div className="loading-small">Loading...</div>
          ) : (
            <AllocationChart data={assetAllocation?.allocation} />
          )}
        </div>

        <div className="chart-container">
          <h3>Sector Allocation</h3>
          {sectorLoading ? (
            <div className="loading-small">Loading...</div>
          ) : (
            <AllocationChart data={sectorAllocation?.allocation} />
          )}
        </div>
      </div>

      {/* Accounts Overview */}
      <div className="section">
        <h3>Accounts</h3>
        {balancesLoading ? (
          <div className="loading-small">Loading...</div>
        ) : (
          <AccountsOverview accounts={accountBalances} />
        )}
      </div>

      {/* Top Performers and Losers */}
      <div className="charts-row">
        <div className="chart-container">
          <h3>Top Performers</h3>
          {topPerformers && topPerformers.length > 0 ? (
            <div className="performers-list">
              {topPerformers.map((holding, index) => (
                <div key={index} className="performer-item">
                  <div className="performer-info">
                    <span className="symbol">{holding.symbol}</span>
                    <span className="name">{holding.name}</span>
                  </div>
                  <div className="performer-value">
                    <span className="value">{formatCurrency(holding.market_value)}</span>
                    <span className="positive">{formatPercent(holding.gain_loss_percent)}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="no-data">No data available</div>
          )}
        </div>

        <div className="chart-container">
          <h3>Top Losers</h3>
          {topLosers && topLosers.length > 0 ? (
            <div className="performers-list">
              {topLosers.map((holding, index) => (
                <div key={index} className="performer-item">
                  <div className="performer-info">
                    <span className="symbol">{holding.symbol}</span>
                    <span className="name">{holding.name}</span>
                  </div>
                  <div className="performer-value">
                    <span className="value">{formatCurrency(holding.market_value)}</span>
                    <span className="negative">{formatPercent(holding.gain_loss_percent)}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="no-data">No data available</div>
          )}
        </div>
      </div>

      {/* Holdings Table */}
      <div className="section">
        <h3>Holdings</h3>
        {holdingsLoading ? (
          <div className="loading-small">Loading...</div>
        ) : (
          <HoldingsTable holdings={holdings} />
        )}
      </div>
    </div>
  );
}

export default Dashboard;
