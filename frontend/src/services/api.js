const API_BASE_URL = 'http://localhost:8000';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // Health check
  async healthCheck() {
    return this.request('/health');
  }

  // Upload resume
  async uploadResume(file) {
    const formData = new FormData();
    formData.append('file', file);

    return this.request('/upload-resume', {
      method: 'POST',
      headers: {}, // Let browser set Content-Type for FormData
      body: formData,
    });
  }

  // Get job recommendations
  async getJobRecommendations(resumeText, topK = 10) {
    return this.request('/recommend-jobs', {
      method: 'POST',
      body: JSON.stringify({
        resume_text: resumeText,
        top_k: topK,
      }),
    });
  }

  // Get job statistics
  async getJobStats() {
    return this.request('/jobs/stats');
  }
}

export const apiService = new ApiService();
export default apiService;

