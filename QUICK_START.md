# ⚡ Quick Start Guide

## Fastest Way to Run (Windows)

### Method 1: Double-Click Script
1. Double-click `run.bat`
2. Wait for server to start
3. Open browser: `http://localhost:5000`

### Method 2: Command Line

```bash
# 1. Open Command Prompt in project folder
cd C:\Users\Uyeen\DecisionTreeFYP

# 2. Activate virtual environment
.venv\Scripts\activate

# 3. Run the app
python app.py

# 4. Open browser
# Go to: http://localhost:5000
```

---

## Before First Run - Setup Database

### 1. Start MySQL Server
Make sure MySQL is running on your computer.

### 2. Create Database
Open MySQL Command Line or MySQL Workbench:

```sql
CREATE DATABASE obesdb;
```

### 3. Update Database Password
Edit `config.py` and change the password:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',  # ← Change this!
    'database': 'obesdb',
    'port': 3306
}
```

---

## That's It! 🎉

1. Run `run.bat` or `python app.py`
2. Open `http://localhost:5000` in browser
3. Register a new account
4. Login
5. Make predictions!

---

## Troubleshooting

**"Module not found"** → Run: `pip install -r requirements.txt`

**"Database connection failed"** → Check MySQL is running and password in `config.py` is correct

**"Port 5000 in use"** → Change port in `app.py` line 730: `port=5001`

---

For detailed instructions, see `RUN_SYSTEM.md`


