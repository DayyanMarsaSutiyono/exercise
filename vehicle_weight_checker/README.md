# Sistem Pemeriksaan Berat Kendaraan Overload

Aplikasi web untuk pemeriksaan berat kendaraan dengan fitur deteksi overload, identifikasi kendaraan, dan rute aman. Dapat diakses oleh semua pengguna.

## Fitur Utama

✅ **Autentikasi & Manajemen User**
- Registrasi pengguna tanpa pilihan peran
- Login dengan token JWT
- Profil user yang dapat diupdate

✅ **Identifikasi Kendaraan**
- Registrasi kendaraan dengan plat nomor unik
- Pencarian kendaraan berdasarkan plat
- Manajemen kapasitas berat

✅ **Pemeriksaan Berat**
- Check berat kendaraan secara real-time
- Deteksi otomatis status overload
- Riwayat pemeriksaan lengkap
- Statistik overload

✅ **Rute Aman**
- Rute khusus untuk kendaraan overload
- Peta interaktif dengan Leaflet/OpenStreetMap
- Filter rute berdasarkan berat kendaraan
- Koordinat rute tersimpan

✅ **Dashboard**
- Dashboard overview dengan statistik
- Daftar kendaraan dan pemeriksaan terakhir
- Akses untuk semua pengguna

## Tech Stack

### Backend
- **Framework**: Python Flask
- **Database**: MongoDB
- **Authentication**: JWT
- **Server**: Flask built-in (development) atau Gunicorn (production)

### Frontend
- **HTML/CSS/JavaScript** (Vanilla)
- **Map**: Leaflet.js + OpenStreetMap
- **Styling**: Custom CSS dengan responsive design

## Instalasi

### Prasyarat
- Python 3.8+
- MongoDB Server (lokal atau cloud)
- Node.js (optional, jika menggunakan bundler)

### Step-by-Step

#### 1. Setup Backend

```bash
cd backend

# Buat virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Buat file .env dari template
copy .env.example .env
# Edit .env sesuai konfigurasi MongoDB Anda
```

#### 2. Setup Database

Pastikan MongoDB server sudah berjalan di localhost:27017

```bash
# Aplikasi akan membuat database dan indexes otomatis
# saat pertama kali dijalankan
```

#### 3. Jalankan Backend

```bash
python run.py
```

Backend akan berjalan di `http://localhost:5000`

#### 4. Setup Frontend

```bash
cd ../frontend

# Buka index.html dengan live server (gunakan VS Code Live Server extension)
# atau buka langsung di browser
```

Frontend akan diakses di `http://localhost:5500` (Live Server port)

## Penggunaan API

### Authentication

**Register**
```http
POST /api/auth/register
Content-Type: application/json

{
    "email": "user@example.com",
    "password": "password123",
    "name": "Budi"
}
```

**Login**
```http
POST /api/auth/login
Content-Type: application/json

{
    "email": "sopir@example.com",
    "password": "password123"
}
```

Response:
```json
{
    "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "user": {
        "user_id": "...",
        "email": "sopir@example.com",
        "name": "Budi Sopir",
        "user_type": "driver"
    }
}
```

### Kendaraan

**Registrasi Kendaraan**
```http
POST /api/vehicles/register
Authorization: Bearer {token}
Content-Type: application/json

{
    "plate_number": "B 1234 XYZ",
    "vehicle_type": "truck",
    "brand": "Hino",
    "year": 2020,
    "capacity_weight": 5000
}
```

**Daftar Kendaraan**
```http
GET /api/vehicles
Authorization: Bearer {token}
```

**Cari Kendaraan by Plat**
```http
GET /api/vehicles/search/B1234XYZ
Authorization: Bearer {token}
```

### Pemeriksaan Berat

**Check Berat Kendaraan**
```http
POST /api/checks/vehicle/{vehicle_id}
Authorization: Bearer {token}
Content-Type: application/json

{
    "actual_weight": 6500,
    "location": "Jalan Sudirman, Jakarta"
}
```

Response:
```json
{
    "status": "overload",
    "check_result": {
        "_id": "...",
        "actual_weight": 6500,
        "capacity_weight": 5000,
        "is_overload": true,
        "excess_weight": 1500,
        "overload_percentage": 30
    },
    "warning": {
        "message": "KENDARAAN OVERLOAD!",
        "excess_weight": 1500,
        "overload_percentage": 30,
        "recommendation": "Kurangi beban atau gunakan rute yang disetujui"
    }
}
```

