"""
Script untuk membuat data sample di database
Jalankan: python seed_data.py
"""
import os
import sys
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models.user_vehicle import User, Vehicle
from app.models.route_check import SafeRoute, CheckResult

def seed_database():
    """Buat data sample."""
    app = create_app('development')
    db = app.mongo_db
    
    print("🌱 Membersihkan data lama...")
    db.users.delete_many({})
    db.vehicles.delete_many({})
    db.safe_routes.delete_many({})
    db.check_results.delete_many({})
    
    print("👤 Membuat user sample...")
    
    # Create sample users
    users = [
        {'email': 'sopir1@example.com', 'password': 'password123', 'name': 'Budi Santoso', 'user_type': 'driver'},
        {'email': 'sopir2@example.com', 'password': 'password123', 'name': 'Rina Wijaya', 'user_type': 'driver'},
        {'email': 'masyarakat@example.com', 'password': 'password123', 'name': 'Ahmad Wijaya', 'user_type': 'public'},
    ]
    
    user_ids = []
    for user in users:
        user_id, msg = User.create_user(db, user['email'], user['password'], user['name'], user['user_type'])
        user_ids.append(user_id)
        print(f"✓ Created user: {user['name']} ({user['email']})")
    
    print("\n🚗 Membuat kendaraan sample...")
    
    # Create sample vehicles
    vehicles = [
        {
            'owner_id': user_ids[0],
            'plate_number': 'B 1234 XYZ',
            'vehicle_type': 'truck',
            'brand': 'Hino',
            'year': 2020,
            'capacity_weight': 5000
        },
        {
            'owner_id': user_ids[0],
            'plate_number': 'B 5678 ABC',
            'vehicle_type': 'truck',
            'brand': 'Isuzu',
            'year': 2019,
            'capacity_weight': 6000
        },
        {
            'owner_id': user_ids[1],
            'plate_number': 'B 9012 DEF',
            'vehicle_type': 'bus',
            'brand': 'Mercedes',
            'year': 2021,
            'capacity_weight': 8000
        },
    ]
    
    vehicle_ids = []
    for vehicle in vehicles:
        vehicle_id, msg = Vehicle.create_vehicle(
            db,
            vehicle['owner_id'],
            vehicle['plate_number'],
            vehicle['vehicle_type'],
            vehicle['brand'],
            vehicle['year'],
            vehicle['capacity_weight']
        )
        vehicle_ids.append(vehicle_id)
        print(f"✓ Created vehicle: {vehicle['plate_number']} ({vehicle['brand']})")
    
    print("\n🛣️ Membuat rute aman sample...")
    
    # Create sample safe routes
    routes = [
        {
            'route_name': 'Jalur Bypass Utama',
            'start_location': 'Terminal Blok M, Jakarta',
            'end_location': 'Pelabuhan Tanjung Priok',
            'coordinates': [
                [-6.2600, 106.7700],
                [-6.1900, 106.8000],
                [-6.1200, 106.8300],
                [-6.0800, 106.8600]
            ],
            'max_weight': 7000,
            'description': 'Rute aman untuk kendaraan overload melalui jalan alternatif dengan lebar jalan yang cukup'
        },
        {
            'route_name': 'Jalur Lingkar Luar',
            'start_location': 'Jakarta Selatan',
            'end_location': 'Jakarta Timur',
            'coordinates': [
                [-6.3000, 106.7000],
                [-6.2500, 106.7500],
                [-6.2000, 106.8000],
                [-6.1500, 106.8500]
            ],
            'max_weight': 8000,
            'description': 'Jalur utama untuk kendaraan berat dengan jalan berbeton berkualitas tinggi'
        },
        {
            'route_name': 'Jalur Pesisir Pantai',
            'start_location': 'Muara Angke',
            'end_location': 'Cilincing',
            'coordinates': [
                [-6.1200, 106.7300],
                [-6.1000, 106.7600],
                [-6.0800, 106.7900]
            ],
            'max_weight': 6000,
            'description': 'Rute alternatif melalui jalan pesisir untuk mengurangi beban jalan perkotaan'
        },
    ]
    
    route_ids = []
    for route in routes:
        route_id, msg = SafeRoute.create_route(
            db,
            route['route_name'],
            route['start_location'],
            route['end_location'],
            route['coordinates'],
            route['max_weight'],
            route['description']
        )
        route_ids.append(route_id)
        print(f"✓ Created route: {route['route_name']}")
    
    print("\n✔️ Membuat data pemeriksaan sample...")
    
    # Create sample check results
    locations = [
        'Jalan Sudirman, Jakarta',
        'Jalan Thamrin, Jakarta',
        'Jalan Gatot Subroto, Jakarta',
        'Jalan Tomang Raya, Jakarta'
    ]
    
    for i, vehicle_id in enumerate(vehicle_ids[:2]):
        for j in range(3):
            actual_weight = 5500 + (j * 500)  # 5500, 6000, 6500
            vehicle = Vehicle.get_vehicle(db, vehicle_id)
            capacity = vehicle['capacity_weight']
            is_overload = actual_weight > capacity
            
            check_id = CheckResult.create_check(
                db,
                vehicle_id,
                user_ids[i % 2],
                actual_weight,
                capacity,
                locations[j % len(locations)],
                is_overload
            )
            
            status = "OVERLOAD" if is_overload else "NORMAL"
            print(f"✓ Created check: {status} - {actual_weight}kg (capacity: {capacity}kg)")
    
    print("\n" + "="*50)
    print("✨ Database seeding selesai!")
    print("="*50)
    print("\nData Sample yang Dibuat:")
    print("\n👤 Users:")
    print("  1. Email: sopir1@example.com | Pass: password123")
    print("  2. Email: sopir2@example.com | Pass: password123")
    print("  3. Email: masyarakat@example.com | Pass: password123")
    print("\n🚗 Vehicles:")
    for vehicle in vehicles:
        print(f"  - {vehicle['plate_number']} ({vehicle['brand']}) - Kapasitas: {vehicle['capacity_weight']}kg")
    print("\n🛣️ Safe Routes:")
    for route in routes:
        print(f"  - {route['route_name']} (Max: {route['max_weight']}kg)")
    print("\n💾 Check Results:")
    print("  - Total: 6 pemeriksaan (mix normal dan overload)")
    print("\n" + "="*50)

if __name__ == '__main__':
    seed_database()
