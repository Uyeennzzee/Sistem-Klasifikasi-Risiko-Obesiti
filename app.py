import pickle
import numpy as np
from flask import Flask, request, jsonify, render_template, send_file, session, redirect, url_for
from flask_cors import CORS
import mysql.connector
from datetime import datetime
import traceback
import warnings
import os
import pandas as pd
import json

# Import intervention system
try:
    from intervention_system import generate_smart_interventions, analyze_user_factors

    INTERVENTION_ENABLED = True
    print("✅ Intervention system loaded")
except ImportError as e:
    print(f"⚠️ Intervention system not found: {e}")
    INTERVENTION_ENABLED = False

# Import auth system
try:
    from auth import auth
    from config import SECRET_KEY, TABLE_USERS, TABLE_RESULT, TABLE_EVENT
    AUTH_ENABLED = True
    print("✅ Auth system loaded")
except ImportError as e:
    print(f"⚠️ Auth system not found: {e}")
    AUTH_ENABLED = False
    SECRET_KEY = 'rahasia-sangat-aman-12345-upnm'  # Fallback secret key
    TABLE_USERS = "tableuser"
    TABLE_RESULT = "tableresult"
    TABLE_EVENT = "tableevent"

# Import db system
try:
    from db import db
    DB_SYSTEM_ENABLED = True
    print("✅ DB system loaded")
except ImportError as e:
    print(f"⚠️ DB system not found: {e}")
    DB_SYSTEM_ENABLED = False

warnings.filterwarnings('ignore')

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
CORS(app)

# Database configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Ganti dengan password MySQL anda
    'database': 'obesdb'
}

# Global variables for models
model = None
label_encoder = None
target_encoder = None
feature_info = None
intervention_data = None
testing_summary = None


def load_models():
    """Load semua ML models, encoders dan data tambahan"""
    global model, label_encoder, target_encoder, feature_info, intervention_data, testing_summary

    try:
        print("🔄 Memuatkan semua model dan data ML...")

        # 1. Load model utama dengan protocol yang betul
        try:
            with open('models/risk_prediction_model.pkl', 'rb') as f:
                model = pickle.load(f)
            print("✅ Model loaded: risk_prediction_model.pkl")
        except Exception as e:
            print(f"⚠️ Error loading model: {e}")
            print("🔄 Trying alternative pickle loading...")
            with open('models/risk_prediction_model.pkl', 'rb') as f:
                model = pickle.load(f, encoding='latin1')
            print("✅ Model loaded with alternative encoding")

        # 2. Load label encoder
        try:
            with open('models/label_encoder.pkl', 'rb') as f:
                label_encoder = pickle.load(f)
            print("✅ Label encoder loaded")
        except:
            with open('models/label_encoder.pkl', 'rb') as f:
                label_encoder = pickle.load(f, encoding='latin1')
            print("✅ Label encoder loaded with alt encoding")

        # 3. Load target encoder
        try:
            with open('models/target_encoder.pkl', 'rb') as f:
                target_encoder = pickle.load(f)
            print("✅ Target encoder loaded")
        except:
            with open('models/target_encoder.pkl', 'rb') as f:
                target_encoder = pickle.load(f, encoding='latin1')
            print("✅ Target encoder loaded with alt encoding")

        # 4. Load feature info
        try:
            with open('models/feature_info.pkl', 'rb') as f:
                feature_info = pickle.load(f)
            print("✅ Feature info loaded")
        except:
            with open('models/feature_info.pkl', 'rb') as f:
                feature_info = pickle.load(f, encoding='latin1')
            print("✅ Feature info loaded with alt encoding")

        # 5. Load intervention data dari CSV
        try:
            intervention_data = pd.read_csv('models/cadangan_intervensi_risiko_obesiti.csv')
            print("✅ Intervention data loaded")
        except Exception as e:
            print(f"⚠️ Could not load intervention data: {e}")
            intervention_data = None

        # 6. Load testing summary
        try:
            with open('models/testing_summary.pkl', 'rb') as f:
                testing_summary = pickle.load(f)
            print("✅ Testing summary loaded")
        except:
            testing_summary = None
            print("⚠️ Could not load testing summary")

        # Print feature names untuk verification
        if feature_info and 'feature_names' in feature_info:
            features = feature_info['feature_names']
            print(f"📋 Features yang digunakan ({len(features)}):")
            for i, feature in enumerate(features, 1):
                print(f"  {i}. {feature}")

        # Print class names
        if feature_info and 'class_names' in feature_info:
            print(f"🎯 Class names: {feature_info['class_names']}")

        # Print excluded columns
        if feature_info and 'columns_to_exclude' in feature_info:
            print(f"🚫 Excluded columns: {feature_info['columns_to_exclude']}")

        return True

    except Exception as e:
        print(f"❌ Error loading models: {str(e)}")
        print("🔍 Traceback:")
        traceback.print_exc()
        return False


