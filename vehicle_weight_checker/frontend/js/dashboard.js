// Dashboard functions
let currentUser = null;
let currentMap = null;
let selectedVehicles = [];

document.addEventListener('DOMContentLoaded', function() {
    // Check if logged in
    if (!isLoggedIn()) {
        window.location.href = '../index.html';
        return;
    }
    
    // Initialize
    initializeDashboard();
    setupEventListeners();
    loadDashboardData();
});

function setupEventListeners() {
    // Page navigation
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            if (!this.classList.contains('logout')) {
                e.preventDefault();
                const page = this.getAttribute('data-page');
                navigateToPage(page);
            }
        });
    });
    
    // Tab buttons for check weight
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const method = this.getAttribute('data-method');
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            document.querySelectorAll('.check-method').forEach(m => m.classList.remove('active'));
            document.getElementById(method + 'Method').classList.add('active');
        });
    });
    
    // Check weight form
    document.getElementById('checkVehicleForm').addEventListener('submit', handleCheckWeight);
    document.getElementById('checkPlateForm').addEventListener('submit', handleCheckByPlate);
    
    // Add vehicle form
    document.getElementById('addVehicleForm').addEventListener('submit', handleAddVehicle);
    
    // Profile form
    document.getElementById('profileForm').addEventListener('submit', handleUpdateProfile);
}

function initializeDashboard() {
    const userData = getUserData();
    currentUser = userData;
    
    // Update header
    document.getElementById('userName').textContent = userData.name;
    document.getElementById('userType').textContent = getUserTypeBadge(userData.user_type);
    
    // Hide vehicle menu for public users
    if (userData.user_type === 'public') {
        document.getElementById('vehicleMenu').style.display = 'none';
    }
}

async function loadDashboardData() {
    navigateToPage('dashboard');
    
    // Load dashboard stats
    const vehiclesResult = await apiCall('/vehicles');
    const checksResult = await apiCall('/checks/my-checks');
    const routesResult = await apiCall('/routes');
    const statsResult = await apiCall('/checks/statistics');
    
    if (vehiclesResult.success) {
        document.getElementById('totalVehicles').textContent = vehiclesResult.data.total || 0;
    }
    
    if (checksResult.success) {
        document.getElementById('totalChecks').textContent = checksResult.data.total || 0;
    }
    
    if (routesResult.success) {
        document.getElementById('safeRoutesCount').textContent = routesResult.data.total || 0;
    }
    
    if (statsResult.success) {
        document.getElementById('overloadCount').textContent = statsResult.data.overload_count || 0;
    }
    
    // Load recent checks
    if (checksResult.success && checksResult.data.checks) {
        loadRecentChecks(checksResult.data.checks.slice(0, 5));
    }
}

function loadRecentChecks(checks) {
    const container = document.getElementById('recentChecksList');
    container.innerHTML = '';
    
    if (checks.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #7f8c8d;">Belum ada pemeriksaan</p>';
        return;
    }
    
    checks.forEach(check => {
        const item = document.createElement('div');
        item.className = 'recent-check-item';
        
        const statusClass = check.status === 'overload' ? 'overload' : 'normal';
        const statusText = check.status === 'overload' ? 'OVERLOAD' : 'NORMAL';
        
        item.innerHTML = `
            <div>
                <strong>${check.location}</strong>
                <p style="font-size: 12px; color: #7f8c8d;">${formatDate(check.timestamp)}</p>
            </div>
            <span class="history-status ${statusClass}">${statusText}</span>
        `;
        
        container.appendChild(item);
    });
}

function navigateToPage(page) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    
    // Show selected page
    const pageEl = document.getElementById(page + 'Page');
    if (pageEl) {
        pageEl.classList.add('active');
    }
    
    // Update nav
    document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
    const activeLink = document.querySelector(`[data-page="${page}"]`);
    if (activeLink) {
        activeLink.classList.add('active');
    }
    
    // Load page-specific data
    if (page === 'vehicles') {
        loadVehicles();
    } else if (page === 'check') {
        loadCheckPage();
    } else if (page === 'routes') {
        loadRoutesPage();
    } else if (page === 'history') {
        loadHistoryPage();
    } else if (page === 'profile') {
        loadProfilePage();
    }
}

