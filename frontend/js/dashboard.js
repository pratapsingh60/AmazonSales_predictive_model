// State management
let state = {
    dataLoaded: false,
    forecastGenerated: false,
    metrics: null,
    forecast: null,
    trends: null,
    isLoading: false
};

const API_BASE = '/api';

// DOM Elements
const uploadStatus = document.getElementById('uploadStatus');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('📊 Dashboard initialized');
    console.log('📦 Plotly available:', typeof Plotly !== 'undefined');
    console.log('📦 Plotly version:', typeof Plotly !== 'undefined' ? Plotly.version : 'Not loaded');
    
    setupUploadHandlers();
    setupExportHandler();
    
    // Auto-load data and generate forecast
    autoLoadAndGenerate();
});

// Auto-load data and generate forecast
async function autoLoadAndGenerate() {
    try {
        showStatus('🔄 Loading data and generating forecast...', 'info');
        state.isLoading = true;
        
        const statusResponse = await fetch(`${API_BASE}/load-status`);
        if (!statusResponse.ok) throw new Error('Failed to check data status');
        
        const status = await statusResponse.json();
        console.log('📊 Data status:', status);
        
        if (status.data_loaded) {
            showStatus(`✅ Data loaded! ${status.records_loaded} records. Generating forecast...`, 'success');
            state.dataLoaded = true;
            
            await loadMetrics();
            await generateForecast();
            
            state.isLoading = false;
        } else {
            showStatus('📁 No data found. Please upload a CSV file.', 'info');
            document.getElementById('upload-section').style.display = 'block';
            state.isLoading = false;
        }
    } catch (error) {
        console.error('Auto-load error:', error);
        showStatus('⚠️ Error loading data: ' + error.message, 'error');
        document.getElementById('upload-section').style.display = 'block';
        state.isLoading = false;
    }
}

// Upload Handlers
function setupUploadHandlers() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const uploadBtn = document.getElementById('uploadBtn');
    
    if (uploadArea) {
        uploadArea.addEventListener('click', () => fileInput.click());
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#667eea';
        });
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.style.borderColor = '#d1d5db';
        });
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#d1d5db';
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileUpload(files[0]);
            }
        });
    }
    
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileUpload(e.target.files[0]);
            }
        });
    }
    
    if (uploadBtn) {
        uploadBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            fileInput.click();
        });
    }
}

async function handleFileUpload(file) {
    if (!file.name.endsWith('.csv')) {
        showStatus('Please upload a CSV file', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    showStatus('Uploading and processing data...', 'info');
    state.isLoading = true;
    
    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.text();
            throw new Error(error || 'Upload failed');
        }
        
        const data = await response.json();
        showStatus(`✅ Data uploaded successfully! ${data.records_loaded} records loaded.`, 'success');
        state.dataLoaded = true;
        
        await loadMetrics();
        await generateForecast();
        
        state.isLoading = false;
        
    } catch (error) {
        console.error('Upload error:', error);
        showStatus(`❌ Error: ${error.message}`, 'error');
        state.isLoading = false;
    }
}

// Metrics Loading
async function loadMetrics() {
    try {
        console.log('📊 Loading metrics...');
        const response = await fetch(`${API_BASE}/metrics`);
        if (!response.ok) {
            const error = await response.text();
            throw new Error(error || 'Failed to load metrics');
        }
        
        const metrics = await response.json();
        state.metrics = metrics;
        console.log('✅ Metrics loaded:', metrics);
        
        document.getElementById('totalRevenue').textContent = formatCurrency(metrics.total_revenue);
        document.getElementById('bestState').textContent = metrics.top_state;
        document.getElementById('bestCategory').textContent = metrics.top_category;
        
        document.getElementById('kpi-section').style.display = 'block';
        
    } catch (error) {
        console.error('Error loading metrics:', error);
        showStatus('Error loading metrics: ' + error.message, 'error');
    }
}

