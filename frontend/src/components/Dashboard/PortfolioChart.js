import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { format } from 'date-fns';

function PortfolioChart({ data, period }) {
  if (!data || data.length === 0) {
    return <div className="no-data">No historical data available</div>;
  }

  const chartData = data.map((item) => ({
    date: new Date(item.date),
    value: item.value,
  }));

  const formatXAxis = (tickItem) => {
    if (period === '1D' || period === '1W') {
      return format(new Date(tickItem), 'MMM dd');
    } else if (period === '1M' || period === '3M') {
      return format(new Date(tickItem), 'MMM dd');
    } else {
      return format(new Date(tickItem), 'MMM yyyy');
    }
  };

  const formatYAxis = (value) => {
    return `$${(value / 1000).toFixed(0)}k`;
  };

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip">
          <p className="tooltip-date">{format(payload[0].payload.date, 'MMM dd, yyyy')}</p>
          <p className="tooltip-value">
            ${payload[0].value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
        <XAxis
          dataKey="date"
          tickFormatter={formatXAxis}
          stroke="var(--text-tertiary)"
        />
        <YAxis
          tickFormatter={formatYAxis}
          stroke="var(--text-tertiary)"
        />
        <Tooltip content={<CustomTooltip />} />
        <Line
          type="monotone"
          dataKey="value"
          stroke="var(--accent)"
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 6 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}

export default PortfolioChart;
