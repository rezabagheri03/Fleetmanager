# Fleet Management System

## 📋 Project Introduction

This software is a comprehensive fleet management system with a modern graphical user interface for Windows, developed using Python and Tkinter.

## 🎯 Project Objectives

- Increase fleet management efficiency  
- Reduce maintenance costs  
- Prevent unexpected vehicle breakdowns  
- Smart management of periodic services  
- Comprehensive and analytical reporting  

## ✨ Key Features

### 🚗 Vehicle Information Management
- Register complete vehicle details (plate, brand, model, year of manufacture, fuel type)  
- Categorize by type (car, pickup, bus, motorcycle)  
- Manage vehicle status (active, inactive, needs repair, under service)  
- Assign responsible driver  
- Upload and manage documents and images  

### 🔧 Periodic Services
- Register performed services with full details  
- Smart reminder algorithm based on mileage and time  
- Automatic alerts before service deadlines  
- Service calendar with visual display  
- Record costs and repair shops  

### 🔨 Repairs and Breakdowns
- Log breakdowns with full details  
- Manage repairs and replaced parts  
- Record repair costs  
- Analyze common issues  
- Monthly/annual repair statistics  

### 👤 Driver Management
- Register full driver details  
- Manage licenses and expiration dates  
- Assign driver to vehicle  
- Record missions and traveled distances  
- License expiration alerts  

### ⛽ Fuel Management
- Record fuel transactions  
- Calculate fuel consumption per 100 km  
- Identify high-consumption vehicles  
- Abnormal consumption alerts  
- Monthly consumption charts  

### 📋 Insurance and Permits
- Manage vehicle insurance policies  
- Insurance expiration alerts  
- Manage health cards and technical inspections  
- Renewal history  

### 🚀 Missions
- Register new missions  
- Calculate traveled distance  
- Record mission expenses  
- Mission statistics  

### 📊 Dashboard and Reporting
- Dashboard with key metrics  
- Analytical charts  
- Detailed reports  
- Excel and PDF export  

## 🛠️ Technologies Used

- **Programming Language**: Python 3.8+  
- **User Interface**: Tkinter  
- **Database**: SQLite  
- **Charts**: Matplotlib  
- **Data Processing**: Pandas, NumPy  
- **Reporting**: ReportLab, OpenPyXL  

## 📦 Installation & Setup

### Prerequisites
- Python 3.8 or higher  
- pip (Python package manager)  

### Installation Steps

1. **Clone the project**
```bash
git clone <repository-url>
cd fleet-management-system
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
python main.py
```

## 📁 Project Structure

```
fleet-management-system/
├── main.py                 # Main application file
├── requirements.txt        # Dependency list
├── README.md               # Project documentation
├── modules/                # Core modules
│   ├── __init__.py
│   ├── database.py         # Database management
│   ├── dashboard.py        # Dashboard and statistics
│   ├── vehicle_manager.py  # Vehicle management
│   ├── service_manager.py  # Service management
│   ├── repair_manager.py   # Repair management
│   ├── driver_manager.py   # Driver management
│   ├── fuel_manager.py     # Fuel management
│   ├── insurance_manager.py # Insurance management
│   └── mission_manager.py  # Mission management
├── utils/                  # Utility tools
│   ├── __init__.py
│   ├── theme_manager.py    # Theme and style management
│   └── notification_manager.py # Notification management
└── assets/                 # Resource files
    └── icon.ico            # App icon
```

## 🎨 User Interface Features

### Modern Design
- Professional color scheme (blue, gray, white)  
- Readable fonts (Tahoma)  
- Responsive design  

### UI Elements
- Sidebar menu with icons  
- Data grid with sorting and filtering  
- Input forms with validation  
- Modal dialogs  
- Progress bars  
- Notification system  

### Dashboard
- Key metrics cards  
- Interactive charts  
- Quick actions  
- Customizable widgets  

## 🗄️ Database Structure

### Main Tables
- **vehicles**: Vehicle information  
- **drivers**: Driver information  
- **services**: Performed services  
- **repairs**: Repairs  
- **fuel_transactions**: Fuel transactions  
- **insurance**: Insurance and permits  
- **missions**: Missions  
- **documents**: Documents and images  

## 🔧 Smart Algorithms

### Service Reminder
```
IF (current mileage - last service mileage) >= (limit - 500) THEN
    Show alert
END IF

IF (current date - last service date) >= (recommended interval - 7 days) THEN
    Show alert
END IF
```

### Abnormal Fuel Consumption Detection
```
average consumption = (total consumption of last 3 months) / 3
IF current consumption > (average * 1.2) THEN
    Show abnormal consumption alert
END IF
```

## 📊 Available Reports

### Financial Reports
- Monthly expenses report  
- Repair costs report  
- Fuel costs report  
- Service costs report  

### Performance Reports
- Vehicle performance  
- Driver performance  
- Mission statistics  
- Fuel consumption analysis  

### Analytical Reports
- Compare performance across different periods  
- Identify costly vehicles  
- Analyze common issues  
- Predict future needs  

## 🔔 Notification System

### Notification Types
- Service reminders (7, 3, 1 days before)  
- License expiration (30, 15, 7 days before)  
- Insurance expiration (30, 15, 7 days before)  
- Abnormal fuel consumption  
- Completed repairs  
- Completed missions  

### Notification Features
- Automatic display  
- Auto-dismiss after a set time  
- Color-coded by type (info, warning, error, success)  
- Notification history  

## 🛡️ Security & Backup

### Backup
- Automatic backup  
- Manual backup  
- Restore from backup  

### Data Security
- Input validation  
- Protection against SQL Injection  
- Encryption of sensitive data  

## 🚀 Future Capabilities

### Upcoming Versions
- Role-based access control  
- GPS integration for vehicle tracking  
- Mobile application  
- Integration with external systems  
- AI for failure prediction  

## 🤝 Contribution

To contribute to this project:

1. Fork the repository  
2. Create a new branch for the feature  
3. Commit your changes  
4. Push to the branch  
5. Create a Pull Request  

## 📝 License

This project is released under the MIT License.

## 👨‍💻 Developer

- Reza Bagheri  

## 📞 Support

For bug reports or feature requests, please open an Issue.

---

**Version**: 1.0.0  
**Release Date**: 2025  
**Status**: Developed  
