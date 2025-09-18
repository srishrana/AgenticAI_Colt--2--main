// Dashboard JavaScript - Revenue Assurance AI Analytics Hub
class DashboardManager {
    constructor() {
        this.charts = {};
        this.currentPeriod = 'weekly';
        this.refreshInterval = null;
        this.init();
    }

    async init() {
        this.setupEventListeners();
        await this.loadAllData();
        this.startAutoRefresh();
    }

    setupEventListeners() {
        // Time period selector
        document.getElementById('time-period').addEventListener('change', (e) => {
            this.currentPeriod = e.target.value;
            this.refreshCharts();
        });

        // Refresh button
        document.getElementById('refresh-data').addEventListener('click', () => {
            this.loadAllData();
        });

        // Chart toggle buttons
        document.querySelectorAll('.chart-toggle').forEach(button => {
            button.addEventListener('click', (e) => {
                const view = e.target.dataset.view;
                const container = e.target.closest('.chart-container');
                const canvas = container.querySelector('canvas');
                
                // Update active state
                container.querySelectorAll('.chart-toggle').forEach(btn => btn.classList.remove('active'));
                e.target.classList.add('active');
                
                // Redraw chart with new view
                if (canvas.id === 'customer-chart') {
                    this.renderCustomerChart(view);
                }
            });
        });

        // Export buttons
        document.querySelectorAll('.export-btn').forEach(button => {
            button.addEventListener('click', (e) => {
                const table = e.target.dataset.table;
                this.exportTableData(table);
            });
        });
    }

    async loadAllData() {
        this.showLoader(true);
        
        try {
            // Load all data in parallel
            await Promise.all([
                this.loadKPIs(),
                this.loadCharts(),
                this.loadTables()
            ]);
            
            this.updateLastRefreshed();
        } catch (error) {
            console.error('Error loading dashboard data:', error);
            this.showError('Failed to load dashboard data');
        } finally {
            this.showLoader(false);
        }
    }

    async loadKPIs() {
        try {
            const response = await fetch('/api/dashboard/kpis');
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.updateKPI('total-revenue', data.total_revenue);
            this.updateKPI('total-cdrs', data.total_cdrs);
            this.updateKPI('network-health', data.network_health);
            this.updateKPI('active-users', data.active_users);
            
        } catch (error) {
            console.error('Error loading KPIs:', error);
            // Set default values on error
            this.updateKPI('total-revenue', {value: '$0', change: '+0%', trend: 'up'});
            this.updateKPI('total-cdrs', {value: '0', change: '+0%', trend: 'up'});
            this.updateKPI('network-health', {value: '0%', change: '+0%', trend: 'up'});
            this.updateKPI('active-users', {value: '0', change: '+0%', trend: 'up'});
        }
    }

    updateKPI(id, data) {
        const valueEl = document.getElementById(id);
        let changeId = id + '-change';
        
        // Handle specific ID mappings for remaining KPIs
        if (id === 'total-revenue') changeId = 'revenue-change';
        if (id === 'total-cdrs') changeId = 'cdr-change';
        if (id === 'active-users') changeId = 'users-change';
        if (id === 'network-health') changeId = 'network-change';
        
        const changeEl = document.getElementById(changeId);
        
        if (valueEl) valueEl.textContent = data.value || '0';
        if (changeEl) {
            changeEl.textContent = data.change || '+0%';
            changeEl.className = `kpi-change ${data.trend === 'up' ? 'positive' : 'negative'}`;
        }
    }

    async loadCharts() {
        await Promise.all([
            this.loadRevenueChart(),
            this.loadCDRChart(),
            this.loadMediationChart(),
            this.loadCustomerChart(),
            this.loadLeakageChart(),
            this.loadNetworkChart()
        ]);
    }

