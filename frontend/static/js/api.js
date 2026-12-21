// API client for the ShipInterns Flask backend
const ShipInternsAPI = {
  baseURL: '/api/v1',

  async request(endpoint, options = {}) {
    const token = localStorage.getItem('sf_token');
    const headers = {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options.headers
    };

    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, { ...options, headers });
      const isJson = (response.headers.get('content-type') || '').includes('application/json');
      const data = isJson ? await response.json() : { message: await response.text() };

      if (!response.ok) {
        throw new Error(data.message || `Request failed (${response.status})`);
      }
      return { success: true, data };
    } catch (err) {
      console.warn(`API error on ${endpoint}:`, err.message);
      return { success: false, error: err.message };
    }
  },

  auth: {
    async login(credentials) {
      const res = await ShipInternsAPI.request('/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials)
      });
      if (res.success && res.data.token) {
        localStorage.setItem('sf_token', res.data.token);
        localStorage.setItem('sf_user', JSON.stringify(res.data.user));
      }
      return res;
    },

    register(userData) {
      return ShipInternsAPI.request('/auth/register', {
        method: 'POST',
        body: JSON.stringify(userData)
      });
    },

    async logout() {
      try {
        await fetch(`${ShipInternsAPI.baseURL}/auth/logout`, { method: 'POST' });
      } catch {
        // Ignore network errors during client logout
      }
      localStorage.removeItem('sf_token');
      localStorage.removeItem('sf_user');
      window.location.href = '/auth/login';
    },

    getUser() {
      try {
        const raw = localStorage.getItem('sf_user');
        return raw ? JSON.parse(raw) : null;
      } catch {
        return null;
      }
    }
  },

  checkHealth() {
    return ShipInternsAPI.request('/health');
  }
};

window.ShipInternsAPI = ShipInternsAPI;
