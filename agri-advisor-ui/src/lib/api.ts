const API_BASE_URL = 'http://localhost:8000';

/**
 * Fetch with automatic retry + exponential backoff.
 * Retries on network failures (backend not yet ready) and 503 responses.
 */
async function fetchWithRetry(
    url: string,
    options?: RequestInit,
    maxRetries = 4,
    baseDelayMs = 1000
): Promise<Response> {
    for (let attempt = 0; attempt <= maxRetries; attempt++) {
        try {
            const response = await fetch(url, options);
            // Retry on 503 (service unavailable / models still loading)
            if (response.status === 503 && attempt < maxRetries) {
                const delay = baseDelayMs * Math.pow(2, attempt);
                console.warn(`[AgriAPI] Backend warming up (503). Retrying in ${delay}ms... (attempt ${attempt + 1}/${maxRetries})`);
                await new Promise(r => setTimeout(r, delay));
                continue;
            }
            return response;
        } catch (err) {
            if (attempt < maxRetries) {
                const delay = baseDelayMs * Math.pow(2, attempt);
                console.warn(`[AgriAPI] Network error. Retrying in ${delay}ms... (attempt ${attempt + 1}/${maxRetries})`, err);
                await new Promise(r => setTimeout(r, delay));
            } else {
                throw err;
            }
        }
    }
    throw new Error('Max retries exceeded');
}

export async function fetchMetadataGeography() {
    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/metadata/geography`);
        if (!response.ok) throw new Error('Failed to fetch geography');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function fetchMetadataCrops() {
    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/metadata/crops`);
        if (!response.ok) throw new Error('Failed to fetch crops');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function fetchNDVISummary(lat: number, lon: number, location: string, crop: string = "Paddy") {
    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/ndvi-summary?lat=${lat}&lon=${lon}&location=${encodeURIComponent(location)}&crop=${encodeURIComponent(crop)}`);
        if (!response.ok) throw new Error('Failed to fetch NDVI');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function predictDisease(imageFile: File, context: any) {
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('crop_type', context.cropType || 'Tomato');
    formData.append('location', context.location || 'Default');
    formData.append('growth_stage', context.growthStage || 'Vegetative');
    formData.append('symptoms_or_image_description', 'Image upload for diagnosis');
    formData.append('language', 'en');

    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/advisor/predict`, {
            method: 'POST',
            body: formData,
        }, 6, 2000);
        if (!response.ok) throw new Error('Failed to predict');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function askAgriBot(query: string, context: any) {
    const formData = new FormData();
    formData.append('symptoms_or_image_description', query);
    formData.append('crop_type', context.cropType || 'General');
    formData.append('location', context.location || 'General');
    formData.append('growth_stage', context.growthStage || 'Vegetative');
    formData.append('language', 'en');

    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/advisor/predict`, {
            method: 'POST',
            body: formData,
        }, 6, 2000);
        if (!response.ok) throw new Error('Failed to get bot response');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function fetchAnalyticsData() {
    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/analytics/data`);
        if (!response.ok) throw new Error('Failed to fetch analytics');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function fetchMarketIntelligence(location: string, crop: string) {
    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/market/intelligence?location=${location}&crop=${crop}`);
        if (!response.ok) throw new Error('Failed to fetch market');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}

export async function fetchCommunityFeed() {
    try {
        const response = await fetchWithRetry(`${API_BASE_URL}/community/feed`);
        if (!response.ok) throw new Error('Failed to fetch community');
        return await response.json();
    } catch (error) {
        console.error(error);
        return null;
    }
}
