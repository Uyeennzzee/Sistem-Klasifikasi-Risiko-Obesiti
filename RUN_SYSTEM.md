# 🚀 How to Run the Obesity Risk Prediction System

## Prerequisites

1. **Python 3.8+** installed
2. **MySQL Server** installed and running
3. **Database created** (`obesdb`)

---

## Step 1: Database Setup

### 1.1 Create MySQL Database

Open MySQL Command Line or MySQL Workbench and run:

```sql
CREATE DATABASE obesdb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE obesdb;
```

### 1.2 Configure Database Connection

Edit `config.py` or create a `.env` file:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=obesdb
DB_PORT=3306
SECRET_KEY=your-secret-key-here
DEBUG=True
```

**OR** edit `config.py` directly:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',  # Change this!
    'database': 'obesdb',
    'port': 3306
}
```

---

## Step 2: Install Dependencies

### Option A: Using Virtual Environment (Recommended)

```bash
# Navigate to project directory
cd C:\Users\Uyeen\DecisionTreeFYP

# Create virtual environment (if not exists)
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate

# On Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Option B: Install Directly (Not Recommended)

```bash
pip install Flask flask-cors mysql-connector-python numpy pandas scikit-learn Werkzeug python-dotenv
```

---

## Step 3: Verify Model Files

Make sure these files exist in the `models/` folder:

- ✅ `models/risk_prediction_model.pkl`
- ✅ `models/label_encoder.pkl`
- ✅ `models/target_encoder.pkl`
- ✅ `models/feature_info.pkl`
- ✅ `models/cadangan_intervensi_risiko_obesiti.csv`

---

## Step 4: Run the Application

### 4.1 Start the Flask Server

```bash
# Make sure you're in the project directory
cd C:\Users\Uyeen\DecisionTreeFYP

# Activate virtual environment (if using)
.venv\Scripts\activate

# Run the application
python app.py
```

### 4.2 Expected Output

You should see:

```
============================================================
🚀 SISTEM RAMALAN RISIKO OBESITI UPNM
============================================================
📁 Database: obesdb
📊 Model: risk_prediction_model.pkl
🔢 Features: 24 faktor gaya hidup
🎯 Intervention System: ENABLED
🌐 Server: http://localhost:5000
============================================================

✅ Database connection established
✅ Model loaded: risk_prediction_model.pkl
✅ Label encoder loaded
✅ Target encoder loaded
✅ Feature info loaded
✅ Intervention data loaded
✅ Auth system loaded
✅ DB system loaded
✅ Table tableuser ready with UNIQUE constraints
✅ Table tableresult ready
✅ Table tableevent ready
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

---

## Step 5: Access the Web Application

### 5.1 Open in Web Browser

Open your web browser and go to:

```
http://localhost:5000
```

### 5.2 Available Pages

- **Home/Dashboard**: `http://localhost:5000/` or `http://localhost:5000/dashboard`
- **Login Page**: `http://localhost:5000/login`
- **Register Page**: `http://localhost:5000/register`

### 5.3 API Endpoints

- `POST /api/login` - User login
- `POST /api/register` - User registration
- `POST /api/logout` - User logout
- `GET /api/user` - Get current user info
- `POST /predict` - Make obesity risk prediction
- `GET /api/model-info` - Get model information
- `GET /health` - Health check

---

## Step 6: First Time Setup

### 6.1 Register a New Account

1. Go to `http://localhost:5000/register`
2. Fill in:
   - Username (minimum 3 characters)
   - Email
   - Password (minimum 6 characters)
3. Click "Daftar" (Register)
4. You'll be redirected to login page

### 6.2 Login

1. Go to `http://localhost:5000/login`
2. Enter your username and password
3. Click "Login"
4. You'll be redirected to dashboard

### 6.3 Make a Prediction

1. On the dashboard, fill in all 24 questions
2. Click "DAPATKAN RAMALAN RISIKO"
3. View your risk prediction and interventions

---

## Troubleshooting

### ❌ Error: "Module not found"

**Solution**: Install missing dependencies
```bash
pip install -r requirements.txt
```

### ❌ Error: "Database connection failed"

**Solutions**:
1. Check MySQL is running: `mysql -u root -p`
2. Verify database exists: `SHOW DATABASES;`
3. Check `config.py` has correct credentials
4. Make sure database name is `obesdb`

### ❌ Error: "Model not loaded"

**Solutions**:
1. Check `models/` folder exists
2. Verify all `.pkl` files are present
3. Check file permissions

### ❌ Error: "Table doesn't exist"

**Solution**: The tables are created automatically on first run. If error persists:
1. Check database connection
2. Verify you have CREATE TABLE permissions
3. Manually run the SQL from `create_database_schema()` function

### ❌ Port 5000 already in use

**Solution**: Change port in `app.py`:
```python
app.run(host='0.0.0.0', port=5001, debug=True)  # Change 5000 to 5001
```

### ❌ Foreign Key Constraint Error

**Solution**: This is normal on first run. Tables are created in order. Foreign keys are optional and will be added if tables exist.

---

## Production Deployment

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Or use Waitress (Windows-friendly):

```bash
pip install waitress
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

---

## Quick Start Commands

```bash
# 1. Activate virtual environment
.venv\Scripts\activate

# 2. Install dependencies (first time only)
pip install -r requirements.txt

# 3. Run the application
python app.py

# 4. Open browser
# Go to: http://localhost:5000
```

---

## System Architecture

```
User Browser
    ↓
http://localhost:5000
    ↓
Flask App (app.py)
    ↓
├── auth.py → tableuser (authentication)
├── db.py → tableresult + tableevent (save predictions)
├── intervention_system.py → Generate interventions
└── ML Model → Predict risk level
```

---

## Need Help?

1. Check console output for error messages
2. Verify all prerequisites are installed
3. Check database connection
4. Verify model files exist
5. Check port 5000 is not in use

---

**🎉 Your system is ready to use!**


