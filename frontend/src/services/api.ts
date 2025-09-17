import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(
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

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  register: async (data: {
    username: string;
    anker_email: string;
    anker_password: string;
    anker_country: string;
  }) => {
    const response = await api.post('/api/auth/register', data);
    return response.data;
  },

  login: async (username: string) => {
    const response = await api.post('/api/auth/login', { username });
    return response.data;
  },
};

// Energy API
export const energyApi = {
  getRealtimeData: async (deviceId?: number) => {
    const params = deviceId ? { device_id: deviceId } : {};
    const response = await api.get('/api/energy/realtime', { params });
    return response.data;
  },

  getHistoricalData: async (params: {
    device_id?: number;
    start_date?: string;
    end_date?: string;
    interval?: 'hour' | 'day';
  }) => {
    const response = await api.get('/api/energy/history', { params });
    return response.data;
  },

  getDailyStats: async (params: {
    device_id?: number;
    start_date?: string;
    end_date?: string;
  }) => {
    const response = await api.get('/api/energy/daily', { params });
    return response.data;
  },

  getMonthlyStats: async (params: {
    device_id?: number;
    year?: number;
  }) => {
    const response = await api.get('/api/energy/monthly', { params });
    return response.data;
  },

  syncNow: async () => {
    const response = await api.post('/api/energy/sync-now');
    return response.data;
  },
};

// Devices API
export const devicesApi = {
  getDevices: async () => {
    const response = await api.get('/api/devices/');
    return response.data;
  },

  rediscoverDevices: async () => {
    const response = await api.post('/api/devices/rediscover');
    return response.data;
  },

  getDeviceDetails: async (deviceId: string) => {
    const response = await api.get(`/api/devices/${deviceId}`);
    return response.data;
  },
};

// WebSocket connection
export class WebSocketService {
  private ws: WebSocket | null = null;
  private reconnectTimeout: NodeJS.Timeout | null = null;
  private listeners: Map<string, Set<Function>> = new Map();

  connect(token: string) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      return;
    }

    const wsUrl = `${API_BASE_URL.replace(/^http/, 'ws')}/api/ws?token=${token}`;
    this.ws = new WebSocket(wsUrl);

    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.emit('connected', { status: 'connected' });
    };

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.emit(data.type, data);
      } catch (error) {
        console.error('WebSocket message parse error:', error);
      }
    };

    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.emit('disconnected', { status: 'disconnected' });
      this.scheduleReconnect(token);
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }

  disconnect() {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout);
      this.reconnectTimeout = null;
    }
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  on(event: string, callback: Function) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event)!.add(callback);
  }

  off(event: string, callback: Function) {
    this.listeners.get(event)?.delete(callback);
  }

  private emit(event: string, data: any) {
    this.listeners.get(event)?.forEach(callback => callback(data));
  }

  private scheduleReconnect(token: string) {
    if (this.reconnectTimeout) return;
    
    this.reconnectTimeout = setTimeout(() => {
      this.reconnectTimeout = null;
      this.connect(token);
    }, 5000);
  }
}

export const wsService = new WebSocketService();