// Forecast Generation
async function generateForecast() {
    try {
        console.log('🔮 Generating forecast...');
        
        document.getElementById('charts-section').style.display = 'block';
        
        const chartIds = ['salesTrendChart', 'forecastChart', 'categoryChart', 'stateChart'];
        chartIds.forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.innerHTML = '<div class="spinner"></div>';
                element.style.display = 'block';
            }
        });
        
        const response = await fetch(`${API_BASE}/forecast`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        console.log('📡 Forecast response status:', response.status);
        
        if (!response.ok) {
            const error = await response.text();
            throw new Error(error || 'Forecast generation failed');
        }
        
        const forecast = await response.json();
        state.forecast = forecast;
        state.forecastGenerated = true;
        
        console.log('✅ Forecast received!');
        console.log('📊 Forecast data:', {
            total_2025: forecast.total_revenue_2025,
            predicted_2026: forecast.predicted_revenue_2026,
            forecast_data_length: forecast.forecast_data ? forecast.forecast_data.length : 0,
            categories: Object.keys(forecast.category_forecasts || {}).length,
            states: Object.keys(forecast.state_forecasts || {}).length
        });
        
        // Update KPIs
        const predictedRevenue = forecast.predicted_revenue_2026 || 0;
        document.getElementById('predictedRevenue').textContent = formatCurrency(predictedRevenue);
        
        const total2025 = forecast.total_revenue_2025 || 1;
        const growth = ((predictedRevenue - total2025) / total2025) * 100;
        const growthEl = document.getElementById('revenueGrowth');
        growthEl.textContent = `${growth.toFixed(1)}%`;
        growthEl.style.color = growth >= 0 ? '#48bb78' : '#e53e3e';
        
        const confidence = calculateConfidence(forecast);
        document.getElementById('forecastConfidence').textContent = `${confidence}%`;
        
        // Render charts
        console.log('📊 Rendering charts...');
        renderSalesTrendChart(forecast);
        renderForecastChart(forecast);
        renderCategoryChart(forecast);
        renderStateChart(forecast);
        
        // Load trends and risks
        await loadTrendsAndRisks();
        
        document.getElementById('exportSection').style.display = 'block';
        
        showStatus('✅ Forecast complete! Dashboard is ready.', 'success');
        
    } catch (error) {
        console.error('❌ Error generating forecast:', error);
        document.getElementById('forecastChart').innerHTML = 
            `<p style="color: #e53e3e; text-align: center; padding: 2rem;">⚠️ Error: ${error.message}</p>`;
        showStatus('Error generating forecast: ' + error.message, 'error');
    }
}

// ============================================================
// CHART RENDERING FUNCTIONS - FIXED FOR DATA FORMAT
// ============================================================

function renderSalesTrendChart(forecast) {
    const chartDiv = document.getElementById('salesTrendChart');
    if (!chartDiv) {
        console.error('❌ salesTrendChart element not found');
        return;
    }

    if (typeof Plotly === 'undefined') {
        chartDiv.innerHTML = '<p style="color: #e53e3e; text-align: center; padding: 2rem;">⚠️ Plotly library not loaded</p>';
        return;
    }

    // Use the dedicated historical series (2025 actuals) sent from backend
    const historicalRaw = forecast.historical_data || [];
    // Use forecast_data for the 2026 predicted line
    const forecastRaw = (forecast.forecast_data || []).filter(d => {
        const ds = d.ds || '';
        return parseInt(ds.substring(0, 4)) === 2026;
    });

    console.log('📊 Sales trend — historical:', historicalRaw.length, 'forecast:', forecastRaw.length);

    if (historicalRaw.length === 0 && forecastRaw.length === 0) {
        chartDiv.innerHTML = '<p style="text-align: center; color: #718096; padding: 2rem;">No sales trend data available</p>';
        return;
    }

    const normaliseDate = d => {
        let ds = d.ds || d.date || '';
        if (ds.includes('T')) ds = ds.split('T')[0];
        return ds;
    };

    try {
        const traces = [];

        if (historicalRaw.length > 0) {
            traces.push({
                x: historicalRaw.map(normaliseDate),
                y: historicalRaw.map(d => d.yhat || d.y || d.value || 0),
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Actual (2025)',
                line: { color: '#667eea', width: 3 },
                marker: { size: 6, color: '#667eea' }
            });
        }

        if (forecastRaw.length > 0) {
            traces.push({
                x: forecastRaw.map(normaliseDate),
                y: forecastRaw.map(d => d.yhat || d.value || 0),
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Forecast (2026)',
                line: { color: '#48bb78', width: 3, dash: 'dash' },
                marker: { size: 8, color: '#48bb78' }
            });
        }

        const layout = {
            title: 'Monthly Sales Trend',
            xaxis: { title: 'Date', tickangle: -45 },
            yaxis: { title: 'Revenue (₹)', tickformat: ',.0f', hoverformat: ',.0f' },
            hovermode: 'x unified',
            margin: { l: 80, r: 30, t: 40, b: 80 },
            legend: { orientation: 'h', y: 1.05 },
            responsive: true,
            template: 'plotly_white',
            height: 400
        };

        Plotly.newPlot('salesTrendChart', traces, layout);
        console.log('✅ Sales trend chart rendered with', traces.length, 'traces');

    } catch (error) {
        console.error('❌ Error rendering sales trend chart:', error);
        chartDiv.innerHTML = `<p style="color: #e53e3e; text-align: center; padding: 2rem;">Error: ${error.message}</p>`;
    }
}