// ========== VEHICLES PAGE ==========
async function loadVehicles() {
    const result = await apiCall('/vehicles');
    
    if (!result.success) {
        showMessage('Gagal memuat kendaraan', 'error');
        return;
    }
    
    const container = document.getElementById('vehiclesList');
    container.innerHTML = '';
    
    if (result.data.vehicles.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #7f8c8d;">Belum ada kendaraan terdaftar</p>';
        return;
    }
    
    result.data.vehicles.forEach(vehicle => {
        const card = document.createElement('div');
        card.className = 'vehicle-card';
        
        const lastCheck = vehicle.last_check ? formatDate(vehicle.last_check) : 'Belum diperiksa';
        
        card.innerHTML = `
            <div class="vehicle-card-header">
                <h3>${vehicle.plate_number}</h3>
                <span class="vehicle-badge">${getVehicleTypeLabel(vehicle.vehicle_type)}</span>
            </div>
            <div class="vehicle-info">
                <div class="vehicle-info-row">
                    <label>Merek:</label>
                    <span>${vehicle.brand}</span>
                </div>
                <div class="vehicle-info-row">
                    <label>Tahun:</label>
                    <span>${vehicle.year}</span>
                </div>
                <div class="vehicle-info-row">
                    <label>Kapasitas Berat:</label>
                    <span>${formatNumber(vehicle.capacity_weight)} kg</span>
                </div>
                <div class="vehicle-info-row">
                    <label>Total Pemeriksaan:</label>
                    <span>${vehicle.check_count}</span>
                </div>
                <div class="vehicle-info-row">
                    <label>Pemeriksaan Terakhir:</label>
                    <span>${lastCheck}</span>
                </div>
                <div class="vehicle-info-row">
                    <label>Status:</label>
                    <span>${vehicle.status === 'active' ? 'Aktif' : 'Tidak Aktif'}</span>
                </div>
            </div>
        `;
        
        container.appendChild(card);
    });
    
    // Load vehicle options for check page
    loadVehicleSelectOptions(result.data.vehicles);
}

function loadVehicleSelectOptions(vehicles) {
    const select = document.getElementById('vehicleSelect');
    select.innerHTML = '<option value="">-- Pilih Kendaraan --</option>';
    
    vehicles.forEach(vehicle => {
        const option = document.createElement('option');
        option.value = vehicle._id;
        option.textContent = `${vehicle.plate_number} - ${vehicle.brand}`;
        select.appendChild(option);
    });
    
    // Add change listener
    select.addEventListener('change', function() {
        if (this.value) {
            const vehicle = vehicles.find(v => v._id === this.value);
            if (vehicle) {
                document.getElementById('capacityDisplay').innerHTML = `
                    <strong>Kapasitas Kendaraan:</strong> ${formatNumber(vehicle.capacity_weight)} kg
                `;
            }
        }
    });
}

function openVehicleModal() {
    document.getElementById('vehicleModal').classList.add('show');
}

function closeVehicleModal() {
    document.getElementById('vehicleModal').classList.remove('show');
    document.getElementById('addVehicleForm').reset();
}

async function handleAddVehicle(e) {
    e.preventDefault();
    
    const data = {
        plate_number: document.getElementById('plateNumber').value.toUpperCase(),
        vehicle_type: document.getElementById('vehicleType').value,
        brand: document.getElementById('brand').value,
        year: parseInt(document.getElementById('year').value),
        capacity_weight: parseFloat(document.getElementById('capacity').value)
    };
    
    const result = await apiCall('/vehicles/register', 'POST', data);
    
    if (result.success) {
        showMessage('Kendaraan berhasil ditambahkan', 'success');
        closeVehicleModal();
        loadVehicles();
    } else {
        showMessage(result.error || 'Gagal menambahkan kendaraan', 'error');
    }
}

// ========== CHECK WEIGHT PAGE ==========
async function loadCheckPage() {
    const result = await apiCall('/vehicles');
    if (result.success) {
        loadVehicleSelectOptions(result.data.vehicles);
    }
}

async function handleCheckWeight(e) {
    e.preventDefault();
    
    const vehicleId = document.getElementById('vehicleSelect').value;
    const actualWeight = parseFloat(document.getElementById('actualWeight').value);
    const location = document.getElementById('checkLocation').value;
    
    if (!vehicleId) {
        showMessage('Pilih kendaraan terlebih dahulu', 'error');
        return;
    }
    
    const result = await apiCall(`/checks/vehicle/${vehicleId}`, 'POST', {
        actual_weight: actualWeight,
        location: location
    });
    
    if (result.success) {
        displayCheckResult(result.data);
    } else {
        showMessage(result.error || 'Pemeriksaan gagal', 'error');
    }
}

async function handleCheckByPlate(e) {
    e.preventDefault();
}

