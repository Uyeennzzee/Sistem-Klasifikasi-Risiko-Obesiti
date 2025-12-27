# train_model_FIXED_ENCODING.py - GUNA PICKLE BUKAN JOBLIB
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pickle  # ⬅️ GUNA PICKLE, BUKAN JOBLIB
import os

print("🚀 MEMULAKAN LATIHAN MODEL SISTEM RAMALAN RISIKO OBESITI...")

# ==================================================
# 🔍 KONSEP SISTEM RAMALAN RISIKO:
# • INPUT: Faktor gaya hidup sahaja
# • PROSES: Decision tree analisis pola risiko
# • OUTPUT: Ramalan risiko masa depan
# • BMI: Benchmark training, BUKAN input feature
# ==================================================

# File paths
train_file = "DataTraining.csv"
ENCODING = 'utf-8'  # ⬅️ GUNA UTF-8 UNTUK SEMUA

# --- 1. Muat Data Training ---
try:
    df_train = pd.read_csv(train_file, encoding=ENCODING)
    print(f"✅ Data training berjaya dimuatkan: {df_train.shape}")
except Exception as e:
    print(f"❌ Ralat memuatkan data training: {e}")
    print("🔄 Cuba encoding latin-1...")
    try:
        df_train = pd.read_csv(train_file, encoding='latin-1')
        print(f"✅ Data training berjaya dimuatkan dengan latin-1: {df_train.shape}")
    except Exception as e2:
        print(f"❌ Masih gagal: {e2}")
        exit()

# Bersihkan nama column
df_train.columns = (df_train.columns.str.strip().str.replace('\n', ' ', regex=False)
                    .str.replace('\r', '', regex=False)  # <-- TAMBAH INI
                    .str.replace(' ', '_', regex=False).str.replace('(', '', regex=False)
                    .str.replace(')', '', regex=False).str.replace('?', '', regex=False)
                    .str.replace(',', '', regex=False).str.replace(':', '', regex=False))

print("📊 OVERVIEW DATA TRAINING:")
print(f"Bentuk: {df_train.shape}")
print(f"Columns: {list(df_train.columns)}")

# --- 2. Sistem Ramalan Risiko Obesiti ---
bmi_col_name = 'BMI'
df_train[bmi_col_name] = pd.to_numeric(df_train[bmi_col_name], errors='coerce')
df_train.dropna(subset=[bmi_col_name], inplace=True)

def ramalan_risiko_obesiti(row):
    bmi = row[bmi_col_name]

    # ASAS: Kategori BMI (BENCHMARK SAHAJA)
    if bmi < 18.5:
        kategori_bmi = 'Kurang_Berat'
    elif 18.5 <= bmi < 25:
        kategori_bmi = 'Normal'
    elif 25 <= bmi < 30:
        kategori_bmi = 'Berlebihan_Berat'
    else:
        kategori_bmi = 'Obesiti'

    # FAKTOR RISIKO TAMBAHAN (GAYA HIDUP)
    faktor_risiko = 0

    # Faktor Umur
    if 'Umur' in row and row['Umur'] > 30:
        faktor_risiko += 1

    # Faktor Aktiviti Fizikal
    if 'Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu?' in row and row[
        'Berapa_kerap_anda_melakukan_aktiviti_fizikal_atau_senaman_dalam_seminggu?'] < 2:
        faktor_risiko += 1

    # Faktor Tidur
    if 'Berapa_jam_tidur_anda_setiap_malam?' in row and row['Berapa_jam_tidur_anda_setiap_malam?'] < 6:
        faktor_risiko += 1

    # Faktor Makanan Segera
    if 'Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses?' in row and row[
        'Adakah_anda_kerap_mengambil_makanan_segera_atau_makanan_diproses?'] in [1, 2]:  # Sering
        faktor_risiko += 1

    # TENTUKAN LEVEL RISIKO (RAMALAN)
    if kategori_bmi == 'Normal' and faktor_risiko == 0:
        return 'Risiko_Rendah'
    elif kategori_bmi == 'Normal' and faktor_risiko >= 1:
        return 'Risiko_Sederhana'
    elif kategori_bmi in ['Berlebihan_Berat', 'Kurang_Berat'] and faktor_risiko <= 1:
        return 'Risiko_Sederhana'
    elif kategori_bmi in ['Berlebihan_Berat', 'Kurang_Berat'] and faktor_risiko >= 2:
        return 'Risiko_Tinggi'
    elif kategori_bmi == 'Obesiti':
        return 'Risiko_Tinggi'
    else:
        return 'Risiko_Sederhana'

