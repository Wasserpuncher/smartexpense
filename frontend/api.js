/**
 * SmartExpense API Client
 * Handles all API communication with the backend
 */

const API_BASE_URL = 'http://localhost:5000/api';

class APIClient {
    constructor() {
        this.userId = localStorage.getItem('userId');
    }

    /**
     * Generic fetch wrapper with error handling
     */
    async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };

        try {
            const response = await fetch(url, { ...defaultOptions, ...options });
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP Error: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // ==================== Authentication ====================

    /**
     * Register a new user
     */
    async register(email, password) {
        const data = await this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });

        if (data.user_id) {
            this.userId = data.user_id;
            localStorage.setItem('userId', data.user_id);
        }

        return data;
    }

    /**
     * Login user
     */
    async login(email, password) {
        const data = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });

        if (data.user_id) {
            this.userId = data.user_id;
            localStorage.setItem('userId', data.user_id);
        }

        return data;
    }

    /**
     * Logout user
     */
    logout() {
        this.userId = null;
        localStorage.removeItem('userId');
    }

    // ==================== Expenses ====================

    /**
     * Get all expenses for current user
     */
    async getExpenses() {
        return this.request(`/expenses?user_id=${this.userId}`);
    }

    /**
     * Create a new expense
     */
    async createExpense(expense) {
        return this.request('/expenses', {
            method: 'POST',
            body: JSON.stringify({
                user_id: this.userId,
                ...expense,
            }),
        });
    }

    /**
     * Update an expense
     */
    async updateExpense(expenseId, updates) {
        return this.request(`/expenses/${expenseId}`, {
            method: 'PUT',
            body: JSON.stringify(updates),
        });
    }

    /**
     * Delete an expense
     */
    async deleteExpense(expenseId) {
        return this.request(`/expenses/${expenseId}`, {
            method: 'DELETE',
        });
    }

    // ==================== Analytics ====================

    /**
     * Get analytics summary
     */
    async getAnalyticsSummary() {
        return this.request(`/analytics/summary?user_id=${this.userId}`);
    }

    /**
     * Find potential duplicate subscriptions
     */
    async findDuplicates() {
        return this.request(`/analytics/duplicates?user_id=${this.userId}`);
    }

    // ==================== Categories ====================

    /**
     * Get all available categories
     */
    async getCategories() {
        return this.request('/categories');
    }

    // ==================== Health ====================

    /**
     * Check if API is healthy
     */
    async healthCheck() {
        return this.request('/health');
    }
}

// Create global API client instance
const api = new APIClient();
