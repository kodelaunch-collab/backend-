from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# Contact Form Schemas
class ContactSubmissionCreate(BaseModel):
    name: str
    email: str
    phone: str
    subject: str
    message: str

class ContactSubmissionResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    subject: str
    message: str
    ip_address: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Admin Authentication Schemas
class AdminLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Employee Schemas
class EmployeeCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    position: Optional[str] = None
    department: Optional[str] = None

class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    department: Optional[str] = None
    is_active: Optional[bool] = None

class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: str
    photo_url: Optional[str] = None
    position: Optional[str] = None
    department: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class EmployeeLogin(BaseModel):
    email: EmailStr
    password: str

class EmployeePasswordChange(BaseModel):
    current_password: str
    new_password: str

# Announcement Schemas
class AnnouncementCreate(BaseModel):
    title: str
    content: str
    is_important: bool = False

class AnnouncementResponse(BaseModel):
    id: int
    title: str
    content: str
    admin_id: int
    is_important: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Meeting Link Schemas
class MeetingLinkCreate(BaseModel):
    title: str
    link: str
    description: Optional[str] = None

class MeetingLinkResponse(BaseModel):
    id: int
    title: str
    link: str
    description: Optional[str] = None
    admin_id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Message Schemas
class MessageCreate(BaseModel):
    receiver_id: Optional[int] = None  # NULL for public messages
    subject: str
    content: str
    is_public: bool = False

class MessageResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: Optional[int] = None
    subject: str
    content: str
    is_public: bool
    is_read: bool
    created_at: datetime
    sender_name: str
    receiver_name: Optional[str] = None
    
    class Config:
        from_attributes = True

# Dashboard Stats
class DashboardStats(BaseModel):
    total_contacts: int
    unread_contacts: int
    read_contacts: int
    total_employees: int
    active_employees: int
    total_announcements: int
    total_messages: int 