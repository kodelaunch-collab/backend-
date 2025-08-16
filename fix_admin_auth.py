#!/usr/bin/env python3
"""
Script to fix admin authentication by updating the password hash
"""
import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from database import SessionLocal
from models import AdminUser

def fix_admin_auth():
    """Fix admin authentication by updating password hash"""
    db = SessionLocal()
    
    try:
        # Find the admin user
        admin = db.query(AdminUser).filter(AdminUser.username == "admin").first()
        if not admin:
            print("No admin user found. Creating new one...")
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            admin = AdminUser(
                username="admin",
                hashed_password=pwd_context.hash("admin123")
            )
            db.add(admin)
        else:
            print("Admin user found. Updating password hash...")
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            
            # Update the password hash
            admin.hashed_password = pwd_context.hash("admin123")
        
        db.commit()
        db.refresh(admin)
        
        print(f"Admin user '{admin.username}' authentication fixed!")
        print("You can now login with username: admin, password: admin123")
        
    except Exception as e:
        print(f"Error fixing admin auth: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    fix_admin_auth()