**Riwayat Pemeriksaan**
```http
GET /api/checks/my-checks
Authorization: Bearer {token}
```

**Statistik Overload**
```http
GET /api/checks/statistics
Authorization: Bearer {token}
```

### Rute Aman

**Daftar Semua Rute**
```http
GET /api/routes
Authorization: Bearer {token}
```

**Rute Aman untuk Berat Tertentu**
```http
GET /api/routes/safe-for-weight/6000
Authorization: Bearer {token}
```

**Buat Rute Baru**
```http
POST /api/routes/create
Authorization: Bearer {token}
Content-Type: application/json

{
    "route_name": "Jalur Bypass Utama",
    "start_location": "Terminal Blok M",
    "end_location": "Pelabuhan Tanjung Priok",
    "coordinates": [
        [-6.2600, 106.7700],
        [-6.1200, 106.8300],
        [-6.0800, 106.8600]
    ],
    "max_weight": 7000,
    "description": "Rute aman untuk kendaraan overload melalui jalan alternatif"
}
```

## Data Model

### User
```javascript
{
    _id: ObjectId,
    email: String,
    password: String (hashed),
    name: String,
    user_type: String, // "driver" atau "public"
    phone: String,
    company: String,
    is_active: Boolean,
    created_at: DateTime
}
```

### Vehicle
```javascript
{
    _id: ObjectId,
    owner_id: ObjectId,
    plate_number: String,
    vehicle_type: String, // "truck", "bus", "van", "car", "motorcycle"
    brand: String,
    year: Number,
    capacity_weight: Number, // dalam kg
    status: String, // "active" atau "inactive"
    check_count: Number,
    last_check: DateTime,
    created_at: DateTime
}
```

### CheckResult
```javascript
{
    _id: ObjectId,
    vehicle_id: ObjectId,
    user_id: ObjectId,
    actual_weight: Number, // dalam kg
    capacity_weight: Number,
    is_overload: Boolean,
    excess_weight: Number,
    overload_percentage: Number,
    location: String,
    status: String, // "overload" atau "normal"
    timestamp: DateTime
}
```

### SafeRoute
```javascript
{
    _id: ObjectId,
    route_name: String,
    start_location: String,
    end_location: String,
    coordinates: Array, // [[lat, lng], ...]
    max_weight: Number, // dalam kg
    description: String,
    distance_km: Number,
    estimated_time_minutes: Number,
    is_active: Boolean,
    created_at: DateTime
}
```

## Alur Penggunaan

1. Daftar akun baru
2. Login
3. Registrasi kendaraan atau cek kendaraan berdasarkan plat
4. Check berat kendaraan
5. Lihat hasil pemeriksaan dan rute aman
6. Lihat riwayat pemeriksaan

## Troubleshooting

### MongoDB Connection Error
- Pastikan MongoDB server berjalan
- Periksa MONGO_URI di file .env
- Default: `mongodb://localhost:27017/vehicle_checker`

### CORS Error
- Backend sudah dikonfigurasi dengan Flask-CORS
- Jika masih error, periksa frontend URL di CORS settings

### Token Expired
- Token expire dalam 24 jam
- User perlu login ulang

## Development

### Menambah Fitur Baru

1. **Backend**: Tambahkan route di `app/routes/`
2. **Models**: Update model di `app/models/` jika perlu
3. **Frontend**: Tambahkan handler di `js/dashboard.js`

### Testing API

Gunakan Postman atau curl:

```bash
curl -X GET http://localhost:5000/api/health
```

## Production Deployment

### Backend
1. Install Gunicorn: `pip install gunicorn`
2. Jalankan: `gunicorn -w 4 -b 0.0.0.0:5000 run:app`
3. Setup reverse proxy (nginx/Apache)
4. Use environment variables untuk secrets

### Frontend
1. Build: Build static files
2. Deploy ke web server (Nginx, Apache, atau CDN)
3. Konfigurasi CORS untuk production domain

## License

MIT License - Bebas digunakan untuk keperluan pendidikan dan komersial

## Support

Untuk pertanyaan atau bug reports, silakan hubungi tim development.

---

**Dibuat dengan ❤️ untuk keselamatan transportasi**
