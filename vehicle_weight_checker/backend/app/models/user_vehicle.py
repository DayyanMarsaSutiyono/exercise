import bcrypt
from datetime import datetime
from bson.objectid import ObjectId

class User:
    """User model for authentication."""
    
    @staticmethod
    def create_user(db, email, password, name, user_type):
        """Create a new user.
        user_type: 'driver' or 'public'
        """
        # Check if email already exists
        if db.users.find_one({'email': email}):
            return None, 'Email sudah terdaftar'
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user = {
            'email': email,
            'password': hashed_password,
            'name': name,
            'user_type': user_type,
            'created_at': datetime.utcnow(),
            'phone': '',
            'company': '',
            'is_active': True
        }
        
        result = db.users.insert_one(user)
        return str(result.inserted_id), 'Akun berhasil dibuat'
    
    @staticmethod
    def authenticate(db, email, password):
        """Authenticate user."""
        user = db.users.find_one({'email': email})
        
        if not user:
            return None, 'Email atau password salah'
        
        if not bcrypt.checkpw(password.encode('utf-8'), user['password']):
            return None, 'Email atau password salah'
        
        if not user.get('is_active', True):
            return None, 'Akun tidak aktif'
        
        return user, None
    
    @staticmethod
    def get_user(db, user_id):
        """Get user by ID."""
        try:
            return db.users.find_one({'_id': ObjectId(user_id)})
        except:
            return None
    
    @staticmethod
    def update_user_profile(db, user_id, **kwargs):
        """Update user profile."""
        try:
            db.users.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': kwargs}
            )
            return True
        except:
            return False

class Vehicle:
    """Vehicle model."""
    
    @staticmethod
    def create_vehicle(db, owner_id, plate_number, vehicle_type, brand, year, capacity_weight):
        """Create a new vehicle."""
        if db.vehicles.find_one({'plate_number': plate_number}):
            return None, 'Nomor plat sudah terdaftar'
        
        vehicle = {
            'owner_id': owner_id,
            'plate_number': plate_number.upper(),
            'vehicle_type': vehicle_type,  # truck, bus, van, etc
            'brand': brand,
            'year': year,
            'capacity_weight': capacity_weight,  # kg
            'status': 'active',
            'created_at': datetime.utcnow(),
            'last_check': None,
            'check_count': 0
        }
        
        result = db.vehicles.insert_one(vehicle)
        return str(result.inserted_id), 'Kendaraan berhasil didaftarkan'
    
    @staticmethod
    def get_vehicle(db, vehicle_id):
        """Get vehicle by ID."""
        try:
            return db.vehicles.find_one({'_id': ObjectId(vehicle_id)})
        except:
            return None
    
    @staticmethod
    def get_vehicle_by_plate(db, plate_number):
        """Get vehicle by plate number."""
        return db.vehicles.find_one({'plate_number': plate_number.upper()})
    
    @staticmethod
    def get_user_vehicles(db, owner_id):
        """Get all vehicles for a user."""
        try:
            return list(db.vehicles.find({'owner_id': ObjectId(owner_id)}))
        except:
            return list(db.vehicles.find({'owner_id': owner_id}))
    
    @staticmethod
    def update_vehicle(db, vehicle_id, **kwargs):
        """Update vehicle information."""
        try:
            db.vehicles.update_one(
                {'_id': ObjectId(vehicle_id)},
                {'$set': kwargs}
            )
            return True
        except:
            return False