function renderForecastChart(forecast) {
    const chartDiv = document.getElementById('forecastChart');
    if (!chartDiv) {
        console.error('❌ forecastChart element not found');
        return;
    }
    
    if (typeof Plotly === 'undefined') {
        chartDiv.innerHTML = '<p style="color: #e53e3e; text-align: center; padding: 2rem;">⚠️ Plotly library not loaded</p>';
        return;
    }
    
    let allData = forecast.forecast_data || [];
    
    if (!Array.isArray(allData) || allData.length === 0) {
        chartDiv.innerHTML = '<p style="text-align: center; color: #718096; padding: 2rem;">No forecast data available</p>';
        return;
    }
    
    // Filter for 2026 data
    const data = allData.filter(d => {
        const dateStr = d.ds || d.date || '';
        const year = dateStr.includes('T') ? parseInt(dateStr.substring(0, 4)) : parseInt(dateStr.substring(0, 4));
        return year === 2026;
    });
    
    console.log('📊 Forecast data for 2026:', data.length, 'points');
    
    if (data.length === 0) {
        chartDiv.innerHTML = '<p style="text-align: center; color: #718096; padding: 2rem;">No 2026 forecast data available</p>';
        return;
    }
    
    try {
        const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        const monthLabels = months.slice(0, data.length);
        
        const trace = {
            x: monthLabels,
            y: data.map(d => d.yhat || d.value || 0),
            type: 'bar',
            name: 'Monthly Forecast',
            marker: {
                color: data.map(d => {
                    const value = d.yhat || d.value || 0;
                    if (value > 5000000) return '#48bb78';
                    if (value > 3000000) return '#ed8936';
                    if (value > 1000000) return '#4299e1';
                    return '#a0aec0';
                })
            },
            text: data.map(d => formatCurrency(d.yhat || d.value || 0)),
            textposition: 'outside',
            textfont: { size: 10 }
        };
        
        const layout = {
            title: 'Monthly Forecast 2026',
            xaxis: { 
                title: 'Month',
                tickangle: 0
            },
            yaxis: { 
                title: 'Revenue (₹)',
                tickformat: ',.0f',
                hoverformat: ',.0f'
            },
            margin: { l: 80, r: 30, t: 40, b: 50 },
            responsive: true,
            template: 'plotly_white',
            height: 400
        };
        
        Plotly.newPlot('forecastChart', [trace], layout);
        console.log('✅ Forecast bar chart rendered');
        
    } catch (error) {
        console.error('❌ Error rendering forecast chart:', error);
        chartDiv.innerHTML = `<p style="color: #e53e3e; text-align: center; padding: 2rem;">Error: ${error.message}</p>`;
    }
}

function renderCategoryChart(forecast) {
    const chartDiv = document.getElementById('categoryChart');
    if (!chartDiv) {
        console.error('❌ categoryChart element not found');
        return;
    }
    
    if (typeof Plotly === 'undefined') {
        chartDiv.innerHTML = '<p style="color: #e53e3e; text-align: center; padding: 2rem;">⚠️ Plotly library not loaded</p>';
        return;
    }
    
    const categories = forecast.category_forecasts || {};
    const data = Object.entries(categories).map(([name, value]) => ({
        name: name,
        value: value.total_2026 || 0
    }));
    
    console.log('📊 Categories with data:', data.length);
    
    if (data.length === 0) {
        chartDiv.innerHTML = '<p style="text-align: center; color: #718096; padding: 2rem;">No category forecast available</p>';
        return;
    }
    
    try {
        data.sort((a, b) => b.value - a.value);
        const topData = data.slice(0, 8);
        
        const trace = {
            labels: topData.map(d => d.name),
            values: topData.map(d => Math.max(d.value, 0.1)),
            type: 'pie',
            hole: 0.4,
            textinfo: 'label+percent',
            textposition: 'auto',
            marker: {
                colors: ['#667eea', '#764ba2', '#48bb78', '#ed8936', '#4299e1', '#9f7aea', '#38b2ac', '#f6ad55']
            }
        };
        
        const layout = {
            title: 'Category Forecast 2026',
            margin: { l: 20, r: 20, t: 40, b: 20 },
            height: 400,
            responsive: true,
            template: 'plotly_white'
        };
        
        Plotly.newPlot('categoryChart', [trace], layout);
        console.log('✅ Category pie chart rendered with', topData.length, 'categories');
        
    } catch (error) {
        console.error('❌ Error rendering category chart:', error);
        chartDiv.innerHTML = `<p style="color: #e53e3e; text-align: center; padding: 2rem;">Error: ${error.message}</p>`;
    }
}