async function searchVehicleByPlate() {
    const plate = document.getElementById('plateInput').value.toUpperCase();
    
    if (!plate) {
        showMessage('Masukkan nomor plat', 'error');
        return;
    }
    
    const result = await apiCall(`/vehicles/search/${plate}`);
    
    if (result.success) {
        const vehicle = result.data.vehicle;
        const resultDiv = document.getElementById('plateSearchResult');
        
        resultDiv.innerHTML = `
            <div class="vehicle-capacity-display">
                <strong>${vehicle.plate_number}</strong> - ${vehicle.brand} ${vehicle.year}<br>
                <small>${getVehicleTypeLabel(vehicle.vehicle_type)}</small><br>
                Kapasitas: ${formatNumber(vehicle.capacity_weight)} kg
            </div>
            <form id="checkPlateWeightForm">
                <div class="form-group">
                    <label for="plateActualWeight">Berat Actual (kg):</label>
                    <input type="number" id="plateActualWeight" min="0" step="0.01" required>
                </div>
                <div class="form-group">
                    <label for="plateCheckLocation">Lokasi Pemeriksaan:</label>
                    <input type="text" id="plateCheckLocation" placeholder="Nama jalan/lokasi" required>
                </div>
                <button type="submit" class="btn btn-primary">Lakukan Pemeriksaan</button>
            </form>
        `;
        
        document.getElementById('checkPlateWeightForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const actualWeight = parseFloat(document.getElementById('plateActualWeight').value);
            const location = document.getElementById('plateCheckLocation').value;
            
            const checkResult = await apiCall(`/checks/plate/${plate}/check`, 'POST', {
                actual_weight: actualWeight,
                location: location
            });
            
            if (checkResult.success) {
                displayCheckResult(checkResult.data);
            } else {
                showMessage(checkResult.error || 'Pemeriksaan gagal', 'error');
            }
        });
    } else {
        showMessage('Kendaraan tidak ditemukan', 'error');
    }
}

function displayCheckResult(result) {
    const section = document.getElementById('checkResultSection');
    const content = document.getElementById('checkResultContent');
    
    const statusClass = result.status === 'overload' ? 'overload' : 'normal';
    const statusText = result.status === 'overload' ? '⚠️ OVERLOAD' : '✓ NORMAL';
    
    let warningHTML = '';
    if (result.warning) {
        warningHTML = `
            <div style="background-color: #fff5f5; border-left: 4px solid #e74c3c; padding: 15px; margin-top: 15px; border-radius: 4px;">
                <h4 style="color: #e74c3c; margin-bottom: 8px;">${result.warning.message}</h4>
                <p><strong>Kelebihan Beban:</strong> ${formatNumber(result.warning.excess_weight)} kg (${result.warning.overload_percentage.toFixed(2)}%)</p>
                <p><strong>Rekomendasi:</strong> ${result.warning.recommendation}</p>
            </div>
        `;
    }
    
    content.innerHTML = `
        <div class="check-result ${statusClass}">
            <div class="result-status ${statusClass}">${statusText}</div>
            <div style="margin-top: 15px;">
                <p><strong>Plat Nomor:</strong> ${result.vehicle_info.plate_number}</p>
                <p><strong>Tipe Kendaraan:</strong> ${getVehicleTypeLabel(result.vehicle_info.vehicle_type)}</p>
                <p><strong>Berat Kapasitas:</strong> ${formatNumber(result.vehicle_info.capacity_weight)} kg</p>
                <p><strong>Berat Aktual:</strong> ${formatNumber(result.check_result.actual_weight)} kg</p>
                <p><strong>Lokasi:</strong> ${result.check_result.location}</p>
                <p><strong>Waktu:</strong> ${formatDate(result.check_result.timestamp)}</p>
            </div>
            ${warningHTML}
        </div>
    `;
    
    section.style.display = 'block';
    section.scrollIntoView({ behavior: 'smooth' });
}

// ========== ROUTES PAGE ==========
async function loadRoutesPage() {
    const result = await apiCall('/routes');
    
    if (!result.success) {
        showMessage('Gagal memuat rute', 'error');
        return;
    }
    
    const routesList = document.getElementById('routesList');
    routesList.innerHTML = '';
    
    if (result.data.routes.length === 0) {
        routesList.innerHTML = '<p style="text-align: center; color: #7f8c8d;">Belum ada rute aman tersedia</p>';
    } else {
        result.data.routes.forEach(route => {
            const item = document.createElement('div');
            item.className = 'route-item';
            
            item.innerHTML = `
                <h4>${route.route_name}</h4>
                <p><strong>Dari:</strong> ${route.start_location}</p>
                <p><strong>Ke:</strong> ${route.end_location}</p>
                <p><strong>Max Berat:</strong> ${formatNumber(route.max_weight)} kg</p>
            `;
            
            item.addEventListener('click', () => {
                document.querySelectorAll('.route-item').forEach(r => r.classList.remove('active'));
                item.classList.add('active');
                displayRouteOnMap(route);
            });
            
            routesList.appendChild(item);
        });
    }
    
    // Initialize map
    if (!currentMap) {
        currentMap = initializeMap('map');
    } else {
        clearMapLayers(currentMap);
    }
}

