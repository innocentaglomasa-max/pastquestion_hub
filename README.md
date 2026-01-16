# Past Question Paper E-hub System

A comprehensive web application designed for Akatsi College of Education to provide students with easy access to past examination resources.

## Project Overview

The Past Question Paper E-hub System addresses the challenges students face in accessing past question papers. Instead of spending hours searching through unorganized library archives, students can now access all past questions with a simple click.

### Key Features

- **Easy Search**: Powerful search functionality to find past questions by course name, code, or title
- **Download & Study**: Download past questions or study them directly online
- **Secure Access**: User authentication system with role-based permissions
- **Admin Management**: Administrators can upload new questions and manage users
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## Technology Stack

- **Backend**: Flask (Python microframework)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Authentication**: Flask-Login with password hashing
- **File Handling**: Secure file upload and download system

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd flaskapp
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Default admin credentials: username=`admin`, password=`admin123`

## System Architecture

### Database Schema

The system uses two main database tables:

1. **User Table**
   - id (Primary Key)
   - username (Unique)
   - email (Unique)
   - password_hash (Encrypted)
   - is_admin (Boolean)
   - created_at (Timestamp)

2. **PastQuestion Table**
   - id (Primary Key)
   - title
   - course_code
   - course_name
   - semester
   - year
   - file_path
   - uploaded_by (Foreign Key to User)
   - uploaded_at (Timestamp)
   - downloads (Counter)

### User Roles

1. **Students**
   - Can search and browse past questions
   - Can view and download question papers
   - Cannot upload or manage content

2. **Administrators**
   - All student privileges
   - Can upload new past question papers
   - Can register new users
   - Can manage system content

## Features Implementation

### Search Functionality
- Real-time search across course names, codes, and titles
- Filter by semester and year
- Search results with download statistics

### File Management
- Supports multiple file formats (PDF, DOC, DOCX, JPG, PNG)
- Secure file storage with unique naming
- Download tracking and statistics

### Security Features
- Password hashing using Werkzeug
- Session management with Flask-Login
- Role-based access control
- Secure file upload validation

## API Endpoints

| Endpoint | Method | Description | Access |
|----------|--------|-------------|---------|
| `/` | GET | Landing page | Public |
| `/login` | GET/POST | User authentication | Public |
| `/logout` | GET | User logout | Authenticated |
| `/dashboard` | GET | Main dashboard | Authenticated |
| `/upload` | GET/POST | Upload questions | Admin only |
| `/register` | GET/POST | Register users | Admin only |
| `/view/<id>` | GET | View question | Authenticated |
| `/download/<id>` | GET | Download question | Authenticated |
| `/api/search` | GET | Search API | Authenticated |

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///past_questions.db
UPLOAD_FOLDER=uploads
```

### File Upload Settings

- Maximum file size: 10MB
- Supported formats: PDF, DOC, DOCX, JPG, JPEG, PNG
- Upload directory: `uploads/`

## Deployment

### Production Deployment

1. **Set up a production server**
   ```bash
   # Install production dependencies
   pip install gunicorn
   ```

2. **Configure environment**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-production-secret-key
   ```

3. **Run with Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

### Windows Server Deployment

The system is designed to run on Windows Server as specified in the requirements. Use IIS with WSGI or run as a Windows service.

## Security Considerations

- All passwords are hashed using Werkzeug's security functions
- File uploads are validated for type and size
- SQL injection protection through SQLAlchemy ORM
- XSS protection through proper input sanitization
- CSRF protection for forms

## Maintenance

### Database Backup
```bash
# Backup SQLite database
cp past_questions.db backup_$(date +%Y%m%d).db
```

### Log Management
- Application logs are stored in the Flask default location
- Consider implementing proper logging for production

## Future Enhancements

1. **Advanced Search**: Add filters for year ranges and course categories
2. **User Analytics**: Track user behavior and popular downloads
3. **Mobile App**: Develop native mobile applications
4. **Integration**: Integrate with existing student portal systems
5. **Cloud Storage**: Move file storage to cloud services

## Support

For technical support or questions about the system, contact the Akatsi College of Education IT department.

## License

This project is developed for Akatsi College of Education. All rights reserved.

---

**Developed by**: [Your Name]  
**Institution**: Akatsi College of Education  
**Year**: 2024 