function renderStateChart(forecast) {
    const chartDiv = document.getElementById('stateChart');
    if (!chartDiv) {
        console.error('❌ stateChart element not found');
        return;
    }
    
    if (typeof Plotly === 'undefined') {
        chartDiv.innerHTML = '<p style="color: #e53e3e; text-align: center; padding: 2rem;">⚠️ Plotly library not loaded</p>';
        return;
    }
    
    const states = forecast.state_forecasts || {};
    const data = Object.entries(states)
        .sort((a, b) => (b[1].total_2026 || 0) - (a[1].total_2026 || 0))
        .slice(0, 10);
    
    console.log('📊 States with data:', data.length);
    
    if (data.length === 0) {
        chartDiv.innerHTML = '<p style="text-align: center; color: #718096; padding: 2rem;">No state forecast available</p>';
        return;
    }
    
    try {
        const colors = ['#667eea', '#764ba2', '#48bb78', '#ed8936', '#4299e1', 
                       '#9f7aea', '#38b2ac', '#f6ad55', '#fc8181', '#68d391'];
        
        const trace = {
            y: data.map(d => d[0]),
            x: data.map(d => d[1].total_2026 || 0),
            type: 'bar',
            orientation: 'h',
            marker: {
                color: data.map((_, i) => colors[i % colors.length])
            },
            text: data.map(d => formatCurrency(d[1].total_2026 || 0)),
            textposition: 'outside',
            textfont: { size: 11 }
        };
        
        const layout = {
            title: 'Top 10 States by Revenue 2026',
            xaxis: { 
                title: 'Revenue (₹)',
                tickformat: ',.0f',
                hoverformat: ',.0f'
            },
            yaxis: { 
                title: 'State',
                automargin: true
            },
            margin: { l: 130, r: 30, t: 40, b: 50 },
            height: 400,
            responsive: true,
            template: 'plotly_white'
        };
        
        Plotly.newPlot('stateChart', [trace], layout);
        console.log('✅ State bar chart rendered with', data.length, 'states');
        
    } catch (error) {
        console.error('❌ Error rendering state chart:', error);
        chartDiv.innerHTML = `<p style="color: #e53e3e; text-align: center; padding: 2rem;">Error: ${error.message}</p>`;
    }
}

// ============================================================
// TRENDS AND RISKS
// ============================================================

async function loadTrendsAndRisks() {
    try {
        console.log('⚠️ Loading trends and risks...');
        const response = await fetch(`${API_BASE}/trends`);
        if (!response.ok) {
            const error = await response.text();
            throw new Error(error || 'Failed to load trends');
        }
        
        const data = await response.json();
        state.trends = data;
        console.log('✅ Trends loaded:', data);
        
        const risksList = document.getElementById('risks');
        if (risksList) {
            risksList.innerHTML = '';
            if (data.risks && data.risks.length > 0) {
                data.risks.slice(0, 10).forEach(risk => {
                    const li = document.createElement('li');
                    li.className = `risk-item ${(risk.severity || 'low').toLowerCase()}`;
                    li.innerHTML = `
                        <strong>${risk.type || 'Risk'}</strong><br>
                        ${formatRiskDetail(risk)}
                        <span style="display: inline-block; margin-top: 0.25rem; padding: 0.25rem 0.5rem; 
                            background: ${getSeverityColor(risk.severity || 'medium')}; 
                            color: white; border-radius: 4px; font-size: 0.75rem;">
                            ${risk.severity || 'Medium'}
                        </span>
                    `;
                    risksList.appendChild(li);
                });
            } else {
                risksList.innerHTML = '<li style="color: #48bb78; padding: 1rem;">✅ No risks identified</li>';
            }
        }
        
        const trendsList = document.getElementById('trends');
        if (trendsList) {
            trendsList.innerHTML = '';
            if (data.trends && data.trends.length > 0) {
                data.trends.slice(0, 10).forEach(trend => {
                    const li = document.createElement('li');
                    li.innerHTML = `
                        <strong>${trend.type || 'Trend'}</strong><br>
                        ${formatTrendDetail(trend)}
                        <span style="display: inline-block; margin-top: 0.25rem; padding: 0.25rem 0.5rem; 
                            background: #48bb78; color: white; border-radius: 4px; font-size: 0.75rem;">
                            🚀 Opportunity
                        </span>
                    `;
                    trendsList.appendChild(li);
                });
            } else {
                trendsList.innerHTML = '<li style="color: #718096; padding: 1rem;">No trends identified</li>';
            }
        }
        
        const recommendationsList = document.getElementById('recommendationsList');
        if (recommendationsList) {
            recommendationsList.innerHTML = '';
            if (data.recommendations && data.recommendations.length > 0) {
                data.recommendations.forEach(rec => {
                    const li = document.createElement('li');
                    li.textContent = rec;
                    recommendationsList.appendChild(li);
                });
            } else {
                recommendationsList.innerHTML = '<li style="color: #718096; padding: 1rem;">No recommendations available</li>';
            }
        }
        
        document.getElementById('risk-section').style.display = 'block';
        
    } catch (error) {
        console.error('Error loading trends:', error);
    }
}

