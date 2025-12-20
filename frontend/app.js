/**
 * SmartExpense Frontend Application
 * Main application logic and UI management
 */

// State Management
const appState = {
    currentPage: 'auth',
    isLoggedIn: !!localStorage.getItem('userId'),
    currentExpenseId: null,
    expenses: [],
    categories: [],
};

// ==================== Initialization ====================

document.addEventListener('DOMContentLoaded', async () => {
    initializeApp();
    setupEventListeners();

    // If user is logged in, show dashboard
    if (appState.isLoggedIn) {
        showPage('dashboard');
        await loadDashboardData();
    } else {
        showPage('auth');
    }

    // Load categories for all forms
    await loadCategories();
});

async function initializeApp() {
    try {
        await api.healthCheck();
        console.log('✓ API connection successful');
    } catch (error) {
        showToast('⚠️ Cannot connect to server. Please ensure backend is running.', 'error');
        console.error('API Health Check Failed:', error);
    }
}

// ==================== Event Listeners ====================

function setupEventListeners() {
    // Navigation
    document.querySelectorAll('.nav-button').forEach((btn) => {
        btn.addEventListener('click', (e) => {
            const page = e.target.dataset.page;
            showPage(page);
        });
    });

    // Auth Tabs
    document.querySelectorAll('.tab-button').forEach((btn) => {
        btn.addEventListener('click', (e) => {
            const tab = e.target.dataset.tab;
            switchAuthTab(tab);
        });
    });

    // Auth Forms
    document.getElementById('login-form').addEventListener('submit', handleLogin);
    document.getElementById('register-form').addEventListener('submit', handleRegister);

    // Expense Management
    document.getElementById('add-expense-btn').addEventListener('click', showExpenseForm);
    document.getElementById('cancel-form-btn').addEventListener('click', hideExpenseForm);
    document.getElementById('expense-form').addEventListener('submit', handleSaveExpense);

    // Logout
    document.getElementById('logout-btn').addEventListener('click', handleLogout);

    // Export
    document.getElementById('export-csv-btn').addEventListener('click', exportToCSV);
    document.getElementById('export-json-btn').addEventListener('click', exportToJSON);
}

// ==================== Page Navigation ====================

function showPage(pageName) {
    // Hide all pages
    document.querySelectorAll('.page').forEach((page) => {
        page.style.display = 'none';
    });

    // Show selected page
    const pageMap = {
        auth: 'auth-section',
        dashboard: 'dashboard-section',
        expenses: 'expenses-section',
        insights: 'insights-section',
    };

    const pageElement = document.getElementById(pageMap[pageName]);
    if (pageElement) {
        pageElement.style.display = 'block';
    }

    // Update nav buttons
    document.querySelectorAll('.nav-button').forEach((btn) => {
        btn.classList.remove('active');
        if (btn.dataset.page === pageName) {
            btn.classList.add('active');
        }
    });

    appState.currentPage = pageName;

    // Load page-specific data
    if (pageName === 'dashboard') {
        loadDashboardData();
    } else if (pageName === 'expenses') {
        loadExpenses();
    } else if (pageName === 'insights') {
        loadInsights();
    }
}

// ==================== Authentication ====================

async function handleLogin(e) {
    e.preventDefault();

    const email = document.getElementById('login-email').value.trim();
    const password = document.getElementById('login-password').value;
    const messageEl = document.getElementById('login-message');

    if (!email || !password) {
        showMessage(messageEl, 'Please fill all fields', 'error');
        return;
    }

    try {
        const result = await api.login(email, password);
        showMessage(messageEl, '✓ Login successful! Redirecting...', 'success');
        appState.isLoggedIn = true;

        setTimeout(() => {
            showPage('dashboard');
            loadDashboardData();
        }, 1000);
    } catch (error) {
        showMessage(messageEl, error.message, 'error');
    }
}

