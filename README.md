# City Police System

A comprehensive police management system built with Python, SQLite, and Tkinter for managing police officers and tracking their activities.

## Features

### Admin Panel
- **Secure Login**: Admin usernames must follow the format `admin/name` or `name/citypolice`
- **Officer Management**: Add new police officers with complete profile information
- **System Dashboard**: View system statistics and officer count
- **Officer Directory**: Browse and manage all registered officers

### Officer Dashboard
- **Secure Login**: Officers login using their staff number and password
- **QR Code Scanner**: Scan driving license QR codes using device camera or manual input
- **License Verification**: Real-time verification of driving licenses against database
- **Car Disc Search**: Search for vehicle registration discs by plate number
- **Activity Tracking**: Log daily activities (disc scans, license scans, tickets issued)
- **Statistics Display**: Real-time view of total activities performed
- **Personalized Welcome**: Displays officer's name and rank

### Database Features
- **SQLite Database**: Lightweight, file-based database
- **Secure Password Storage**: SHA-256 password hashing
- **Activity Logging**: Complete audit trail of officer activities
- **Data Validation**: Comprehensive input validation and error handling

## Installation

1. **Clone or download** the project files to your local machine
2. **Navigate** to the project directory
3. **Install dependencies** (if needed):
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the application**:
   ```bash
   python city_police_system.py
   ```

## Usage

### First Time Setup
1. Launch the application - a default admin account is created automatically
2. **Default Admin Credentials**:
   - Username: `admin/citypolice`
   - Password: `admin123`

### Admin Operations
1. **Login** as Administrator
2. **Add Officers**: Use the "Add Officer" tab to register new police officers
3. **View Officers**: Use the "View Officers" tab to see all registered officers
4. **Monitor System**: Check the dashboard for system statistics

### Officer Operations
1. **Login** using your staff number and password (provided by admin)
2. **View Statistics**: See your activity counts on the dashboard
3. **Log Activities**: Record daily work activities (scans and tickets)
4. **Track Progress**: Monitor your performance metrics

## Database Schema

### Tables

#### `admins`
- Stores administrator account information
- Fields: id, username, password_hash, created_at

#### `officers`
- Stores police officer profiles
- Fields: id, staff_number, surname, first_name, middle_name, date_of_birth, id_number, years_experience, rank, email, password_hash, signature, created_at, updated_at

#### `activity_logs`
- Tracks officer activities and performance
- Fields: id, officer_id, activity_type, activity_date, details, created_at

## File Structure

```
city_police_system/
├── city_police_system.py    # Main application file
├── city_police.db          # SQLite database (created automatically)
├── requirements.txt        # Python dependencies
└── README.md              # This documentation file
```

## Officer Data Fields

When adding a new officer, the following information is required:

- **Staff Number**: Unique identifier for the officer
- **Surname**: Family name
- **First Name**: Given name
- **Middle Name**: (Optional) Middle name
- **Date of Birth**: In YYYY-MM-DD format
- **ID Number**: National identification number
- **Years of Experience**: Number of years in service
- **Rank**: Current police rank (e.g., Constable, Sergeant, Inspector)
- **Email**: Valid email address for communication
- **Password**: Secure password for system access
- **Signature**: Digital signature or notes

## Activity Types

Officers can log three types of activities:

1. **Disc Scan**: When scanning vehicle discs/registration documents
2. **License Scan**: When scanning driver's licenses
3. **Ticket Issued**: When issuing traffic tickets or citations

## Security Features

- **Password Hashing**: All passwords are stored using SHA-256 encryption
- **Input Validation**: All form inputs are validated for proper format
- **Session Management**: Secure login/logout functionality
- **Role-based Access**: Different interfaces for admins and officers

## Default Admin Account

For first-time setup, the system automatically creates a default administrator:
- **Username**: `admin/citypolice`
- **Password**: `admin123`

**⚠️ Important**: Change this password immediately after first login for security.

## Troubleshooting

### Common Issues

1. **Database Locked Error**:
   - Close all application windows and restart
   - Ensure no other processes are accessing the database file

2. **Login Failed**:
   - Verify username format for admins (must contain "admin/" or "/citypolice")
   - Check that officer staff number and password are correct
   - Ensure database file exists in the same directory

3. **Cannot Add Officer**:
   - Check that all required fields are filled
   - Verify email format is valid
   - Ensure staff number and ID number are unique

## Support

For technical support or questions:
1. Check this documentation first
2. Review error messages carefully
3. Ensure all prerequisites are met

## Version History

- **v1.0.0**: Initial release with core functionality
  - Admin panel with officer management
  - Officer dashboard with activity tracking
  - SQLite database with secure password storage
  - Complete GUI interface using Tkinter

## License

This project is developed for educational and organizational use. Please ensure compliance with local laws and regulations when using for actual police operations.
