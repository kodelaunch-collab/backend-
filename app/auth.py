from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

from .database import get_db
from .models import AdminUser, Employee
from .schemas import TokenData

load_dotenv()

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "kodelaunch-secret-key-2024")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))  # 24 hours instead of 30 minutes

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token scheme
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# Admin Authentication
def authenticate_admin(db: Session, username: str, password: str) -> Optional[AdminUser]:
    print(f"Authenticating admin: username={username}")
    admin = db.query(AdminUser).filter(AdminUser.username == username).first()
    if not admin:
        print(f"Admin user '{username}' not found in database")
        return None
    print(f"Admin user '{username}' found, verifying password...")
    if not verify_password(password, admin.hashed_password):
        print(f"Password verification failed for admin '{username}'")
        return None
    print(f"Authentication successful for admin '{username}'")
    return admin

# Employee Authentication
def authenticate_employee(db: Session, email: str, password: str) -> Optional[Employee]:
    print(f"Authenticating employee: email={email}")
    employee = db.query(Employee).filter(Employee.email == email, Employee.is_active == True).first()
    if not employee:
        print(f"Employee with email '{email}' not found or inactive")
        return None
    print(f"Employee '{email}' found, verifying password...")
    if not verify_password(password, employee.hashed_password):
        print(f"Password verification failed for employee '{email}'")
        return None
    print(f"Authentication successful for employee '{email}'")
    return employee

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    return token_data

def get_current_admin(token_data: TokenData = Depends(verify_token), db: Session = Depends(get_db)) -> AdminUser:
    admin = db.query(AdminUser).filter(AdminUser.username == token_data.username).first()
    if admin is None:
        raise HTTPException(status_code=404, detail="Admin user not found")
    return admin

def get_current_employee(token_data: TokenData = Depends(verify_token), db: Session = Depends(get_db)) -> Employee:
    employee = db.query(Employee).filter(Employee.email == token_data.username).first()
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    if not employee.is_active:
        raise HTTPException(status_code=403, detail="Employee account is inactive")
    return employee 