async function handleRegister(e) {
    e.preventDefault();

    const email = document.getElementById('register-email').value.trim();
    const password = document.getElementById('register-password').value;
    const confirm = document.getElementById('register-confirm').value;
    const messageEl = document.getElementById('register-message');

    if (!email || !password || !confirm) {
        showMessage(messageEl, 'Please fill all fields', 'error');
        return;
    }

    if (password !== confirm) {
        showMessage(messageEl, 'Passwords do not match', 'error');
        return;
    }

    if (password.length < 6) {
        showMessage(messageEl, 'Password must be at least 6 characters', 'error');
        return;
    }

    try {
        await api.register(email, password);
        showMessage(messageEl, '✓ Registration successful! You can now login.', 'success');

        // Switch to login tab
        document.getElementById('login-email').value = email;
        document.getElementById('login-password').value = password;
        document.getElementById('register-form').reset();
        switchAuthTab('login');
    } catch (error) {
        showMessage(messageEl, error.message, 'error');
    }
}

function handleLogout() {
    api.logout();
    appState.isLoggedIn = false;
    showPage('auth');
    document.getElementById('login-form').reset();
    document.getElementById('register-form').reset();
    showToast('👋 Logged out successfully', 'success');
}

function switchAuthTab(tab) {
    document.querySelectorAll('.tab-button').forEach((btn) => {
        btn.classList.remove('active');
    });
    document.querySelectorAll('.auth-form').forEach((form) => {
        form.classList.remove('active-tab');
    });

    document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
    document.getElementById(`${tab}-form`).classList.add('active-tab');
}

// ==================== Expense Management ====================

async function loadExpenses() {
    try {
        appState.expenses = await api.getExpenses();
        renderExpensesList();
    } catch (error) {
        showToast('Failed to load expenses', 'error');
        console.error('Load expenses error:', error);
    }
}

function renderExpensesList() {
    const container = document.getElementById('expenses-list');

    if (appState.expenses.length === 0) {
        container.innerHTML = `
            <div style="padding: 2rem; text-align: center; color: #718096;">
                <p style="font-size: 1.2rem; margin-bottom: 1rem;">No subscriptions yet</p>
                <p>Click "Add Subscription" to get started tracking your expenses!</p>
            </div>
        `;
        return;
    }

    container.innerHTML = appState.expenses
        .map(
            (expense) => `
        <div class="expense-item">
            <div class="expense-details">
                <div class="expense-name">${escapeHtml(expense.name)}</div>
                <div class="expense-meta">
                    <span class="expense-meta-item">📁 ${escapeHtml(expense.category)}</span>
                    <span class="expense-meta-item">📅 Started ${expense.start_date}</span>
                    ${expense.description ? `<span class="expense-meta-item">📝 ${escapeHtml(expense.description)}</span>` : ''}
                </div>
            </div>
            <div class="expense-amount">
                <div class="expense-value">$${expense.amount.toFixed(2)}</div>
                <div class="expense-frequency">${expense.frequency}</div>
            </div>
            <div class="expense-actions">
                <button class="btn-secondary" onclick="editExpense(${expense.id})">Edit</button>
                <button class="btn-danger" onclick="confirmDeleteExpense(${expense.id})">Delete</button>
            </div>
        </div>
    `
        )
        .join('');
}

function showExpenseForm(expenseId = null) {
    appState.currentExpenseId = expenseId;
    const form = document.getElementById('expense-form');

    if (expenseId) {
        const expense = appState.expenses.find((e) => e.id === expenseId);
        if (expense) {
            document.getElementById('expense-name').value = expense.name;
            document.getElementById('expense-amount').value = expense.amount;
            document.getElementById('expense-category').value = expense.category;
            document.getElementById('expense-frequency').value = expense.frequency;
            document.getElementById('expense-start').value = expense.start_date;
            document.getElementById('expense-description').value = expense.description || '';
        }
    } else {
        form.reset();
        document.getElementById('expense-start').valueAsDate = new Date();
    }

    document.getElementById('expense-form-container').style.display = 'block';
}

function hideExpenseForm() {
    document.getElementById('expense-form-container').style.display = 'none';
    appState.currentExpenseId = null;
}

