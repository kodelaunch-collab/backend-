from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime, timezone, timedelta

Base = declarative_base()

# Indian Standard Time (UTC+5:30)
IST_TIMEZONE = timezone(timedelta(hours=5, minutes=30))

def get_indian_time():
    """Get current time in Indian Standard Time"""
    return datetime.now(IST_TIMEZONE)

class ContactSubmission(Base):
    __tablename__ = "contact_submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)
    subject = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    ip_address = Column(String(45), nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=get_indian_time)

class AdminUser(Base):
    __tablename__ = "admin_users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=get_indian_time)

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    photo_url = Column(String(500), nullable=True)
    position = Column(String(100), nullable=True)
    department = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=get_indian_time)
    updated_at = Column(DateTime, default=get_indian_time, onupdate=get_indian_time)
    
    # Relationships
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender", cascade="all, delete-orphan")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver", cascade="all, delete-orphan")

class Announcement(Base):
    __tablename__ = "announcements"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    admin_id = Column(Integer, ForeignKey("admin_users.id"), nullable=False)
    is_important = Column(Boolean, default=False)
    created_at = Column(DateTime, default=get_indian_time)
    
    # Relationships
    admin = relationship("AdminUser")

class MeetingLink(Base):
    __tablename__ = "meeting_links"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    link = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    admin_id = Column(Integer, ForeignKey("admin_users.id"), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=get_indian_time)
    
    # Relationships
    admin = relationship("AdminUser")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=True)  # NULL for public messages
    subject = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    is_public = Column(Boolean, default=False)  # True for public messages, False for private
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=get_indian_time)
    
    # Relationships
    sender = relationship("Employee", foreign_keys=[sender_id], back_populates="sent_messages")
    receiver = relationship("Employee", foreign_keys=[receiver_id], back_populates="received_messages") 