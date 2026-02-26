
const API_BASE_URL = '/api'; // Proxy is set up in vite.config.js

export const api = {
    // Health Check
    health: async () => {
        const res = await fetch(`${API_BASE_URL}/health`);
        return res.json();
    },

    // NDVI Summary
    getNDVISummary: async (location, lat, lon) => {
        const res = await fetch(`${API_BASE_URL}/ndvi-summary?location=${location}&lat=${lat}&lon=${lon}`);
        return res.json();
    },

    // Main Advisor (7-Module System)
    getAdvisorPrediction: async (formData) => {
        const res = await fetch(`${API_BASE_URL}/advisor/predict`, {
            method: 'POST',
            body: formData, // Expects FormData for file upload support
        });
        return res.json();
    },

    // Geospatial Risk
    getGeospatialRisk: async (data) => {
        const res = await fetch(`${API_BASE_URL}/geospatial/risk`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        return res.json();
    },

    // Voice Assistant
    voiceAssistant: async (data) => {
        const res = await fetch(`${API_BASE_URL}/assistant/voice`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        return res.json();
    }
};