    async loadRevenueChart() {
        try {
            const response = await fetch(`/api/dashboard/revenue-trends?period=${this.currentPeriod}`);
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderLineChart('revenue-chart', data, {
                responsive: true,
                plugins: {
                    title: { display: false },
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        }
                    }
                }
            });
            
        } catch (error) {
            console.error('Error loading revenue chart:', error);
        }
    }

    async loadCDRChart() {
        try {
            const response = await fetch(`/api/dashboard/cdr-volume?period=${this.currentPeriod}`);
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderBarChart('cdr-chart', data, {
                responsive: true,
                plugins: {
                    title: { display: false },
                    legend: { display: false }
                },
                scales: {
                    x: { stacked: true },
                    y: { 
                        stacked: true,
                        beginAtZero: true
                    }
                }
            });
            
        } catch (error) {
            console.error('Error loading CDR chart:', error);
        }
    }

    async loadMediationChart() {
        try {
            const response = await fetch(`/api/dashboard/mediation-jobs?period=${this.currentPeriod}`);
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderBarChart('mediation-chart', data, {
                responsive: true,
                plugins: {
                    title: { display: false },
                    legend: { display: false }
                },
                scales: {
                    x: { stacked: true },
                    y: { 
                        stacked: true,
                        beginAtZero: true
                    }
                }
            });
            
        } catch (error) {
            console.error('Error loading mediation chart:', error);
        }
    }

    async loadCustomerChart() {
        try {
            const response = await fetch('/api/dashboard/customer-distribution');
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderCustomerChart('bar', data);
            
        } catch (error) {
            console.error('Error loading customer chart:', error);
        }
    }

    async loadLeakageChart() {
        try {
            const response = await fetch('/api/dashboard/revenue-leakage');
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            // Update alerts count
            const alertsEl = document.getElementById('leakage-alerts');
            if (alertsEl) {
                const totalAlerts = data.datasets[0].data.length;
                alertsEl.textContent = `${totalAlerts} Active Alerts`;
            }
            
            this.renderDoughnutChart('leakage-chart', data, {
                responsive: true,
                plugins: {
                    title: { display: false },
                    legend: { 
                        display: true,
                        position: 'bottom'
                    }
                }
            });
            
        } catch (error) {
            console.error('Error loading leakage chart:', error);
        }
    }

    async loadNetworkChart() {
        try {
            const response = await fetch(`/api/dashboard/network-performance?period=${this.currentPeriod}`);
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderBarChart('network-chart', data, {
                responsive: true,
                plugins: {
                    title: { display: false },
                    legend: { display: false }
                },
                scales: {
                    x: { stacked: true },
                    y: { 
                        stacked: true,
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            });
            
        } catch (error) {
            console.error('Error loading network chart:', error);
        }
    }

    renderLineChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        this.charts[canvasId] = new Chart(ctx, {
            type: 'line',
            data: data,
            options: {
                maintainAspectRatio: false,
                ...options
            }
        });
    }

    renderBarChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        this.charts[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: data,
            options: {
                maintainAspectRatio: false,
                ...options
            }
        });
    }

    renderDoughnutChart(canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        this.charts[canvasId] = new Chart(ctx, {
            type: 'doughnut',
            data: data,
            options: {
                maintainAspectRatio: false,
                ...options
            }
        });
    }

    async renderCustomerChart(view = 'bar', data = null) {
        if (!data) {
            const response = await fetch('/api/dashboard/customer-distribution');
            data = await response.json();
        }

        const canvasId = 'customer-chart';
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        const chartType = view === 'pie' ? 'pie' : 'bar';
        
        this.charts[canvasId] = new Chart(ctx, {
            type: chartType,
            data: data,
            options: {
                maintainAspectRatio: false,
                responsive: true,
                plugins: {
                    title: { display: false },
                    legend: { 
                        display: view === 'pie',
                        position: 'bottom'
                    }
                },
                scales: chartType === 'bar' ? {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        }
                    }
                } : {}
            }
        });
    }

    async loadTables() {
        await Promise.all([
            this.loadCustomersTable(),
            this.loadJobsTable(),
            this.loadAlertsTable()
        ]);
    }

    async loadCustomersTable() {
        try {
            const response = await fetch('/api/dashboard/top-customers');
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderTable('customers-table', data.customers, [
                { key: 'customer_id', label: 'Customer ID' },
                { key: 'revenue', label: 'Revenue' },
                { key: 'growth', label: 'Growth' },
                { key: 'risk_level', label: 'Risk Level' }
            ]);
            
        } catch (error) {
            console.error('Error loading customers table:', error);
        }
    }

    async loadJobsTable() {
        try {
            const response = await fetch('/api/dashboard/recent-jobs');
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderTable('jobs-table', data.jobs, [
                { key: 'job_id', label: 'Job ID' },
                { key: 'type', label: 'Type' },
                { key: 'status', label: 'Status' },
                { key: 'duration', label: 'Duration' },
                { key: 'records', label: 'Records' }
            ]);
            
        } catch (error) {
            console.error('Error loading jobs table:', error);
        }
    }

    async loadAlertsTable() {
        try {
            const response = await fetch('/api/dashboard/alerts');
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            this.renderTable('alerts-table', data.alerts, [
                { key: 'alert_id', label: 'Alert ID' },
                { key: 'type', label: 'Type' },
                { key: 'severity', label: 'Severity' },
                { key: 'impact', label: 'Impact' },
                { key: 'status', label: 'Status' }
            ]);
            
        } catch (error) {
            console.error('Error loading alerts table:', error);
        }
    }

    renderTable(tableId, data, columns) {
        const table = document.getElementById(tableId);
        if (!table) return;

        const tbody = table.querySelector('tbody');
        if (!tbody) return;

        tbody.innerHTML = '';

        data.forEach(row => {
            const tr = document.createElement('tr');
            
            columns.forEach(col => {
                const td = document.createElement('td');
                let value = row[col.key];
                
                // Add styling for specific columns
                if (col.key === 'status') {
                    const statusClass = this.getStatusClass(value);
                    td.innerHTML = `<span class="status-badge-small ${statusClass}">${value}</span>`;
                } else if (col.key === 'severity') {
                    const severityClass = this.getSeverityClass(value);
                    td.innerHTML = `<span class="status-badge-small ${severityClass}">${value}</span>`;
                } else if (col.key === 'risk_level') {
                    const riskClass = this.getRiskClass(value);
                    td.innerHTML = `<span class="status-badge-small ${riskClass}">${value}</span>`;
                } else {
                    td.textContent = value;
                }
                
                tr.appendChild(td);
            });
            
            tbody.appendChild(tr);
        });
    }

    getStatusClass(status) {
        const statusMap = {
            'Completed': 'status-success',
            'Active': 'status-success',
            'Running': 'status-info',
            'Investigating': 'status-warning',
            'Failed': 'status-error',
            'Queued': 'status-warning',
            'Resolved': 'status-success'
        };
        return statusMap[status] || 'status-info';
    }

    getSeverityClass(severity) {
        const severityMap = {
            'Critical': 'status-error',
            'High': 'status-warning',
            'Medium': 'status-info',
            'Low': 'status-success'
        };
        return severityMap[severity] || 'status-info';
    }

    getRiskClass(risk) {
        const riskMap = {
            'High': 'status-error',
            'Medium': 'status-warning',
            'Low': 'status-success'
        };
        return riskMap[risk] || 'status-info';
    }

    async refreshCharts() {
        // Refresh only time-dependent charts
        await Promise.all([
            this.loadRevenueChart(),
            this.loadCDRChart(),
            this.loadMediationChart(),
            this.loadNetworkChart()
        ]);
    }

    exportTableData(tableType) {
        // Mock export functionality - in real implementation, 
        // this would generate CSV/Excel files
        const timestamp = new Date().toISOString().slice(0,19).replace(/[:.]/g, '-');
        const filename = `${tableType}-export-${timestamp}.csv`;
        
        // Show feedback
        const btn = document.querySelector(`[data-table="${tableType}"]`);
        const originalText = btn.textContent;
        btn.textContent = '✅ Exported';
        btn.style.background = '#22c55e';
        btn.style.color = 'white';
        
        setTimeout(() => {
            btn.textContent = originalText;
            btn.style.background = '';
            btn.style.color = '';
        }, 2000);
        
        console.log(`Exporting ${tableType} data to ${filename}`);
    }

    startAutoRefresh() {
        // Refresh data every 5 minutes
        this.refreshInterval = setInterval(() => {
            this.loadAllData();
        }, 300000);
    }

    stopAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }
    }

    updateLastRefreshed() {
        const lastUpdatedEl = document.getElementById('last-updated');
        if (lastUpdatedEl) {
            lastUpdatedEl.textContent = `Last updated: ${new Date().toLocaleTimeString()}`;
        }
    }

    showLoader(show) {
        const loader = document.getElementById('global-loading');
        if (loader) {
            loader.style.display = show ? 'flex' : 'none';
        }
    }

    showError(message) {
        // Simple error display - in real implementation, 
        // this could be a toast notification
        console.error('Dashboard Error:', message);
        
        // Show error in last-updated field
        const lastUpdatedEl = document.getElementById('last-updated');
        if (lastUpdatedEl) {
            lastUpdatedEl.textContent = `Error: ${message}`;
            lastUpdatedEl.style.color = '#ef4444';
            
            setTimeout(() => {
                lastUpdatedEl.style.color = '';
            }, 5000);
        }
    }
    
    async loadRevenueTrends(period = 'weekly') {
        try {
            const response = await fetch('/api/dashboard/kpis');
            const data = await response.json();
            
            const baseRevenue = parseFloat(data.total_revenue?.value?.replace(/[$,]/g, '') || '50000');
            const mockData = {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
                datasets: [{
                    label: 'Revenue',
                    data: [
                        baseRevenue * 0.8,
                        baseRevenue * 0.9,
                        baseRevenue * 0.85,
                        baseRevenue
                    ],
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    tension: 0.4
                }]
            };
            
            this.renderChart('revenue-chart', 'line', mockData);
        } catch (error) {
            console.error('Error loading revenue trends:', error);
        }
    }
    
    async loadCDRVolume(period = 'weekly') {
        try {
            const response = await fetch('/api/dashboard/kpis');
            const data = await response.json();
            
            const totalCDRs = parseInt(data.total_cdrs?.value?.replace(/,/g, '') || '86');
            const mockData = {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [{
                    label: 'CDR Volume',
                    data: [
                        Math.floor(totalCDRs * 0.12),
                        Math.floor(totalCDRs * 0.15),
                        Math.floor(totalCDRs * 0.18),
                        Math.floor(totalCDRs * 0.20),
                        Math.floor(totalCDRs * 0.16),
                        Math.floor(totalCDRs * 0.10),
                        Math.floor(totalCDRs * 0.09)
                    ],
                    backgroundColor: '#10b981'
                }]
            };
            
            this.renderChart('cdr-chart', 'bar', mockData);
        } catch (error) {
            console.error('Error loading CDR volume:', error);
        }
    }
    
    async loadNetworkPerformance(period = 'weekly') {
        try {
            const response = await fetch('/api/dashboard/kpis');
            const data = await response.json();
            
            const networkHealth = parseFloat(data.network_health?.value?.replace('%', '') || '85');
            const mockData = {
                labels: ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7'],
                datasets: [{
                    label: 'Network Health %',
                    data: [
                        networkHealth - 2,
                        networkHealth - 1,
                        networkHealth + 1,
                        networkHealth - 3,
                        networkHealth,
                        networkHealth + 2,
                        networkHealth - 1
                    ],
                    backgroundColor: '#f59e0b'
                }]
            };
            
            this.renderChart('network-chart', 'bar', mockData);
        } catch (error) {
            console.error('Error loading network performance:', error);
        }
    }
    
    async loadMediationJobs(period = 'weekly') {
        const mockData = {
            labels: ['Success', 'Failed', 'Pending'],
            datasets: [{
                data: [80, 12, 8],
                backgroundColor: ['#10b981', '#ef4444', '#f59e0b']
            }]
        };
        
        this.renderChart('mediation-chart', 'doughnut', mockData);
    }
    
    renderChart(canvasId, type, data) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) {
            console.error(`Canvas with id '${canvasId}' not found`);
            return;
        }
        
        const ctx = canvas.getContext('2d');
        
        if (this.charts && this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }
        
        if (!this.charts) {
            this.charts = {};
        }
        
        this.charts[canvasId] = new Chart(ctx, {
            type: type,
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: type === 'doughnut'
                    }
                },
                scales: type !== 'doughnut' ? {
                    y: {
                        beginAtZero: true
                    }
                } : {}
            }
        });
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Initializing Revenue Assurance Analytics Hub...');
    window.dashboard = new DashboardManager();
});

// Handle page visibility change to pause/resume auto-refresh
document.addEventListener('visibilitychange', () => {
    if (window.dashboard) {
        if (document.visibilityState === 'hidden') {
            window.dashboard.stopAutoRefresh();
        } else {
            window.dashboard.startAutoRefresh();
        }
    }
});

// Handle cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (window.dashboard) {
        window.dashboard.stopAutoRefresh();
    }
});