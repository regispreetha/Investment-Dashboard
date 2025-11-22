import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle response errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: async (username, password) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);

    const response = await apiClient.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  register: async (userData) => {
    const response = await apiClient.post('/auth/register', userData);
    return response.data;
  },

  getCurrentUser: async () => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },

  logout: async () => {
    const response = await apiClient.post('/auth/logout');
    return response.data;
  },
};

// Accounts API
export const accountsAPI = {
  getAccounts: async () => {
    const response = await apiClient.get('/accounts/');
    return response.data;
  },

  getAccount: async (accountId) => {
    const response = await apiClient.get(`/accounts/${accountId}`);
    return response.data;
  },

  createAccount: async (accountData) => {
    const response = await apiClient.post('/accounts/', accountData);
    return response.data;
  },

  syncAccount: async (accountId) => {
    const response = await apiClient.post('/accounts/sync', { account_id: accountId });
    return response.data;
  },

  deleteAccount: async (accountId) => {
    const response = await apiClient.delete(`/accounts/${accountId}`);
    return response.data;
  },

  getSupportedBrokers: async () => {
    const response = await apiClient.get('/accounts/supported-brokers');
    return response.data;
  },
};

// Portfolio API
export const portfolioAPI = {
  getOverview: async () => {
    const response = await apiClient.get('/portfolio/overview');
    return response.data;
  },

  getHoldings: async () => {
    const response = await apiClient.get('/portfolio/holdings');
    return response.data;
  },

  getAggregatedHoldings: async () => {
    const response = await apiClient.get('/portfolio/holdings/aggregated');
    return response.data;
  },

  getAssetAllocation: async () => {
    const response = await apiClient.get('/portfolio/allocation/asset');
    return response.data;
  },

  getSectorAllocation: async () => {
    const response = await apiClient.get('/portfolio/allocation/sector');
    return response.data;
  },

  getTransactions: async (limit = 100) => {
    const response = await apiClient.get(`/portfolio/transactions?limit=${limit}`);
    return response.data;
  },

  getAccountBalances: async () => {
    const response = await apiClient.get('/portfolio/accounts/balances');
    return response.data;
  },

  getTopPerformers: async (limit = 10) => {
    const response = await apiClient.get(`/portfolio/top-performers?limit=${limit}`);
    return response.data;
  },

  getTopLosers: async (limit = 10) => {
    const response = await apiClient.get(`/portfolio/top-losers?limit=${limit}`);
    return response.data;
  },
};

// Analytics API
export const analyticsAPI = {
  getPerformance: async (period = '1M') => {
    const response = await apiClient.get(`/analytics/performance/${period}`);
    return response.data;
  },

  getDiversification: async () => {
    const response = await apiClient.get('/analytics/diversification');
    return response.data;
  },

  getHistoricalValues: async (period = '1M') => {
    const response = await apiClient.get(`/analytics/historical-values?period=${period}`);
    return response.data;
  },

  getRiskMetrics: async (period = '1M') => {
    const response = await apiClient.get(`/analytics/risk-metrics?period=${period}`);
    return response.data;
  },

  getDividendSummary: async (period = '1Y') => {
    const response = await apiClient.get(`/analytics/dividend-summary?period=${period}`);
    return response.data;
  },

  getTaxLossOpportunities: async (minLossPercent = -5.0) => {
    const response = await apiClient.get(`/analytics/tax-loss-harvesting?min_loss_percent=${minLossPercent}`);
    return response.data;
  },
};

export default apiClient;
