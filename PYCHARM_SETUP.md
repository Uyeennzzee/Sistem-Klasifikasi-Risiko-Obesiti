# 🐍 Running in PyCharm - Step by Step Guide

## ✅ Your Files Are Already There!

You don't need to copy/paste anything - all your files are already in:
```
C:\Users\Uyeen\DecisionTreeFYP\
```

---

## Step 1: Open Project in PyCharm

1. **Open PyCharm**
2. **File → Open**
3. Navigate to: `C:\Users\Uyeen\DecisionTreeFYP`
4. Click **OK**

---

## Step 2: Configure Python Interpreter

1. **File → Settings** (or `Ctrl + Alt + S`)
2. Go to **Project → Python Interpreter**
3. Click the gear icon ⚙️ → **Add Interpreter**
4. Choose **Existing Environment**
5. Select your Python interpreter (or create new virtual environment)
6. Click **OK**

---

## Step 3: Install Dependencies

### Option A: Using PyCharm Terminal

1. Open **Terminal** at bottom of PyCharm (or `Alt + F12`)
2. Run:
   ```bash
   pip install -r requirements.txt
   ```

### Option B: Using PyCharm Package Manager

1. **File → Settings → Project → Python Interpreter**
2. Click **+** (plus icon)
3. Search and install these packages one by one:
   - Flask
   - flask-cors
   - mysql-connector-python
   - numpy
   - pandas
   - scikit-learn
   - Werkzeug
   - python-dotenv

---

## Step 4: Configure Database

### Edit `config.py`:

1. Open `config.py` in PyCharm
2. Update the database password:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',  # ← Change this to your MySQL password!
    'database': 'obesdb',
    'port': 3306
}
```

### Create Database (if not exists):

1. Open MySQL Workbench or Command Line
2. Run:
   ```sql
   CREATE DATABASE obesdb;
   ```

---

## Step 5: Verify Model Files

Make sure these files exist in `models/` folder:

- ✅ `models/risk_prediction_model.pkl`
- ✅ `models/label_encoder.pkl`
- ✅ `models/target_encoder.pkl`
- ✅ `models/feature_info.pkl`
- ✅ `models/cadangan_intervensi_risiko_obesiti.csv`

---

## Step 6: Run the Application

### Method 1: Right-Click Run (Easiest)

1. In PyCharm, open `app.py`
2. **Right-click** on the file
3. Select **Run 'app'**
4. Or press `Shift + F10`

### Method 2: Using Run Configuration

1. Click **Run → Edit Configurations**
2. Click **+** → **Python**
3. Set:
   - **Name**: Flask App
   - **Script path**: `C:\Users\Uyeen\DecisionTreeFYP\app.py`
   - **Python interpreter**: Your selected interpreter
4. Click **OK**
5. Click **Run** button (green play icon ▶️)

### Method 3: Terminal in PyCharm

1. Open **Terminal** (`Alt + F12`)
2. Run:
   ```bash
   python app.py
   ```

---

## Step 7: Check Console Output

You should see:

```
============================================================
🚀 SISTEM RAMALAN RISIKO OBESITI UPNM
============================================================
✅ Database connection established
✅ Model loaded
✅ Tables created
 * Running on http://0.0.0.0:5000
```

---

## Step 8: Open in Browser

1. In PyCharm, you'll see a clickable link: `http://localhost:5000`
2. **Click it** or manually open: `http://localhost:5000`
3. You should see the dashboard!

---

## Quick Checklist

- [ ] Project opened in PyCharm
- [ ] Python interpreter configured
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Database password updated in `config.py`
- [ ] MySQL database `obesdb` created
- [ ] Model files exist in `models/` folder
- [ ] Run `app.py`
- [ ] Browser opens to `http://localhost:5000`

---

## Troubleshooting in PyCharm

### ❌ "No module named 'flask'"

**Solution**: Install dependencies
```bash
# In PyCharm Terminal
pip install -r requirements.txt
```

### ❌ "Database connection failed"

**Solution**: 
1. Check MySQL is running
2. Verify password in `config.py`
3. Check database `obesdb` exists

### ❌ "Model not loaded"

**Solution**: 
1. Check `models/` folder exists
2. Verify all `.pkl` files are present
3. Check file paths are correct

### ❌ Port 5000 already in use

**Solution**: 
1. Stop other Flask apps
2. Or change port in `app.py` (line 730):
   ```python
   app.run(host='0.0.0.0', port=5001, debug=True)
   ```

---

## PyCharm Tips

1. **Auto-import**: PyCharm will suggest imports automatically
2. **Debug Mode**: Click the bug icon 🐛 to debug
3. **Terminal**: Use `Alt + F12` to open terminal
4. **Run**: Use `Shift + F10` to run
5. **Stop**: Use `Ctrl + F2` to stop server

---

## That's It! 🎉

Just:
1. Open project in PyCharm
2. Install dependencies
3. Configure database
4. Run `app.py`
5. Open browser!

**No copying/pasting needed - everything is already there!**


