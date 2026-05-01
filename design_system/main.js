/**
 * AgriAdvisor Pro — Earthy Organic Design System
 * Application Logic (JS Hub) v2.0
 */

const API_BASE_URL = 'http://localhost:8000';

// Global App State
const state = {
    selectedDistrict: 'Mandya',
    selectedCrop: 'paddy',
    lat: 12.5218,
    lon: 76.8951,
    language: 'en',
    apiStatus: 'checking'
};

/**
 * Initialize current page logic
 */
async function init() {
    console.log(" Initializing AgriAdvisor Hub...");
    
    // Check if API is live
    await checkApiStatus();

    // Determine current page and load relevant logic
    const path = window.location.pathname;
    const page = path.split("/").pop() || "index.html";

    setupGlobalListeners();

    if (page === "index.html" || page === "") {
        await initDashboard();
    } else if (page === "advisor.html") {
        initAdvisor();
    } else if (page === "market.html") {
        initMarket();
    }
}

/**
 * Global API Connectivity Check
 */
async function checkApiStatus() {
    try {
        const resp = await fetch(`${API_BASE_URL}/health`, { signal: AbortSignal.timeout(2000) });
        if (resp.ok) {
            state.apiStatus = 'online';
            console.log(" Backend API is Online.");
        }
    } catch (err) {
        state.apiStatus = 'offline';
        console.warn(" Backend API is Offline. Using simulation mode.");
    }
}

/**
 * DASHBOARD LOGIC (Home Page)
 */
async function initDashboard() {
    // 1. Load Dropdowns
    if (state.apiStatus === 'online') {
        await populateMetadata();
    } else {
        setupStaticSelectors();
    }
    
    // 2. Load Initial Data
    await refreshDashboard();
}

/**
 * ADVISOR LOGIC
 */
function initAdvisor() {
    const uploadInput = document.getElementById('crop-upload');
    if (uploadInput) {
        uploadInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                alert(`Simulating AI Analysis for: ${e.target.files[0].name}...`);
                // In a real scenario, this would POST to /advisor/predict
            }
        });
    }
}

/**
 * MARKET LOGIC
 */
async function initMarket() {
    if (state.apiStatus === 'online') {
        try {
            const resp = await fetch(`${API_BASE_URL}/market/intelligence?location=${state.selectedDistrict}&crop=${state.selectedCrop}`);
            if (resp.ok) {
                const data = await resp.json();
                const priceVal = document.querySelector('.card-value');
                if (priceVal) priceVal.innerText = `₹${data.apmc_price_inr_per_kg * 40}0`; // Scaling for demo
            }
        } catch (err) { console.error("Market fetch failed.", err); }
    }
}

/**
 * Populate Metadata via API
 */
async function populateMetadata() {
    try {
        const [geoResp, cropResp] = await Promise.all([
            fetch(`${API_BASE_URL}/metadata/geography`),
            fetch(`${API_BASE_URL}/metadata/crops`)
        ]);

        if (geoResp.ok && cropResp.ok) {
            const geodata = await geoResp.json();
            const crops = await cropResp.json();

            const distSelect = document.getElementById('district-select');
            const cropSelect = document.getElementById('crop-select');

            if (distSelect) {
                distSelect.innerHTML = Object.entries(geodata)
                    .map(([name, data]) => `<option value="${name}" data-lat="${data.lat}" data-lon="${data.lon}">${name}</option>`)
                    .join('');
                distSelect.value = state.selectedDistrict;
            }

            if (cropSelect) {
                cropSelect.innerHTML = crops
                    .map(crop => `<option value="${crop}">${crop.replace('_', ' ').toUpperCase()}</option>`)
                    .join('');
                cropSelect.value = state.selectedCrop;
            }
        }
    } catch (err) { console.error("Metadata population failed.", err); }
}

/**
 * Simulation Mode Selectors (If API Offline)
 */
function setupStaticSelectors() {
    const distSelect = document.getElementById('district-select');
    if (distSelect) {
        distSelect.addEventListener('change', (e) => {
            state.selectedDistrict = e.target.value;
            const opt = e.target.options[e.target.selectedIndex];
            state.lat = parseFloat(opt.getAttribute('data-lat') || 12.5);
            state.lon = parseFloat(opt.getAttribute('data-lon') || 76.9);
            refreshDashboard();
        });
    }
}

/**
 * Refresh Dashboard Metrics
 */
async function refreshDashboard() {
    if (state.apiStatus === 'online') {
        try {
            const url = `${API_BASE_URL}/ndvi-summary?location=${state.selectedDistrict}&lat=${state.lat}&lon=${state.lon}&crop=${state.selectedCrop}`;
            const resp = await fetch(url);
            if (resp.ok) {
                const data = await resp.json();
                document.getElementById('ndvi-value').innerText = data.latest_ndvi;
                document.getElementById('temp-value').innerText = `${data.temperature_c}°C`;
                document.getElementById('temp-footer').innerText = `Humidity: ${data.humidity}% | Rain: ${data.rainfall_mm}mm | ${data.description}`;
                return;
            }
        } catch (e) { console.error("Refresh failed.", e); }
    }
    
    // Simulation / Fallback Values
    console.log(" Using Simulated Data (Offline)");
    document.getElementById('ndvi-value').innerText = "0.76";
    document.getElementById('temp-value').innerText = "28.5°C";
}

/**
 * Global Listeners
 */
function setupGlobalListeners() {
    // Shared District/Crop change handlers
    document.getElementById('district-select')?.addEventListener('change', (e) => {
        state.selectedDistrict = e.target.value;
        const opt = e.target.options[e.target.selectedIndex];
        state.lat = parseFloat(opt.getAttribute('data-lat'));
        state.lon = parseFloat(opt.getAttribute('data-lon'));
        refreshDashboard();
    });

    document.getElementById('crop-select')?.addEventListener('change', (e) => {
        state.selectedCrop = e.target.value;
        refreshDashboard();
    });
}

// Start Main Logic
document.addEventListener('DOMContentLoaded', init);
