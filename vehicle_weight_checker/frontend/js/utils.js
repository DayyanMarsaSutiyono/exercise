// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// Get token from localStorage
function getToken() {
    return localStorage.getItem('token');
}

// Check if user is logged in
function isLoggedIn() {
    return !!getToken();
}

// Get user data from localStorage
function getUserData() {
    const data = localStorage.getItem('userData');
    return data ? JSON.parse(data) : null;
}

// Make API call
async function apiCall(endpoint, method = 'GET', data = null, token = null) {
    const url = `${API_BASE_URL}${endpoint}`;
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (token) {
        options.headers['Authorization'] = `Bearer ${token}`;
    } else if (getToken()) {
        options.headers['Authorization'] = `Bearer ${getToken()}`;
    }
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(url, options);
        const responseData = await response.json();
        
        if (!response.ok) {
            throw new Error(responseData.error || 'API Error');
        }
        
        return { success: true, data: responseData, status: response.status };
    } catch (error) {
        console.error('API Error:', error);
        return { success: false, error: error.message };
    }
}

// Show message
function showMessage(message, type = 'info') {
    const messageEl = document.getElementById('statusMessage');
    if (!messageEl) return;
    
    messageEl.textContent = message;
    messageEl.className = `status-message ${type}`;
    messageEl.style.display = 'block';
    
    if (type !== 'error') {
        setTimeout(() => {
            messageEl.style.display = 'none';
        }, 3000);
    }
}

// Format currency
function formatCurrency(value) {
    return new Intl.NumberFormat('id-ID', {
        style: 'currency',
        currency: 'IDR'
    }).format(value);
}

// Format date
function formatDate(dateString) {
    const options = { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(dateString).toLocaleDateString('id-ID', options);
}

// Format number
function formatNumber(num) {
    return new Intl.NumberFormat('id-ID').format(num);
}

// Truncate text
function truncateText(text, length = 50) {
    if (text.length > length) {
        return text.substring(0, length) + '...';
    }
    return text;
}

// Get user type badge
function getUserTypeBadge(userType) {
    if (userType === 'driver') {
        return 'Sopir';
    } else if (userType === 'public') {
        return 'Masyarakat Umum';
    }
    return userType;
}

// Get vehicle type label
function getVehicleTypeLabel(vehicleType) {
    const types = {
        'truck': 'Truk',
        'bus': 'Bus',
        'van': 'Van',
        'car': 'Mobil',
        'motorcycle': 'Motor'
    };
    return types[vehicleType] || vehicleType;
}

// Initialize leaflet map
function initializeMap(elementId) {
    const map = L.map(elementId).setView([-6.2088, 106.8456], 11);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);
    
    return map;
}

// Add route to map
function addRouteToMap(map, coordinates, routeName) {
    if (!coordinates || coordinates.length < 2) return;
    
    // Convert to Leaflet format
    const latLngs = coordinates.map(coord => [coord[0], coord[1]]);
    
    // Add polyline
    const polyline = L.polyline(latLngs, {
        color: 'blue',
        weight: 5,
        opacity: 0.7,
        dashArray: '5, 5'
    }).addTo(map);
    
    // Add markers
    const startMarker = L.circleMarker(latLngs[0], {
        color: 'green',
        radius: 8
    }).addTo(map).bindPopup(`Start: ${routeName}`);
    
    const endMarker = L.circleMarker(latLngs[latLngs.length - 1], {
        color: 'red',
        radius: 8
    }).addTo(map).bindPopup(`End: ${routeName}`);
    
    // Fit bounds
    map.fitBounds(polyline.getBounds());
    
    return { polyline, startMarker, endMarker };
}

// Clear map layers
function clearMapLayers(map) {
    map.eachLayer(layer => {
        if (layer instanceof L.Polyline || layer instanceof L.CircleMarker) {
            map.removeLayer(layer);
        }
    });
}