async function handleSaveExpense(e) {
    e.preventDefault();

    const expenseData = {
        name: document.getElementById('expense-name').value.trim(),
        amount: parseFloat(document.getElementById('expense-amount').value),
        category: document.getElementById('expense-category').value,
        frequency: document.getElementById('expense-frequency').value,
        start_date: document.getElementById('expense-start').value,
        description: document.getElementById('expense-description').value.trim(),
    };

    // Validation
    if (!expenseData.name || !expenseData.amount || expenseData.amount <= 0) {
        showToast('Please fill all required fields correctly', 'error');
        return;
    }

    try {
        if (appState.currentExpenseId) {
            await api.updateExpense(appState.currentExpenseId, expenseData);
            showToast('✓ Expense updated successfully', 'success');
        } else {
            await api.createExpense(expenseData);
            showToast('✓ Expense added successfully', 'success');
        }

        hideExpenseForm();
        loadExpenses();
        loadDashboardData();
    } catch (error) {
        showToast('Failed to save expense: ' + error.message, 'error');
        console.error('Save expense error:', error);
    }
}

function editExpense(expenseId) {
    showExpenseForm(expenseId);
}

function confirmDeleteExpense(expenseId) {
    if (confirm('Are you sure you want to delete this expense?')) {
        deleteExpense(expenseId);
    }
}

async function deleteExpense(expenseId) {
    try {
        await api.deleteExpense(expenseId);
        showToast('✓ Expense deleted successfully', 'success');
        loadExpenses();
        loadDashboardData();
    } catch (error) {
        showToast('Failed to delete expense', 'error');
        console.error('Delete expense error:', error);
    }
}

// ==================== Dashboard ====================

async function loadDashboardData() {
    try {
        const [summary, expenses] = await Promise.all([
            api.getAnalyticsSummary(),
            api.getExpenses(),
        ]);

        appState.expenses = expenses;

        // Update stats
        document.getElementById('monthly-total').textContent = `$${summary.monthly_total.toFixed(2)}`;
        document.getElementById('yearly-total').textContent = `$${summary.yearly_total.toFixed(2)}`;
        document.getElementById('active-count').textContent = expenses.length;
        document.getElementById('category-count').textContent = summary.by_category.length;

        // Render category chart
        renderCategoryChart(summary.by_category);

        // Load duplicates
        loadDuplicates();
    } catch (error) {
        console.error('Load dashboard error:', error);
        showToast('Failed to load dashboard data', 'error');
    }
}

function renderCategoryChart(categories) {
    const container = document.getElementById('category-chart');

    if (categories.length === 0) {
        container.innerHTML = '<p style="color: #718096;">No data available</p>';
        return;
    }

    const maxCost = Math.max(...categories.map((c) => c.monthly_cost || 0));

    container.innerHTML = categories
        .map((cat) => {
            const percentage = maxCost > 0 ? (cat.monthly_cost / maxCost) * 100 : 0;
            return `
            <div class="category-item">
                <div class="category-info">
                    <div class="category-name">${escapeHtml(cat.category)}</div>
                    <div class="category-count">${cat.count} service(s)</div>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="category-amount">$${(cat.monthly_cost || 0).toFixed(2)}</div>
            </div>
        `;
        })
        .join('');
}

async function loadDuplicates() {
    try {
        const data = await api.findDuplicates();
        const container = document.getElementById('duplicates-alert');

        if (data.potential_duplicates && data.potential_duplicates.length > 0) {
            container.innerHTML = `
                <div class="alert">
                    <p><strong>⚠️ Found ${data.potential_duplicates.length} potential duplicate categories!</strong></p>
                    <p>You have multiple services in the same category. Review them to find savings opportunities.</p>
                    <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid rgba(237, 137, 54, 0.3);">
                        ${data.potential_duplicates
                            .map(
                                (dup) => `
                            <div style="margin: 0.5rem 0;">
                                <strong>${escapeHtml(dup.category)}</strong>: ${dup.names.split(',').length} services
                            </div>
                        `
                            )
                            .join('')}
                    </div>
                </div>
            `;
        } else {
            container.innerHTML = `
                <div class="alert empty">
                    ✓ No duplicate services detected. You're doing great!
                </div>
            `;
        }
    } catch (error) {
        console.error('Load duplicates error:', error);
    }
}

