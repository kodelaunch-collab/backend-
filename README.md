# KodeLaunch Backend API

A FastAPI-based backend for the KodeLaunch website with admin dashboard functionality.

## Features

- ✅ Contact form submission handling
- ✅ Admin authentication with JWT tokens
- ✅ Admin dashboard for viewing submissions
- ✅ SQLite database (easy to deploy)
- ✅ CORS support for frontend integration
- ✅ Automatic admin user creation

## Setup Instructions

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy the environment template and configure it:

```bash
cp env_example.txt .env
```

Edit `.env` file with your settings:

```env
# Database Configuration
DATABASE_URL=sqlite:///./kodelaunch.db

# JWT Configuration
SECRET_KEY=your-super-secret-key-here-make-it-long-and-random
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Admin Configuration
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-secure-admin-password

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173,https://yourdomain.com
```

### 3. Run the Server

```bash
python run.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Public Endpoints

- `POST /api/contact` - Submit contact form
- `GET /api/health` - Health check

### Admin Endpoints (Authentication Required)

- `POST /api/admin/login` - Admin login
- `GET /api/admin/contacts` - Get all contact submissions
- `PUT /api/admin/contacts/{id}/read` - Mark submission as read
- `GET /api/admin/stats` - Get dashboard statistics

## Database Schema

### ContactSubmission
- `id` - Primary key
- `name` - Contact name
- `email` - Contact email
- `subject` - Message subject
- `message` - Message content
- `created_at` - Submission timestamp
- `is_read` - Read status
- `ip_address` - Client IP address

### AdminUser
- `id` - Primary key
- `username` - Admin username
- `hashed_password` - Encrypted password
- `is_active` - Account status
- `created_at` - Account creation timestamp

## Frontend Integration

Update your React contact form to send data to the API:

```javascript
const handleSubmit = async (formData) => {
  try {
    const response = await fetch('http://localhost:8000/api/contact', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(formData),
    });
    
    const result = await response.json();
    if (result.success) {
      // Show success message
    }
  } catch (error) {
    // Handle error
  }
};
```

## Admin Dashboard Access

1. Login at `POST /api/admin/login` with your admin credentials
2. Use the returned JWT token in the Authorization header
3. Access admin endpoints with: `Authorization: Bearer <token>`

## Deployment

### Local Development
```bash
python run.py
```

### Production (with Gunicorn)
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Hostinger Deployment
1. Upload backend files to your hosting
2. Install Python dependencies
3. Configure environment variables
4. Run with your hosting provider's Python support

## Security Notes

- Change default admin credentials
- Use a strong SECRET_KEY
- Configure CORS origins properly
- Keep dependencies updated
- Use HTTPS in production

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API documentation. 