from fastapi import FastAPI, Depends, HTTPException, status, Request, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import timedelta, datetime, timezone
import os
import shutil
from dotenv import load_dotenv
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from .database import engine, get_db
from .models import Base, ContactSubmission, AdminUser, Employee, Announcement, MeetingLink, Message
from .schemas import (
    ContactSubmissionCreate, ContactSubmissionResponse, AdminLogin, Token,
    EmployeeCreate, EmployeeResponse, EmployeeLogin, EmployeeUpdate, EmployeePasswordChange,
    AnnouncementCreate, AnnouncementResponse, MeetingLinkCreate, MeetingLinkResponse,
    MessageCreate, MessageResponse, DashboardStats
)
from .auth import (
    authenticate_admin, authenticate_employee, create_access_token, 
    get_current_admin, get_current_employee, get_password_hash, ACCESS_TOKEN_EXPIRE_MINUTES, verify_password
)

load_dotenv()

app = FastAPI(
    title="KodeLaunch API",
    description="Backend API for KodeLaunch website with admin dashboard",
    version="1.0.0"
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response: {response.status_code}")
    return response

# Create database tables
Base.metadata.create_all(bind=engine)

# Create uploads directory for employee photos
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

print(f"Upload directory: {UPLOAD_DIR}")

# Serve static files
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# CORS middleware
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173,https://your-domain.com").split(",")
print(f"Allowed CORS origins: {ALLOWED_ORIGINS}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize admin user if not exists
def init_admin():
    try:
        print("Starting admin user initialization...")
        db = next(get_db())
        admin_username = os.getenv("ADMIN_USERNAME", "admin")
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
        
        print(f"Admin username from env: {admin_username}")
        print(f"Admin password from env: {admin_password}")
        
        existing_admin = db.query(AdminUser).filter(AdminUser.username == admin_username).first()
        if not existing_admin:
            print("No existing admin found, creating new admin user...")
            hashed_password = get_password_hash(admin_password)
            admin_user = AdminUser(username=admin_username, hashed_password=hashed_password)
            db.add(admin_user)
            db.commit()
            print(f"Admin user '{admin_username}' created successfully")
        else:
            print(f"Admin user '{admin_username}' already exists")
        db.close()
        print("Admin initialization completed")
    except Exception as e:
        print(f"Error during admin initialization: {e}")
        import traceback
        traceback.print_exc()

@app.on_event("startup")
async def startup_event():
    print("FastAPI startup event triggered")
    init_admin()

# Test endpoint
@app.get("/api/test")
async def test_endpoint():
    """Test endpoint to verify backend is working"""
    return {"message": "Backend is working!", "timestamp": datetime.utcnow()}

@app.get("/api/debug/photos")
async def debug_photos():
    """Debug endpoint to list available photos"""
    try:
        photos = []
        if os.path.exists(UPLOAD_DIR):
            for filename in os.listdir(UPLOAD_DIR):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                    photos.append({
                        "filename": filename,
                        "url": f"/uploads/{filename}",
                        "full_url": f"http://localhost:8000/uploads/{filename}",
                        "size": os.path.getsize(os.path.join(UPLOAD_DIR, filename))
                    })
        
        return {
            "upload_directory": UPLOAD_DIR,
            "photos": photos,
            "total_photos": len(photos)
        }
    except Exception as e:
        return {"error": str(e), "upload_directory": UPLOAD_DIR}

@app.get("/api/debug/timestamps")
async def debug_timestamps(db: Session = Depends(get_db)):
    """Debug endpoint to check stored timestamps"""
    try:
        # Get a few recent contact submissions
        contacts = db.query(ContactSubmission).order_by(ContactSubmission.created_at.desc()).limit(5).all()
        
        # Indian Standard Time
        ist_timezone = timezone(timedelta(hours=5, minutes=30))
        current_ist_time = datetime.now(ist_timezone)
        
        debug_info = []
        for contact in contacts:
            debug_info.append({
                "id": contact.id,
                "name": contact.name,
                "created_at_raw": str(contact.created_at),
                "created_at_iso": contact.created_at.isoformat() if contact.created_at else None,
                "created_at_timestamp": contact.created_at.timestamp() if contact.created_at else None,
                "current_ist_time": current_ist_time.isoformat(),
                "current_ist_timestamp": current_ist_time.timestamp(),
                "timezone_info": "IST (UTC+5:30)"
            })
        
        return {
            "debug_info": debug_info,
            "current_ist_time": current_ist_time.isoformat(),
            "timezone": "IST (UTC+5:30)",
            "note": "All timestamps are now stored in Indian Standard Time"
        }
    except Exception as e:
        return {"error": str(e)}

# Contact Form Endpoint
@app.post("/api/contact", response_model=dict)
async def submit_contact_form(
    contact_data: ContactSubmissionCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    """Submit contact form data"""
    try:
        client_ip = request.client.host
        
        # Use Indian Standard Time (IST)
        from datetime import timezone, timedelta
        ist_timezone = timezone(timedelta(hours=5, minutes=30))
        current_time = datetime.now(ist_timezone)
        
        print(f"Creating contact submission at IST: {current_time}")
        print(f"Current IST timestamp: {current_time.timestamp()}")
        
        db_contact = ContactSubmission(
            name=contact_data.name,
            email=contact_data.email,
            phone=contact_data.phone,
            subject=contact_data.subject,
            message=contact_data.message,
            ip_address=client_ip,
            created_at=current_time  # Explicitly set the IST timestamp
        )
        
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)
        
        print(f"Contact submission created with ID: {db_contact.id}")
        print(f"Stored IST timestamp: {db_contact.created_at}")
        
        return {
            "success": True,
            "message": "Your message has been sent successfully! We'll get back to you soon.",
            "id": db_contact.id
        }
    except Exception as e:
        db.rollback()
        print(f"Error creating contact submission: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit contact form"
        )

# Admin Authentication
@app.post("/api/admin/login", response_model=Token)
async def admin_login(admin_data: AdminLogin, db: Session = Depends(get_db)):
    """Admin login endpoint"""
    admin = authenticate_admin(db, admin_data.username, admin_data.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": admin.username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# Employee Authentication
@app.post("/api/employee/login", response_model=Token)
async def employee_login(employee_data: EmployeeLogin, db: Session = Depends(get_db)):
    """Employee login endpoint"""
    employee = authenticate_employee(db, employee_data.email, employee_data.password)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": employee.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

# Admin Dashboard Endpoints
@app.get("/api/admin/contacts", response_model=list[ContactSubmissionResponse])
async def get_contact_submissions(
    skip: int = 0,
    limit: int = 100,
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all contact form submissions (admin only)"""
    contacts = db.query(ContactSubmission).order_by(ContactSubmission.created_at.desc()).offset(skip).limit(limit).all()
    return contacts

@app.put("/api/admin/contacts/{contact_id}/read")
async def mark_contact_as_read(
    contact_id: int,
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Mark contact submission as read (admin only)"""
    contact = db.query(ContactSubmission).filter(ContactSubmission.id == contact_id).first()
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact submission not found")
    
    contact.is_read = True
    db.commit()
    return {"success": True, "message": "Contact marked as read"}

# Employee Management (Admin Only)
@app.post("/api/admin/employees", response_model=EmployeeResponse)
async def create_employee(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    position: str = Form(None),
    department: str = Form(None),
    photo: Optional[UploadFile] = File(None),
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create new employee with optional photo upload (admin only)"""
    try:
        print(f"Creating employee: {name}, {email}")
        
        # Check if email already exists
        existing_employee = db.query(Employee).filter(Employee.email == email).first()
        if existing_employee:
            raise HTTPException(status_code=400, detail="Employee with this email already exists")
        
        hashed_password = get_password_hash(password)
        employee = Employee(
            name=name,
            email=email,
            hashed_password=hashed_password,
            position=position,
            department=department
        )
        
        db.add(employee)
        db.commit()
        db.refresh(employee)
        
        print(f"Employee created successfully with ID: {employee.id}")
        
        # Handle photo upload if provided
        if photo:
            try:
                print(f"Processing photo upload for employee {employee.id}")
                
                # Validate file type
                if not photo.content_type.startswith("image/"):
                    print(f"Invalid file type: {photo.content_type}")
                    raise HTTPException(status_code=400, detail="File must be an image")
                
                # Generate filename
                file_extension = photo.filename.split(".")[-1]
                filename = f"employee_{employee.id}.{file_extension}"
                file_path = os.path.join(UPLOAD_DIR, filename)
                
                print(f"Saving photo to: {file_path}")
                
                # Save file
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(photo.file, buffer)
                
                # Update employee with photo URL
                employee.photo_url = f"/uploads/{filename}"
                db.commit()
                db.refresh(employee)
                
                print(f"Photo uploaded successfully: {employee.photo_url}")
                print(f"Full photo URL path: http://localhost:8000{employee.photo_url}")
                
            except Exception as e:
                print(f"Error uploading photo: {e}")
                # Don't fail employee creation if photo upload fails
                pass
        
        return employee
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        print(f"Unexpected error creating employee: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/api/admin/employees", response_model=list[EmployeeResponse])
async def get_employees(
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all employees (admin only)"""
    employees = db.query(Employee).all()
    return employees

@app.put("/api/admin/employees/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: int,
    name: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
    position: Optional[str] = Form(None),
    department: Optional[str] = Form(None),
    photo: Optional[UploadFile] = File(None),
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update employee (admin only)"""
    try:
        employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")
        
        # Update fields if provided
        if name is not None:
            employee.name = name
        if email is not None:
            # Check if email already exists for another employee
            existing_employee = db.query(Employee).filter(
                Employee.email == email,
                Employee.id != employee_id
            ).first()
            if existing_employee:
                raise HTTPException(status_code=400, detail="Email already exists for another employee")
            employee.email = email
        if password is not None and password.strip():
            employee.hashed_password = get_password_hash(password)
        if position is not None:
            employee.position = position
        if department is not None:
            employee.department = department
        
        # Handle photo upload if provided
        if photo:
            try:
                # Validate file type
                if not photo.content_type.startswith("image/"):
                    raise HTTPException(status_code=400, detail="File must be an image")
                
                # Generate filename
                file_extension = photo.filename.split(".")[-1]
                filename = f"employee_{employee_id}.{file_extension}"
                file_path = os.path.join(UPLOAD_DIR, filename)
                
                # Save file
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(photo.file, buffer)
                
                # Update employee with photo URL
                employee.photo_url = f"/uploads/{filename}"
                
            except Exception as e:
                print(f"Error uploading photo: {e}")
                # Don't fail employee update if photo upload fails
                pass
        
        db.commit()
        db.refresh(employee)
        return employee
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        db.rollback()
        print(f"Error updating employee {employee_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to update employee: {str(e)}"
        )

@app.delete("/api/admin/employees/{employee_id}")
async def delete_employee(
    employee_id: int,
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete employee (admin only)"""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    try:
        # Delete the employee (CASCADE will automatically delete associated messages)
        db.delete(employee)
        db.commit()
        
        return {"success": True, "message": "Employee deleted successfully"}
        
    except Exception as e:
        db.rollback()
        print(f"Error deleting employee {employee_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to delete employee: {str(e)}"
        )

# Employee Photo Upload
@app.post("/api/admin/employees/{employee_id}/photo")
async def upload_employee_photo(
    employee_id: int,
    file: UploadFile = File(...),
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Upload employee photo (admin only)"""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=400, detail="Employee not found")
    
    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Generate filename
    file_extension = file.filename.split(".")[-1]
    filename = f"employee_{employee_id}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Update employee record
    employee.photo_url = f"/uploads/{filename}"
    db.commit()
    
    return {"success": True, "photo_url": employee.photo_url}

@app.get("/api/admin/stats")
async def get_dashboard_stats(
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics (admin only)"""
    total_contacts = db.query(ContactSubmission).count()
    unread_contacts = db.query(ContactSubmission).filter(ContactSubmission.is_read == False).count()
    total_employees = db.query(Employee).count()
    active_employees = db.query(Employee).filter(Employee.is_active == True).count()
    total_announcements = db.query(Announcement).count()
    total_messages = db.query(Message).count()
    
    return {
        "total_contacts": total_contacts,
        "unread_contacts": unread_contacts,
        "read_contacts": total_contacts - unread_contacts,
        "total_employees": total_employees,
        "active_employees": active_employees,
        "total_announcements": total_announcements,
        "total_messages": total_messages
    }

# Announcements (Admin Only)
@app.post("/api/admin/announcements", response_model=AnnouncementResponse)
async def create_announcement(
    announcement_data: AnnouncementCreate,
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create announcement (admin only)"""
    announcement = Announcement(
        title=announcement_data.title,
        content=announcement_data.content,
        admin_id=current_admin.id,
        is_important=announcement_data.is_important
    )
    
    db.add(announcement)
    db.commit()
    db.refresh(announcement)
    return announcement

@app.get("/api/admin/announcements", response_model=list[AnnouncementResponse])
async def get_admin_announcements(
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all announcements (admin only)"""
    announcements = db.query(Announcement).order_by(Announcement.created_at.desc()).all()
    return announcements

@app.get("/api/announcements", response_model=list[AnnouncementResponse])
async def get_public_announcements(db: Session = Depends(get_db)):
    """Get public announcements (for employees)"""
    announcements = db.query(Announcement).order_by(Announcement.created_at.desc()).all()
    return announcements

# Meeting Links (Admin Only)
@app.post("/api/admin/meeting-links", response_model=MeetingLinkResponse)
async def create_meeting_link(
    meeting_data: MeetingLinkCreate,
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create meeting link (admin only)"""
    meeting_link = MeetingLink(
        title=meeting_data.title,
        link=meeting_data.link,
        description=meeting_data.description,
        admin_id=current_admin.id
    )
    
    db.add(meeting_link)
    db.commit()
    db.refresh(meeting_link)
    return meeting_link

@app.get("/api/admin/meeting-links", response_model=list[MeetingLinkResponse])
async def get_admin_meeting_links(
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all meeting links (admin only)"""
    meeting_links = db.query(MeetingLink).order_by(MeetingLink.created_at.desc()).all()
    return meeting_links

@app.get("/api/meeting-links", response_model=list[MeetingLinkResponse])
async def get_public_meeting_links(db: Session = Depends(get_db)):
    """Get public meeting links (for employees)"""
    meeting_links = db.query(MeetingLink).filter(MeetingLink.is_active == True).order_by(MeetingLink.created_at.desc()).all()
    return meeting_links

# Messaging System
@app.post("/api/messages", response_model=MessageResponse)
async def create_message(
    message_data: dict,  # Use dict to handle receiver_email
    current_employee: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db)
):
    """Create message (employee only)"""
    # Extract data from the request
    receiver_email = message_data.get('receiver_email', '').strip()
    subject = message_data.get('subject', '')
    content = message_data.get('content', '')
    
    # Determine if message is public or private
    # If receiver_email is specified and not empty, it's a private message
    # If no receiver_email or empty, it's a public message to everyone
    is_public_message = not receiver_email
    
    receiver_id = None
    if receiver_email:
        # Find the employee by email
        receiver_employee = db.query(Employee).filter(Employee.email == receiver_email).first()
        if receiver_employee:
            receiver_id = receiver_employee.id
        else:
            raise HTTPException(status_code=404, detail="Employee with this email not found")
    
    message = Message(
        sender_id=current_employee.id,
        receiver_id=receiver_id,
        subject=subject,
        content=content,
        is_public=is_public_message
    )
    
    db.add(message)
    db.commit()
    db.refresh(message)
    
    # Return message with sender and receiver names
    return MessageResponse(
        id=message.id,
        sender_id=message.sender_id,
        receiver_id=message.receiver_id,
        subject=message.subject,
        content=message.content,
        is_public=message.is_public,
        is_read=message.is_read,
        created_at=message.created_at,
        sender_name=current_employee.name,
        receiver_name=db.query(Employee).filter(Employee.id == message.receiver_id).first().name if message.receiver_id else None
    )

@app.get("/api/messages", response_model=list[MessageResponse])
async def get_messages(
    current_employee: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db)
):
    """Get messages for current employee"""
    # Get public messages and messages sent/received by current employee
    messages = db.query(Message).filter(
        (Message.is_public == True) |
        (Message.sender_id == current_employee.id) |
        (Message.receiver_id == current_employee.id)
    ).order_by(Message.created_at.desc()).all()
    
    # Convert to response format with names
    response_messages = []
    for msg in messages:
        sender = db.query(Employee).filter(Employee.id == msg.sender_id).first()
        receiver = db.query(Employee).filter(Employee.id == msg.receiver_id).first() if msg.receiver_id else None
        
        response_messages.append(MessageResponse(
            id=msg.id,
            sender_id=msg.sender_id,
            receiver_id=msg.receiver_id,
            subject=msg.subject,
            content=msg.content,
            is_public=msg.is_public,
            is_read=msg.is_read,
            created_at=msg.created_at,
            sender_name=sender.name,
            receiver_name=receiver.name if receiver else None
        ))
    
    return response_messages

@app.get("/api/admin/messages", response_model=list[MessageResponse])
async def get_all_messages(
    current_admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get all public messages (admin only) - private messages are not visible to admin"""
    # Admin can only see public messages, not private employee-to-employee messages
    messages = db.query(Message).filter(Message.is_public == True).order_by(Message.created_at.desc()).all()
    
    # Convert to response format with names
    response_messages = []
    for msg in messages:
        sender = db.query(Employee).filter(Employee.id == msg.sender_id).first()
        receiver = db.query(Employee).filter(Employee.id == msg.receiver_id).first() if msg.receiver_id else None
        
        response_messages.append(MessageResponse(
            id=msg.id,
            sender_id=msg.sender_id,
            receiver_id=msg.receiver_id,
            subject=msg.subject,
            content=msg.content,
            is_public=msg.is_public,
            is_read=msg.is_read,
            created_at=msg.created_at,
            sender_name=sender.name,
            receiver_name=receiver.name if receiver else None
        ))
    
    return response_messages

# Employee Profile Management
@app.get("/api/employee/profile", response_model=EmployeeResponse)
async def get_employee_profile(current_employee: Employee = Depends(get_current_employee)):
    """Get current employee profile"""
    return current_employee

@app.put("/api/employee/password")
async def change_employee_password(
    password_data: EmployeePasswordChange,
    current_employee: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db)
):
    """Change employee password"""
    if not verify_password(password_data.current_password, current_employee.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    current_employee.hashed_password = get_password_hash(password_data.new_password)
    db.commit()
    
    return {"success": True, "message": "Password changed successfully"}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "KodeLaunch API is running"}

@app.post("/api/admin/create")
async def create_admin_user():
    """Manually create admin user (for debugging)"""
    try:
        init_admin()
        return {"success": True, "message": "Admin user creation attempted"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/admin/reset")
async def reset_admin_user():
    """Reset admin user with new password hash (for fixing auth issues)"""
    try:
        db = next(get_db())
        
        # Delete existing admin user
        existing_admin = db.query(AdminUser).filter(AdminUser.username == "admin").first()
        if existing_admin:
            db.delete(existing_admin)
            db.commit()
            print("Existing admin user deleted")
        
        # Create new admin user
        admin_username = os.getenv("ADMIN_USERNAME", "admin")
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
        
        hashed_password = get_password_hash(admin_password)
        admin_user = AdminUser(username=admin_username, hashed_password=hashed_password)
        db.add(admin_user)
        db.commit()
        
        print(f"New admin user '{admin_username}' created with fresh password hash")
        db.close()
        
        return {"success": True, "message": "Admin user reset successfully"}
    except Exception as e:
        return {"success": False, "error": str(e)} 