// ==================== Insights ====================

async function loadInsights() {
    try {
        const summary = await api.getAnalyticsSummary();
        const duplicates = await api.findDuplicates();

        // Render trends
        const trendsContainer = document.getElementById('trends-content');
        if (summary.by_category.length > 0) {
            const topCategory = summary.by_category[0];
            trendsContainer.innerHTML = `
                <p>Your highest expense category:</p>
                <p style="font-size: 1.1rem; font-weight: 600; color: #667eea; margin: 0.5rem 0;">
                    ${escapeHtml(topCategory.category)}: $${(topCategory.monthly_cost || 0).toFixed(2)}/month
                </p>
                <p style="font-size: 0.9rem; color: #718096; margin-top: 0.5rem;">
                    This accounts for ${((topCategory.monthly_cost / summary.monthly_total) * 100).toFixed(1)}% of your total spending.
                </p>
            `;
        } else {
            trendsContainer.innerHTML = '<p>Add expenses to see trends</p>';
        }

        // Render duplicates
        const duplicatesContainer = document.getElementById('duplicates-content');
        if (
            duplicates.potential_duplicates &&
            duplicates.potential_duplicates.length > 0
        ) {
            duplicatesContainer.innerHTML = `
                <p>Potential savings found in these categories:</p>
                <ul style="margin-top: 0.5rem;">
                    ${duplicates.potential_duplicates
                        .map(
                            (dup) => `
                        <li style="padding: 0.25rem 0;">
                            ${escapeHtml(dup.category)} (${dup.count} services)
                        </li>
                    `
                        )
                        .join('')}
                </ul>
            `;
        } else {
            duplicatesContainer.innerHTML =
                '<p>✓ No duplicate services detected. Keep monitoring!</p>';
        }
    } catch (error) {
        console.error('Load insights error:', error);
    }
}

// ==================== Categories ====================

async function loadCategories() {
    try {
        appState.categories = await api.getCategories();
        const select = document.getElementById('expense-category');

        select.innerHTML = appState.categories
            .map((cat) => `<option value="${escapeHtml(cat.name)}">${cat.icon} ${escapeHtml(cat.name)}</option>`)
            .join('');
    } catch (error) {
        console.error('Load categories error:', error);
    }
}

// ==================== Export Functions ====================

function exportToCSV() {
    if (appState.expenses.length === 0) {
        showToast('No expenses to export', 'error');
        return;
    }

    let csv = 'Name,Amount,Category,Frequency,Start Date,Description\n';

    appState.expenses.forEach((expense) => {
        csv += `"${escapeCSV(expense.name)}",${expense.amount},"${escapeCSV(expense.category)}","${expense.frequency}","${expense.start_date}","${escapeCSV(expense.description || '')}"\n`;
    });

    downloadFile(csv, `smartexpense_${new Date().toISOString().split('T')[0]}.csv`, 'text/csv');
    showToast('✓ Exported to CSV', 'success');
}

function exportToJSON() {
    if (appState.expenses.length === 0) {
        showToast('No expenses to export', 'error');
        return;
    }

    const data = {
        exported_at: new Date().toISOString(),
        total_expenses: appState.expenses.length,
        expenses: appState.expenses,
    };

    const json = JSON.stringify(data, null, 2);
    downloadFile(json, `smartexpense_${new Date().toISOString().split('T')[0]}.json`, 'application/json');
    showToast('✓ Exported to JSON', 'success');
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}

// ==================== Utility Functions ====================

function showMessage(element, message, type) {
    element.textContent = message;
    element.className = `message ${type}`;
    element.style.display = 'block';
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function escapeCSV(text) {
    return text ? text.replace(/"/g, '""') : '';
}