# Load models on startup
load_models()


def get_db_connection():
    """Create database connection"""
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Database connection error: {err}")
        return None


def create_database_schema():
    """Create all database tables with proper constraints for data integrity"""
    try:
        conn = get_db_connection()
        if not conn:
            print("⚠️ Could not connect to database for schema creation")
            return
        
        cursor = conn.cursor()

        # 1. Create tableuser with UNIQUE constraints (prevents duplicate accounts)
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {TABLE_USERS} (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                emel VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_username (username),
                INDEX idx_emel (emel)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print(f"✅ Table {TABLE_USERS} ready with UNIQUE constraints")

        # 2. Create tableresult (stores ML prediction results)
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {TABLE_RESULT} (
                id INT AUTO_INCREMENT PRIMARY KEY,
                prediction_id VARCHAR(100) NOT NULL UNIQUE,
                keputusan_klasifikasi VARCHAR(50) NOT NULL,
                confidence FLOAT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_prediction_id (prediction_id),
                INDEX idx_keputusan (keputusan_klasifikasi)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        print(f"✅ Table {TABLE_RESULT} ready")

        # 3. Create tableevent (stores detailed features for each prediction)
        # Note: Foreign keys are optional - they ensure data integrity but may fail if referenced tables don't exist
        try:
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_EVENT} (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    prediction_id VARCHAR(100) NOT NULL,
                    username VARCHAR(50) NOT NULL,
                    keputusan_klasifikasi VARCHAR(50) NOT NULL,
                    umur INT,
                    tinggi_cm FLOAT,
                    berat_kg FLOAT,
                    bmi FLOAT,
                    bersenam_jenis INT,
                    bersenam_kekerapan INT,
                    bersenam_intensiti INT,
                    bersenam_kampus INT,
                    buah_sayur_hidangan INT,
                    karbo_kekerapan INT,
                    protein_sumber INT,
                    makanan_segera INT,
                    makanan_gula INT,
                    kalori_lebih INT,
                    jam_tidur INT,
                    rehat_cukup INT,
                    masalah_tidur INT,
                    diabetes_keluarga INT,
                    obesiti_keluarga INT,
                    merokok INT,
                    masalah_tiga_serangkai INT,
                    berat_berubah INT,
                    program_turun_berat INT,
                    tahu_nutrisi INT,
                    sokongan_sosial INT,
                    kemudahan_kampus INT,
                    makanan_kafeteria INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_username (username),
                    INDEX idx_prediction_id (prediction_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            print(f"✅ Table {TABLE_EVENT} ready")
            
            # Try to add foreign keys if tables exist (optional for data integrity)
            try:
                cursor.execute(f"""
                    ALTER TABLE {TABLE_EVENT}
                    ADD CONSTRAINT fk_prediction_id 
                    FOREIGN KEY (prediction_id) REFERENCES {TABLE_RESULT}(prediction_id) ON DELETE CASCADE
                """)
                print(f"✅ Foreign key constraint added: prediction_id -> {TABLE_RESULT}")
            except:
                print(f"⚠️ Could not add foreign key for prediction_id (table may not exist yet)")
            
            try:
                cursor.execute(f"""
                    ALTER TABLE {TABLE_EVENT}
                    ADD CONSTRAINT fk_username 
                    FOREIGN KEY (username) REFERENCES {TABLE_USERS}(username) ON DELETE CASCADE
                """)
                print(f"✅ Foreign key constraint added: username -> {TABLE_USERS}")
            except:
                print(f"⚠️ Could not add foreign key for username (table may not exist yet)")
                
        except Exception as e:
            print(f"⚠️ Error creating {TABLE_EVENT}: {e}")

        # 4. Create legacy predictions table (for backward compatibility)
        # cursor.execute("""
        #     CREATE TABLE IF NOT EXISTS predictions (
        #         id INT AUTO_INCREMENT PRIMARY KEY,
        #         prediction VARCHAR(50),
        #         confidence FLOAT,
        #         features TEXT,
        #         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        #     ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        # """)
        # print("✅ Legacy predictions table ready")

        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database schema created with data integrity constraints")
        
    except Exception as e:
        print(f"⚠️ Could not create database schema: {e}")
        traceback.print_exc()


# Create database schema on startup
create_database_schema()


# ==================== ROUTES ====================

# Helper function to check if user is logged in
def login_required(f):
    """Decorator to protect routes that require authentication"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not AUTH_ENABLED:
            return f(*args, **kwargs)  # Skip auth if disabled
        
        if not auth.is_logged_in():
            return jsonify({'success': False, 'message': 'Please login first'}), 401
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def home():
    """Serve dashboard utama"""
    return render_template('login.html')


@app.route('/login')
def login_page():
    """Serve login page"""
    return render_template('login.html')


@app.route('/register')
def register_page():
    """Serve register page"""
    return render_template('register.html')


@app.route('/dashboard')
def dashboard():
    """Serve dashboard - protected route"""
    if AUTH_ENABLED and not auth.is_logged_in():
        return redirect(url_for('login_page'))
    return render_template('dashboard.html')


# ==================== AUTH API ROUTES ====================

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle login API requests"""
    if not AUTH_ENABLED:
        return jsonify({
            'success': False,
            'message': 'Authentication system not enabled'
        }), 503
    
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({
                'success': False,
                'message': 'Username dan password diperlukan'
            }), 400
        
        success, message = auth.login(username, password)
        
        if success:
            user = auth.get_current_user()
            return jsonify({
                'success': True,
                'message': message,
                'user': user
            })
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 401
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': 'Ralat server. Sila cuba lagi.'
        }), 500


@app.route('/api/register', methods=['POST'])
def api_register():
    """Handle registration API requests"""
    if not AUTH_ENABLED:
        return jsonify({
            'success': False,
            'message': 'Authentication system not enabled'
        }), 503
    
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validation
        if not username or len(username) < 3:
            return jsonify({
                'success': False,
                'message': 'Username perlu minimum 3 karakter'
            }), 400
        
        if not email or '@' not in email:
            return jsonify({
                'success': False,
                'message': 'Email tidak sah'
            }), 400
        
        if not password or len(password) < 6:
            return jsonify({
                'success': False,
                'message': 'Password perlu minimum 6 karakter'
            }), 400
        
        success, message = auth.register(username, email, password)
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            })
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': 'Ralat server. Sila cuba lagi.'
        }), 500


