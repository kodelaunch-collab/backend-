#!/usr/bin/env python3
"""
Script to recreate the database with new CASCADE constraints
"""
import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from database import engine
from models import Base

def recreate_database():
    """Drop and recreate all database tables"""
    print("Dropping all existing tables...")
    Base.metadata.drop_all(bind=engine)
    
    print("Creating new tables with CASCADE constraints...")
    Base.metadata.create_all(bind=engine)
    
    print("Database recreated successfully!")
    print("Note: You will need to recreate your admin user and employees.")

if __name__ == "__main__":
    confirm = input("This will DELETE ALL DATA and recreate the database. Are you sure? (yes/no): ")
    if confirm.lower() == "yes":
        recreate_database()
    else:
        print("Database recreation cancelled.")