// ============================================================
// EXPORT HANDLER
// ============================================================

function setupExportHandler() {
    const exportBtn = document.getElementById('exportBtn');
    if (exportBtn) {
        exportBtn.addEventListener('click', async () => {
            try {
                const response = await fetch(`${API_BASE}/export/forecast`);
                if (!response.ok) {
                    const error = await response.text();
                    throw new Error(error || 'Export failed');
                }
                
                const data = await response.json();
                const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `forecast_${new Date().toISOString().slice(0, 10)}.json`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
                
                showStatus('✅ Forecast data exported successfully!', 'success');
            } catch (error) {
                console.error('Error exporting:', error);
                alert('Failed to export forecast data: ' + error.message);
            }
        });
    }
}

// ============================================================
// UTILITY FUNCTIONS
// ============================================================

function formatCurrency(value) {
    if (!value || value === 0) return '₹0';
    if (value >= 10000000) {
        return `₹${(value / 10000000).toFixed(1)}Cr`;
    } else if (value >= 100000) {
        return `₹${(value / 100000).toFixed(1)}L`;
    } else if (value >= 1000) {
        return `₹${(value / 1000).toFixed(1)}K`;
    }
    return `₹${Math.round(value).toLocaleString()}`;
}

function showStatus(message, type) {
    const uploadStatus = document.getElementById('uploadStatus');
    if (uploadStatus) {
        uploadStatus.textContent = message;
        uploadStatus.className = `status-message ${type}`;
    }
}

function calculateConfidence(forecast) {
    let score = 70;
    
    if (forecast.metrics && forecast.metrics.R2) {
        const r2 = Math.min(Math.max(forecast.metrics.R2, 0), 1);
        score += (r2 * 20);
    }
    
    if (forecast.category_forecasts && Object.keys(forecast.category_forecasts).length > 5) {
        score += 5;
    }
    
    if (forecast.state_forecasts && Object.keys(forecast.state_forecasts).length > 10) {
        score += 5;
    }
    
    return Math.min(Math.round(score), 95);
}

function formatRiskDetail(risk) {
    if (risk.category) return `Category: ${risk.category}, Growth: ${risk.growth_rate?.toFixed(1) || 'N/A'}%`;
    if (risk.state) return `State: ${risk.state}, Growth: ${risk.growth_rate?.toFixed(1) || 'N/A'}%`;
    if (risk.product) return `Product: ${risk.product}, Return Rate: ${risk.return_rate?.toFixed(1) || 'N/A'}%`;
    if (risk.month) return `Month: ${risk.month}, Revenue vs Avg: ${risk.revenue_vs_avg?.toFixed(1) || 'N/A'}%`;
    if (risk.concentration_pct) return `Category: ${risk.category}, Concentration: ${risk.concentration_pct?.toFixed(1) || 'N/A'}%`;
    return JSON.stringify(risk);
}

function formatTrendDetail(trend) {
    if (trend.category) return `Category: ${trend.category}, Growth: ${trend.growth_rate?.toFixed(1) || 'N/A'}%`;
    if (trend.state) return `State: ${trend.state}, Growth: ${trend.growth_rate?.toFixed(1) || 'N/A'}%`;
    return JSON.stringify(trend);
}

function getSeverityColor(severity) {
    switch((severity || 'medium').toLowerCase()) {
        case 'high': return '#e53e3e';
        case 'medium': return '#ed8936';
        case 'low': return '#48bb78';
        default: return '#718096';
    }
}

console.log('✅ Dashboard JavaScript loaded successfully');
console.log('📍 API Base URL:', API_BASE);
console.log('📦 Plotly available:', typeof Plotly !== 'undefined');