function displayRouteOnMap(route) {
    if (!currentMap) {
        currentMap = initializeMap('map');
    }
    
    clearMapLayers(currentMap);
    addRouteToMap(currentMap, route.coordinates, route.route_name);
}

async function filterSafeRoutes() {
    const weight = parseFloat(document.getElementById('vehicleWeightFilter').value);
    
    if (!weight || weight <= 0) {
        showMessage('Masukkan berat kendaraan yang valid', 'error');
        return;
    }
    
    const result = await apiCall(`/routes/safe-for-weight/${weight}`);
    
    if (!result.success) {
        showMessage('Gagal mencari rute', 'error');
        return;
    }
    
    const routesList = document.getElementById('routesList');
    routesList.innerHTML = '';
    
    if (result.data.safe_routes.length === 0) {
        routesList.innerHTML = '<p style="text-align: center; color: #7f8c8d;">Tidak ada rute aman untuk berat ini</p>';
    } else {
        result.data.safe_routes.forEach(route => {
            const item = document.createElement('div');
            item.className = 'route-item';
            
            item.innerHTML = `
                <h4>${route.route_name}</h4>
                <p><strong>Dari:</strong> ${route.start_location}</p>
                <p><strong>Ke:</strong> ${route.end_location}</p>
                <p><strong>Max Berat:</strong> ${formatNumber(route.max_weight)} kg</p>
            `;
            
            item.addEventListener('click', () => {
                document.querySelectorAll('.route-item').forEach(r => r.classList.remove('active'));
                item.classList.add('active');
                displayRouteOnMap(route);
            });
            
            routesList.appendChild(item);
        });
    }
    
    showMessage(`Ditemukan ${result.data.safe_routes.length} rute aman`, 'success');
}

// ========== HISTORY PAGE ==========
async function loadHistoryPage() {
    const result = await apiCall('/checks/my-checks');
    
    if (!result.success) {
        showMessage('Gagal memuat riwayat', 'error');
        return;
    }
    
    const container = document.getElementById('checkHistoryList');
    container.innerHTML = '';
    
    if (result.data.checks.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #7f8c8d;">Belum ada riwayat pemeriksaan</p>';
        return;
    }
    
    result.data.checks.forEach(check => {
        const item = document.createElement('div');
        item.className = 'check-history-item';
        
        const statusClass = check.status === 'overload' ? 'overload' : 'normal';
        const statusText = check.status === 'overload' ? 'OVERLOAD' : 'NORMAL';
        
        item.innerHTML = `
            <div class="history-info">
                <div class="history-info-item">
                    <label>Lokasi</label>
                    ${check.location}
                </div>
                <div class="history-info-item">
                    <label>Berat Actual</label>
                    ${formatNumber(check.actual_weight)} kg
                </div>
                <div class="history-info-item">
                    <label>Kapasitas</label>
                    ${formatNumber(check.capacity_weight)} kg
                </div>
                <div class="history-info-item">
                    <label>Waktu</label>
                    ${formatDate(check.timestamp)}
                </div>
            </div>
            <span class="history-status ${statusClass}">${statusText}</span>
        `;
        
        container.appendChild(item);
    });
}

// ========== PROFILE PAGE ==========
async function loadProfilePage() {
    const result = await apiCall('/auth/profile');
    
    if (result.success) {
        const user = result.data;
        document.getElementById('profileName').value = user.name || '';
        document.getElementById('profileEmail').value = user.email || '';
        document.getElementById('profilePhone').value = user.phone || '';
        document.getElementById('profileCompany').value = user.company || '';
    }
}

async function handleUpdateProfile(e) {
    e.preventDefault();
    
    const data = {
        name: document.getElementById('profileName').value,
        phone: document.getElementById('profilePhone').value,
        company: document.getElementById('profileCompany').value
    };
    
    const result = await apiCall('/auth/profile', 'PUT', data);
    
    if (result.success) {
        showMessage('Profil berhasil diupdate', 'success');
    } else {
        showMessage(result.error || 'Gagal mengupdate profil', 'error');
    }
}

// Close modal when clicking outside
window.addEventListener('click', function(event) {
    const modal = document.getElementById('vehicleModal');
    if (event.target === modal) {
        closeVehicleModal();
    }
});
