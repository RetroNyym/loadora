/* ============================================
   LOADORA — API Client v1.0
   ============================================ */

const sharedWeb = location.protocol !== 'file:' && location.pathname === '/app/';
const API_BASE = sharedWeb ? '/api' : 'http://localhost:8000/api';

class LoadoraAPI {
  constructor() {
    this.token = sessionStorage.getItem('loadora_token');
  }

  setToken(token) {
    this.token = token;
    sessionStorage.setItem('loadora_token', token);
  }

  clearToken() {
    this.token = null;
    sessionStorage.removeItem('loadora_token');
  }

  async request(method, path, data = null) {
    const options = {
      method,
      headers: {
        'Content-Type': 'application/json'
      }
    };

    if (this.token && !path.startsWith('/auth/login') && !path.startsWith('/auth/register')) {
      options.headers['Authorization'] = `Bearer ${this.token}`;
    }

    if (data) {
      options.body = JSON.stringify(data);
    }

    const response = await fetch(`${API_BASE}${path}`, options);

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Sunucu hatası' }));
      const message = Array.isArray(error.detail)
        ? error.detail.map(issue => issue.msg).join(' · ')
        : error.detail;
      throw Object.assign(new Error(message || 'İstek başarısız'), { status: response.status });
    }

    return response.json();
  }

  get(path) { return this.request('GET', path); }
  post(path, data) { return this.request('POST', path, data); }
  put(path, data) { return this.request('PUT', path, data); }
  delete(path) { return this.request('DELETE', path); }

  // Auth
  async login(email, password) {
    const result = await this.post('/auth/login', { email, password });
    this.setToken(result.access_token);
    return result;
  }

  async register(data) {
    return await this.post('/auth/register', data);
  }

  async getMe() {
    return await this.get('/auth/me');
  }

  // Loads
  async searchLoads(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/loads/?${query}`);
  }

  async getLoad(id) {
    return await this.get(`/loads/${id}`);
  }

  async getLoadRecommendations(id) {
    return this.get(`/loads/${id}/recommendations`);
  }

  async createLoad(data) {
    return await this.post('/loads/', data);
  }

  async updateLoad(id, data) {
    return await this.put(`/loads/${id}`, data);
  }

  async deleteLoad(id) {
    return await this.delete(`/loads/${id}`);
  }

  async toggleFavorite(id) {
    return await this.post(`/loads/${id}/favorite`);
  }

  // Vehicles
  async searchVehicles(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/vehicles/?${query}`);
  }

  async createVehicle(data) {
    return await this.post('/vehicles/', data);
  }

  async getMyVehicles(params = {}) {
    return this.get(`/vehicles/mine?${new URLSearchParams(params)}`);
  }

  async updateVehicle(id, data) {
    return this.put(`/vehicles/${id}`, data);
  }

  // Bids
  async createBid(data) {
    return await this.post('/bids/', data);
  }

  async getLoadBids(loadId) {
    return await this.get(`/bids/load/${loadId}`);
  }

  async acceptBid(bidId) {
    return await this.put(`/bids/${bidId}/accept`);
  }

  async rejectBid(bidId) {
    return await this.put(`/bids/${bidId}/reject`);
  }

  // Messages
  async sendMessage(data) {
    return await this.post('/messages/', data);
  }

  async getMessages(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/messages/?${query}`);
  }

  async markMessageRead(id) {
    return this.put(`/messages/${id}/read`);
  }

  async getUnreadMessageCount() {
    return await this.get('/messages/unread/count');
  }

  // Notifications
  async getNotifications(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/notifications/?${query}`);
  }

  async markNotificationRead(id) {
    return await this.put(`/notifications/${id}/read`);
  }

  async markAllNotificationsRead() {
    return await this.put('/notifications/read-all');
  }

  async getUnreadNotificationCount() {
    return await this.get('/notifications/unread/count');
  }

  // Routes
  async searchRoutes(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/routes/?${query}`);
  }

  async analyzeRoute(params) {
    return this.get(`/routes/analysis?${new URLSearchParams(params)}`);
  }

  async optimizeRoute(data) {
    return this.post(`/routes/optimize?${new URLSearchParams(data)}`);
  }

  // Admin
  async getAdminStats() {
    return await this.get('/admin/stats');
  }

  async listUsers(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/admin/users?${query}`);
  }

  async toggleUserActive(userId) {
    return await this.put(`/admin/users/${userId}/toggle-active`);
  }

  async listLoads(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/admin/loads?${query}`);
  }

  async adminDeleteLoad(loadId) {
    return await this.delete(`/admin/loads/${loadId}`);
  }

  async listCompanies(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await this.get(`/admin/companies?${query}`);
  }

  async setCompanyVerification(id, verified) {
    return this.put(`/admin/companies/${id}/verification`, { verified });
  }

  async toggleCompanySponsor(companyId) {
    return await this.put(`/admin/companies/${companyId}/sponsor`);
  }
}

const api = new LoadoraAPI();