@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Handle logout API requests"""
    if not AUTH_ENABLED:
        return jsonify({
            'success': False,
            'message': 'Authentication system not enabled'
        }), 503
    
    try:
        success, message = auth.logout()
        return jsonify({
            'success': success,
            'message': message
        })
    except Exception as e:
        print(f"❌ Logout error: {e}")
        return jsonify({
            'success': False,
            'message': 'Ralat server. Sila cuba lagi.'
        }), 500


@app.route('/api/user', methods=['GET'])
def api_get_user():
    """Get current user information"""
    if not AUTH_ENABLED:
        return jsonify({
            'success': False,
            'message': 'Authentication system not enabled'
        }), 503
    
    try:
        user = auth.get_current_user()
        if user:
            return jsonify({
                'success': True,
                'user': user
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Not logged in'
            }), 401
    except Exception as e:
        print(f"❌ Get user error: {e}")
        return jsonify({
            'success': False,
            'message': 'Ralat server. Sila cuba lagi.'
        }), 500


@app.route('/api/model-info')
def model_info():
    """Return model information"""
    info = {
        'success': True,
        'model_loaded': model is not None,
        'num_features': len(feature_info['feature_names']) if feature_info and 'feature_names' in feature_info else 24,
        'class_names': feature_info['class_names'] if feature_info and 'class_names' in feature_info else [
            'Risiko_Rendah', 'Risiko_Sederhana', 'Risiko_Tinggi'],
        'excluded_columns': feature_info[
            'columns_to_exclude'] if feature_info and 'columns_to_exclude' in feature_info else []
    }
    return jsonify(info)


@app.route('/predict', methods=['POST'])
def predict():
    """Handle prediction requests - 24 FEATURES VERSION dengan INTERVENTION SYSTEM"""
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({
                'success': False,
                'error': 'Model not loaded. Please try again.'
            }), 500

        # Get data from request
        data = request.get_json()
        print(f"📥 Received prediction request")

        # Get expected features dari feature_info
        if feature_info and 'feature_names' in feature_info:
            expected_features = feature_info['feature_names']
        else:
            # Fallback: 24 features standard
            expected_features = [
                'Umur',
                'Apakah_jenis_aktiviti_fizikal_yang_anda_lakukan',
                'Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu',
                'Apakah_tahap__intensiti_aktiviti_fizikal_anda_dalam_seminggu',
                'Adakah_anda_terlibat_dalam_aktiviti_fizikal_secara_berkala_di_kampus_contohnya_PT_sukan_kokurikulum_kawad',
                'Berapa_jumlah_hidangan_buah_dan_sayur_yang_anda_ambil_setiap_hari',
                'Berapakah_kekerapan_pengambilan_makanan_berkarbohidrat_seperti_nasi_roti_mi_kentang_dan_sebagainya_dalam_sehari',
                'Apakah_sumber_utama_protein_anda',
                'Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses',
                'Adakah_anda_kerap_mengambil_makanan_atau_minuman_bergula',
                'Secara_umum_adakah_anda_rasa_anda_mengambil_lebih_banyak_kalori_berbanding_tenaga_yang_anda_bakar',
                'Berapa_jam_tidur_anda_setiap_malam',
                'Sejauh_mana_anda_berasa_segar_dan_cukup_rehat_selepas_bangun_tidur',
                'Adakah_anda_mengalami_kesukaran_untuk_tidur_atau_mengekalkan_tidur',
                'Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_diabetes',
                'Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_obesiti',
                'Adakah_anda_merokok_atau_menggunakan_produk_tembakau_lain',
                'Adakah_anda_mempunyai_mana-mana_masalah_berikut_Masalah_Tiga_Serangkai_Tanda_yang_berkenaan',
                'Adakah_berat_badan_anda_berubah_secara_ketara_dalam_setahun_yang_lalu',
                'Pernahkah_anda_menyertai_program_penurunan_berat_badan',
                'Adakah_anda_tahu_kandungan_nutrisi_makanan_yang_anda_ambil_setiap_hari',
                'Adakah_anda_mempunyai_sokongan_sosial_rakan_sebilik_skuad_pensyarah_yang_menggalakkan_gaya_hidup_sihat',
                'Kemudahan_apa_yang_terdapat_di_dalam_kampus_UPNM_berkaitan_gaya_hidup_sihat',
                'Bagaimana_ketersediaan_makanan_di_kafeteria_atau_kantin_UPNM'
            ]

        # Check if all features are present
        missing_features = []
        for feature in expected_features:
            if feature not in data:
                missing_features.append(feature)

        if missing_features:
            print(f"⚠️ Missing features: {missing_features[:5]}...")
            return jsonify({
                'success': False,
                'error': f'Missing {len(missing_features)} features including: {", ".join(missing_features[:3])}...'
            }), 400

        # Prepare features in correct order
        features_list = []
        for feature in expected_features:
            value = data[feature]

            # Convert to integer jika perlu
            if isinstance(value, str):
                if value.isdigit():
                    value = int(value)
                elif value.replace('.', '', 1).isdigit() and value.count('.') < 2:
                    value = float(value)
            elif isinstance(value, (int, float)):
                value = int(value) if value == int(value) else float(value)

            features_list.append(value)

        # Debug: show first few values
        print(f"🔢 Features sample: {features_list[:5]}...")

        # Convert to numpy array
        features_array = np.array([features_list])
        print(f"📊 Features array shape: {features_array.shape}")

        # Make prediction
        prediction = model.predict(features_array)
        prediction_proba = model.predict_proba(features_array)

        print(f"🎯 Raw prediction: {prediction[0]}")
        print(f"📈 Probabilities: {prediction_proba[0].tolist()}")

        # Decode prediction
        prediction_label = f"Risiko_{['Rendah', 'Sederhana', 'Tinggi'][prediction[0]]}" if isinstance(prediction[0], (
        int, np.integer)) else str(prediction[0])

        # Clean label
        if '_' in prediction_label:
            prediction_label = prediction_label.replace('_', ' ')

        # 🔧 PELARASAN RISIKO (High → Medium jika faktor risiko rendah)
        faktor_risiko = 0
        if data.get('Umur', 0) > 30:
            faktor_risiko += 1
        if data.get('Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu', 0) < 2:
            faktor_risiko += 1
        if data.get('Berapa_jam_tidur_anda_setiap_malam', 0) < 6:
            faktor_risiko += 1
        if data.get('Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses', 0) in [1, 2]:
            faktor_risiko += 1

        # Jika model ramal Risiko Tinggi tapi faktor_risiko ≤ 2, ubah jadi Risiko Sederhana
        #if prediction_label.strip().lower() == 'risiko tinggi' and faktor_risiko <= 1:
         #   prediction_label = 'Risiko Sederhana'

        # ==============================================
        # 🎯 INTERVENTION SYSTEM - MULA DI SINI
        # ==============================================

        # Get intervention suggestions from CSV jika ada
        csv_interventions = []
        if intervention_data is not None:
            try:
                risk_level = prediction_label.lower()
                if 'rendah' in risk_level:
                    suggestions = intervention_data[intervention_data['Risiko_Level'] == 'Rendah']
                elif 'sederhana' in risk_level:
                    suggestions = intervention_data[intervention_data['Risiko_Level'] == 'Sederhana']
                else:
                    suggestions = intervention_data[intervention_data['Risiko_Level'] == 'Tinggi']

                if not suggestions.empty:
                    csv_interventions = suggestions.to_dict('records')
            except Exception as e:
                print(f"⚠️ Error getting CSV interventions: {e}")

        # Get smart interventions dari intervention_system.py
        smart_interventions = []
        urgency_info = {}
        user_factors = {}

        if INTERVENTION_ENABLED:
            try:
                # Analyze user factors
                user_factors = analyze_user_factors(data)

                # Generate smart interventions
                smart_interventions, urgency_info = generate_smart_interventions(prediction_label, user_factors)

                print(f"🎯 Generated {len(smart_interventions)} smart interventions")
                print(f"📊 User factors: {user_factors}")

            except Exception as e:
                print(f"⚠️ Error generating smart interventions: {e}")
                # Continue without smart interventions

        # Combine interventions (smart interventions first, then CSV)
        all_interventions = smart_interventions + csv_interventions

        # ==============================================
        # 🎯 INTERVENTION SYSTEM - TAMAT DI SINI
        # ==============================================

        # Prepare response
        response = {
            'success': True,
            'prediction': prediction_label,
            'prediction_numeric': int(prediction[0]),
            'probabilities': prediction_proba[0].tolist(),
            'class_names': ['Risiko Rendah', 'Risiko Sederhana', 'Risiko Tinggi'],
            'confidence': float(max(prediction_proba[0])),
            'interventions': all_interventions,
            'features_count': len(features_list),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        # Add smart intervention data jika ada
        if INTERVENTION_ENABLED and urgency_info:
            response['urgency_info'] = urgency_info
            response['user_factors'] = user_factors

        # Save to database - Use db.py to save to tableresult and tableevent
        prediction_id = None
        username = None
        
        # Get username from session if authenticated
        if AUTH_ENABLED:
            user = auth.get_current_user()
            if user:
                username = user.get('username')
        
        # If not authenticated, use 'guest' or skip saving
        if not username:
            username = 'guest'
            print("⚠️ No authenticated user, saving as guest")
        
        try:
            # Map 24 features to db.py expected format
            # db.py expects: umur, tinggi_cm, berat_kg, bmi, bersenam_jenis, etc.
            # We have: Umur, Apakah_jenis_aktiviti_fizikal_yang_anda_lakukan, etc.
            
            # Create feature mapping dictionary for db.py
            features_dict = {
                'umur': data.get('Umur', 0),
                'tinggi_cm': 0,  # Not in 24 features - set to 0 or calculate if available
                'berat_kg': 0,   # Not in 24 features - set to 0 or calculate if available
                'bmi': 0,        # Not in 24 features - set to 0 or calculate if available
                'bersenam_jenis': data.get('Apakah_jenis_aktiviti_fizikal_yang_anda_lakukan', 0),
                'bersenam_kekerapan': data.get('Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu', 0),
                'bersenam_intensiti': data.get('Apakah_tahap__intensiti_aktiviti_fizikal_anda_dalam_seminggu', 0),
                'bersenam_kampus': data.get('Adakah_anda_terlibat_dalam_aktiviti_fizikal_secara_berkala_di_kampus_contohnya_PT_sukan_kokurikulum_kawad', 0),
                'buah_sayur_hidangan': data.get('Berapa_jumlah_hidangan_buah_dan_sayur_yang_anda_ambil_setiap_hari', 0),
                'karbo_kekerapan': data.get('Berapakah_kekerapan_pengambilan_makanan_berkarbohidrat_seperti_nasi_roti_mi_kentang_dan_sebagainya_dalam_sehari', 0),
                'protein_sumber': data.get('Apakah_sumber_utama_protein_anda', 0),
                'makanan_segera': data.get('Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses', 0),
                'makanan_gula': data.get('Adakah_anda_kerap_mengambil_makanan_atau_minuman_bergula', 0),
                'kalori_lebih': data.get('Secara_umum_adakah_anda_rasa_anda_mengambil_lebih_banyak_kalori_berbanding_tenaga_yang_anda_bakar', 0),
                'jam_tidur': data.get('Berapa_jam_tidur_anda_setiap_malam', 0),
                'rehat_cukup': data.get('Sejauh_mana_anda_berasa_segar_dan_cukup_rehat_selepas_bangun_tidur', 0),
                'masalah_tidur': data.get('Adakah_anda_mengalami_kesukaran_untuk_tidur_atau_mengekalkan_tidur', 0),
                'diabetes_keluarga': data.get('Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_diabetes', 0),
                'obesiti_keluarga': data.get('Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_obesiti', 0),
                'merokok': data.get('Adakah_anda_merokok_atau_menggunakan_produk_tembakau_lain', 0),
                'masalah_tiga_serangkai': data.get('Adakah_anda_mempunyai_mana-mana_masalah_berikut_Masalah_Tiga_Serangkai_Tanda_yang_berkenaan', 0),
                'berat_berubah': data.get('Adakah_berat_badan_anda_berubah_secara_ketara_dalam_setahun_yang_lalu', 0),
                'program_turun_berat': data.get('Pernahkah_anda_menyertai_program_penurunan_berat_badan', 0),
                'tahu_nutrisi': data.get('Adakah_anda_tahu_kandungan_nutrisi_makanan_yang_anda_ambil_setiap_hari', 0),
                'sokongan_sosial': data.get('Adakah_anda_mempunyai_sokongan_sosial_rakan_sebilik_skuad_pensyarah_yang_menggalakkan_gaya_hidup_sihat', 0),
                'kemudahan_kampus': data.get('Kemudahan_apa_yang_terdapat_di_dalam_kampus_UPNM_berkaitan_gaya_hidup_sihat', 0),
                'makanan_kafeteria': data.get('Bagaimana_ketersediaan_makanan_di_kafeteria_atau_kantin_UPNM', 0)
            }
            
            # Convert all values to integers
            for key, value in features_dict.items():
                if isinstance(value, str):
                    if value.isdigit():
                        features_dict[key] = int(value)
                    else:
                        features_dict[key] = 0
                elif value is None:
                    features_dict[key] = 0
                else:
                    features_dict[key] = int(value)
            
            # Use db.py to save to tableresult and tableevent
            if DB_SYSTEM_ENABLED:
                prediction_id, save_message = db.save_prediction(
                    username=username,
                    ml_result=prediction_label,
                    features=features_dict,
                    confidence=float(max(prediction_proba[0]))
                )
                
                if prediction_id:
                    response['prediction_id'] = prediction_id
                    print(f"💾 Saved to tableresult and tableevent with ID: {prediction_id}")
                else:
                    print(f"⚠️ Database save error: {save_message}")
            else:
                # Fallback: Save to legacy predictions table
                conn = get_db_connection()
                if conn:
                    cursor = conn.cursor()
                    features_json = json.dumps(features_list)
                    query = """
                    INSERT INTO predictions 
                    (prediction, confidence, features, created_at) 
                    VALUES (%s, %s, %s, %s)
                    """
                    values = (
                        prediction_label,
                        float(max(prediction_proba[0])),
                        features_json,
                        datetime.now()
                    )
                    cursor.execute(query, values)
                    conn.commit()
                    prediction_id = cursor.lastrowid
                    cursor.close()
                    conn.close()
                    response['prediction_id'] = prediction_id
                    print(f"💾 Saved to legacy predictions table with ID: {prediction_id}")
                    
        except Exception as db_error:
            print(f"⚠️ Database save error: {db_error}")
            traceback.print_exc()
            # Continue without database save

        print(f"✅ Prediction successful: {prediction_label}")
        print(f"📊 Total interventions: {len(all_interventions)}")
        return jsonify(response)

    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        print("🔍 Traceback:")
        traceback.print_exc()

        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Prediction failed. Please check your input data.'
        }), 500


@app.route('/api/test-data', methods=['GET'])
def test_data():
    """Return sample data for testing"""
    sample_data = {
        'Umur': 2,
        'Apakah_jenis_aktiviti_fizikal_yang_anda_lakukan': 2,
        'Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu': 1,
        'Apakah_tahap__intensiti_aktiviti_fizikal_anda_dalam_seminggu': 1,
        'Adakah_anda_terlibat_dalam_aktiviti_fizikal_secara_berkala_di_kampus_contohnya_PT_sukan_kokurikulum_kawad': 2,
        'Berapa_jumlah_hidangan_buah_dan_sayur_yang_anda_ambil_setiap_hari': 2,
        'Berapakah_kekerapan_pengambilan_makanan_berkarbohidrat_seperti_nasi_roti_mi_kentang_dan_sebagainya_dalam_sehari': 2,
        'Apakah_sumber_utama_protein_anda': 1,
        'Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses': 2,
        'Adakah_anda_kerap_mengambil_makanan_atau_minuman_bergula': 2,
        'Secara_umum_adakah_anda_rasa_anda_mengambil_lebih_banyak_kalori_berbanding_tenaga_yang_anda_bakar': 2,
        'Berapa_jam_tidur_anda_setiap_malam': 2,
        'Sejauh_mana_anda_berasa_segar_dan_cukup_rehat_selepas_bangun_tidur': 2,
        'Adakah_anda_mengalami_kesukaran_untuk_tidur_atau_mengekalkan_tidur': 2,
        'Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_diabetes': 0,
        'Adakah_anda_mempunyai_sejarah_keluarga_yang_menghidap_obesiti': 0,
        'Adakah_anda_merokok_atau_menggunakan_produk_tembakau_lain': 2,
        'Adakah_anda_mempunyai_mana-mana_masalah_berikut_Masalah_Tiga_Serangkai_Tanda_yang_berkenaan': 1,
        'Adakah_berat_badan_anda_berubah_secara_ketara_dalam_setahun_yang_lalu': 1,
        'Pernahkah_anda_menyertai_program_penurunan_berat_badan': 1,
        'Adakah_anda_tahu_kandungan_nutrisi_makanan_yang_anda_ambil_setiap_hari': 1,
        'Adakah_anda_mempunyai_sokongan_sosial_rakan_sebilik_skuad_pensyarah_yang_menggalakkan_gaya_hidup_sihat': 2,
        'Kemudahan_apa_yang_terdapat_di_dalam_kampus_UPNM_berkaitan_gaya_hidup_sihat': 3,
        'Bagaimana_ketersediaan_makanan_di_kafeteria_atau_kantin_UPNM': 2
    }

    return jsonify({
        'success': True,
        'sample_data': sample_data,
        'num_features': len(sample_data)
    })


@app.route('/api/visualizations/<image_name>')
def get_visualization(image_name):
    """Serve visualization images"""
    allowed_images = [
        'feature_importance_training.png',
        'decision_tree_FULL.png',
        'confusion_matrix_test.png',
        'intervention_priority_matrix.png'
    ]

    if image_name in allowed_images:
        file_path = f'models/{image_name}'
        if os.path.exists(file_path):
            return send_file(file_path, mimetype='image/png')

    return jsonify({'success': False, 'error': 'Image not found'}), 404


@app.route('/api/decision-tree-rules')
def get_decision_tree_rules():
    """Serve decision tree rules"""
    file_path = 'models/decision_tree_RULES.txt'
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                rules = f.read()
            return jsonify({
                'success': True,
                'rules': rules
            })
        except:
            return jsonify({'success': False, 'error': 'Error reading rules'}), 500
    return jsonify({'success': False, 'error': 'Rules file not found'}), 404


@app.route('/api/testing-results')
def get_testing_results():
    """Serve testing results"""
    file_path = 'models/testing_results.csv'
    if os.path.exists(file_path):
        try:
            df = pd.read_csv(file_path)
            return jsonify({
                'success': True,
                'data': df.head(20).to_dict('records'),  # First 20 rows
                'columns': list(df.columns)
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    return jsonify({'success': False, 'error': 'Results file not found'}), 404


@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'intervention_enabled': INTERVENTION_ENABLED,
        'timestamp': datetime.now().isoformat()
    })


# ==================== MAIN ====================

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🚀 SISTEM RAMALAN RISIKO OBESITI UPNM")
    print("=" * 60)
    print(f"📁 Database: {db_config['database']}")
    print(f"📊 Model: risk_prediction_model.pkl")
    print(f"🔢 Features: 24 faktor gaya hidup")
    print(f"🎯 Intervention System: {'ENABLED' if INTERVENTION_ENABLED else 'DISABLED'}")
    print(f"🌐 Server: http://localhost:5000")
    print("=" * 60 + "\n")

    app.run(host='0.0.0.0', port=5000, debug=True)