# Gunakan fungsi ramalan risiko
df_train['Level_Risiko'] = df_train.apply(ramalan_risiko_obesiti, axis=1)

print(f"\n✅ TABURAN LEVEL RISIKO (TRAINING):")
risiko_counts = df_train['Level_Risiko'].value_counts()
for risiko, count in risiko_counts.items():
    percentage = (count / len(df_train)) * 100
    print(f"   {risiko}: {count} samples ({percentage:.1f}%)")

# --- 3. Sediakan Features untuk Model (GAYA HIDUP SAHAJA) ---
columns_to_exclude = [bmi_col_name, 'Tinggi_cm', 'Berat_kg', 'Level_Risiko']
X_train = df_train.drop(columns=columns_to_exclude, errors='ignore').copy()

print(f"\n✅ MENGGUNAKAN {len(X_train.columns)} FAKTOR GAYA HIDUP UNTUK RAMALAN:")
for i, col in enumerate(X_train.columns, 1):
    print(f"   {i:2d}. {col}")

# --- 4. Preprocessing Features ---
le = LabelEncoder()
le_target = LabelEncoder()

# Handle categorical columns
for column in X_train.select_dtypes(include=['object']).columns:
    if X_train[column].nunique() > 1:
        X_train[column] = X_train[column].fillna(X_train[column].mode()[0])
        X_train[column] = le.fit_transform(X_train[column].astype(str))
    else:
        X_train = X_train.drop(columns=[column])

# Handle numeric columns
for column in X_train.select_dtypes(include=np.number).columns:
    X_train[column] = X_train[column].fillna(X_train[column].median())

# Encode target variable
y_train = le_target.fit_transform(df_train['Level_Risiko'])
class_names = le_target.classes_

print(f"\n🔧 SET FEATURES AKHIR: {X_train.shape[1]} faktor gaya hidup")
print(f"🎯 KELAS RISIKO: {class_names}")

# --- 5. Latih Model Decision Tree untuk Ramalan Risiko ---
print(f"\n🌳 MELATIH MODEL DECISION TREE UNTUK RAMALAN RISIKO...")

model = DecisionTreeClassifier(
    max_depth=5,
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42
)

model.fit(X_train, y_train)

print(f"✅ MODEL RAMALAN RISIKO BERJAYA DILATIH")
print(f"   Kedalaman Pokok: {model.get_depth()}")
print(f"   Bilangan Daun: {model.get_n_leaves()}")

# --- 6. Simpan Model dan Preprocessor DENGAN PICKLE ---
print(f"\n💾 MENYIMPAN MODEL DAN PREPROCESSOR DENGAN PICKLE...")

# Buat folder models jika tidak wujud
os.makedirs('models', exist_ok=True)

# ⚠️ FIX: GUNA PICKLE BUKAN JOBLIB, BINARY MODE
with open('models/risk_prediction_model.pkl', 'wb') as f:  # ⬅️ 'wb' NOT 'w'
    pickle.dump(model, f, protocol=pickle.HIGHEST_PROTOCOL)
print("✅ Model ramalan risiko disimpan sebagai 'models/risk_prediction_model.pkl'")

with open('models/label_encoder.pkl', 'wb') as f:
    pickle.dump(le, f, protocol=pickle.HIGHEST_PROTOCOL)
print("✅ Label encoder disimpan")

with open('models/target_encoder.pkl', 'wb') as f:
    pickle.dump(le_target, f, protocol=pickle.HIGHEST_PROTOCOL)
print("✅ Target encoder disimpan")

# Simpan feature names
feature_info = {
    'feature_names': X_train.columns.tolist(),
    'class_names': class_names.tolist(),
    'columns_to_exclude': columns_to_exclude
}

with open('models/feature_info.pkl', 'wb') as f:
    pickle.dump(feature_info, f, protocol=pickle.HIGHEST_PROTOCOL)
print("✅ Feature information disimpan")

# --- 7. Evaluasi Model pada Training Data ---
print(f"\n📊 EVALUASI MODEL RAMALAN PADA DATA TRAINING...")

y_train_pred = model.predict(X_train)

print("📈 LAPORAN RAMALAN RISIKO (TRAINING):")
print(classification_report(y_train, y_train_pred, target_names=class_names))

print(f"\n" + "=" * 70)
print("✅ LATIHAN MODEL SELESAI! FILE DISIMPAN DENGAN ENCODING YANG BETUL.")
print("=" * 70)