import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || '/api';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60 seconds timeout
});

export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data.status === 'ok';
  } catch (error) {
    console.error("Health check failed:", error);
    return false;
  }
};

export const analyzeWebsite = async (url) => {
  try {
    const response = await api.post('/analyze', { url });
    if (response.data.status === 'error') {
      const errDetail = response.data.error;
      if (errDetail === 'insufficient_data_error') {
        throw new Error('Failed to extract meaningful content from the website. It might be blocking scrapers, completely empty, or taking too long to load.');
      }
      throw new Error(errDetail || 'Failed to analyze website');
    }
    return response.data;
  } catch (error) {
    console.error("API Error in analyzeWebsite:", error);
    if (error.code === 'ECONNABORTED') {
      throw new Error('Analysis timed out. The website might be too large or slow to respond.');
    }
    if (error.response) {
      throw new Error(error.response.data.detail || error.response.data.error || 'Backend returned an error');
    }
    throw new Error(error.message || 'Network error. Is the backend running?');
  }
};
