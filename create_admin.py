#!/usr/bin/env python3
"""
Script to create the initial admin user
"""
import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from database import SessionLocal
from models import AdminUser

def get_password_hash(password: str) -> str:
    """Create password hash using the same method as the backend"""
    try:
        # Try to import the proper hashing function
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        return pwd_context.hash(password)
    except ImportError:
        # Fallback to simple hash if passlib is not available
        import hashlib
        import secrets
        salt = secrets.token_hex(16)
        hash_obj = hashlib.sha256()
        hash_obj.update((password + salt).encode())
        return f"{salt}${hash_obj.hexdigest()}"

def create_admin_user():
    """Create the initial admin user"""
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        existing_admin = db.query(AdminUser).filter(AdminUser.username == "admin").first()
        if existing_admin:
            print("Admin user already exists!")
            print("Deleting existing admin to recreate with proper hash...")
            db.delete(existing_admin)
            db.commit()
        
        # Create admin user
        admin = AdminUser(
            username="admin",
            hashed_password=get_password_hash("admin123")
        )
        
        db.add(admin)
        db.commit()
        db.refresh(admin)
        
        print(f"Admin user '{admin.username}' created successfully with ID: {admin.id}")
        print("You can now login with username: admin, password: admin123")
        
    except Exception as e:
        print(f"Error creating admin user: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()
