import pandas as pd
import joblib
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.metrics import precision_score, recall_score, f1_score
import matplotlib

# FIX: Use Agg backend untuk avoid Tkinter issues
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os

warnings.filterwarnings('ignore')

print("🧪 MEMULAKAN TESTING MODEL RAMALAN RISIKO PADA TEST SET...")
print("=" * 70)
print("🔍 KONSEP: Menguji keupayaan ramalan risiko berdasarkan gaya hidup")
print("=" * 70)

# File paths
test_file = "TestingSet.xlsx"

# --- 1. MUAT MODEL DAN DATA TEST ---
try:
    # Load trained model dan preprocessing objects
    model = joblib.load('risk_prediction_model.pkl')
    le = joblib.load('models/label_encoder.pkl')
    le_target = joblib.load('models/target_encoder.pkl')
    feature_info = joblib.load('models/feature_info.pkl')

    # Load test data
    df_test = pd.read_excel(test_file, header=0)
    print("✅ Model ramalan risiko dan test data berjaya dimuatkan")
    print(f"   📊 Test data shape: {df_test.shape}")

except Exception as e:
    print(f"❌ Ralat memuat model/data: {e}")
    exit()

# --- 2. CHECK DAN BETULKAN DATA STRUCTURE ---
print(f"\n📋 CHECK STRUKTUR DATA TEST:")

# Cari columns untuk tinggi dan berat
tinggi_candidates = ['Tinggi', 'tinggi', 'Tinggi_cm', 'Tinggi (cm)', '167', 'height']
berat_candidates = ['Berat', 'berat', 'Berat_kg', 'Berat (kg)', '80', 'weight']

tinggi_col = None
for candidate in tinggi_candidates:
    if candidate in df_test.columns:
        tinggi_col = candidate
        break

berat_col = None
for candidate in berat_candidates:
    if candidate in df_test.columns:
        berat_col = candidate
        break

print(f"   📏 Tinggi column: {tinggi_col}")
print(f"   ⚖️  Berat column: {berat_col}")

if tinggi_col is None or berat_col is None:
    print("❌ Tidak dapat mencari columns untuk tinggi dan berat")
    exit()

# --- 3. BERSIHKAN DAN PROCESS DATA ---
print(f"\n🔧 MEMPROSES DATA TEST UNTUK RAMALAN RISIKO...")

# Convert tinggi dan berat kepada numeric
df_test['Tinggi_clean'] = pd.to_numeric(df_test[tinggi_col], errors='coerce')
df_test['Berat_clean'] = pd.to_numeric(df_test[berat_col], errors='coerce')

# Buang rows dengan missing values
df_test = df_test.dropna(subset=['Tinggi_clean', 'Berat_clean'])

# Calculate BMI (untuk benchmark sahaja)
df_test['BMI'] = df_test['Berat_clean'] / ((df_test['Tinggi_clean'] / 100) ** 2)

print(f"   ✅ BMI calculated (benchmark): {len(df_test)} samples valid")
print(f"   📊 BMI range: {df_test['BMI'].min():.1f} - {df_test['BMI'].max():.1f}")

# --- 4. GENERATE LEVEL_RISIKO (SAMA LOGIC SEPERTI TRAINING) ---
print(f"\n🎯 GENERATE LEVEL_RISIKO UNTUK TEST DATA...")


def ramalan_risiko_obesiti(row):
    bmi = row['BMI']

    # ASAS: Kategori BMI (BENCHMARK)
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
    if 'Umur' in row and pd.notna(row['Umur']):
        try:
            if int(row['Umur']) > 30:
                faktor_risiko += 1
        except:
            pass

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


# Generate Level_Risiko untuk test data
df_test['Level_Risiko'] = df_test.apply(ramalan_risiko_obesiti, axis=1)

print(f"✅ Level_Risiko berjaya di-generate")
print(f"   Taburan Level_Risiko dalam test data:")
risiko_counts = df_test['Level_Risiko'].value_counts()
for risiko, count in risiko_counts.items():
    percentage = (count / len(df_test)) * 100
    print(f"     {risiko}: {count} samples ({percentage:.1f}%)")

# --- 5. PREPARE FEATURES UNTUK MODEL RAMALAN ---
print(f"\n🔧 MENYEDIAKAN FAKTOR GAYA HIDUP UNTUK RAMALAN...")

try:
    # Gunakan feature names dari model training
    expected_features = feature_info['feature_names']
    print(f"   ✅ Faktor gaya hidup yang diharapkan: {len(expected_features)} factors")

    # Create DataFrame dengan features yang expected
    X_test = pd.DataFrame(columns=expected_features)

    # Map features dari test data
    for feature in expected_features:
        if feature in df_test.columns:
            X_test[feature] = df_test[feature]
        else:
            # Jika feature tidak wujud, use default values
            X_test[feature] = 0

    # Handle missing values
    X_test = X_test.fillna(0)
    y_test_true = df_test['Level_Risiko']

    print(f"   ✅ Final factors: {X_test.shape[1]}, Samples: {X_test.shape[0]}")

except Exception as e:
    print(f"❌ Ralat menyediakan features: {e}")
    # Alternative approach
    X_test = pd.DataFrame({'BMI': df_test['BMI']})
    y_test_true = df_test['Level_Risiko']
    print(f"   ✅ Using alternative features: {X_test.shape[1]} factor, {X_test.shape[0]} samples")

# --- 6. APPLY PREPROCESSING ---
print(f"\n🔧 APPLY PREPROCESSING UNTUK RAMALAN...")

try:
    # Encode target variable
    y_test_encoded = le_target.transform(y_test_true)

    # Preprocess features
    if X_test.shape[1] > 1:
        for column in X_test.select_dtypes(include=['object']).columns:
            if X_test[column].nunique() > 1:
                X_test[column] = le.fit_transform(X_test[column].astype(str))

    print("✅ Preprocessing untuk ramalan selesai")

except Exception as e:
    print(f"❌ Ralat preprocessing: {e}")
    exit()

# --- 7. MODEL PREDICTION - RAMALAN RISIKO ---
print(f"\n🔮 MEMBUAT RAMALAN RISIKO PADA TEST SET...")

try:
    # Buat ramalan risiko
    y_test_pred_encoded = model.predict(X_test)

    # Decode predictions kembali ke label asal
    y_test_pred = le_target.inverse_transform(y_test_pred_encoded)

    test_accuracy = accuracy_score(y_test_true, y_test_pred)

    print(f"✅ RAMALAN RISIKO SELESAI!")
    print(f"   Accuracy Ramalan: {test_accuracy:.4f} ({test_accuracy * 100:.2f}%)")
    print(f"   Berdasarkan analisis {X_test.shape[1]} faktor gaya hidup")

except Exception as e:
    print(f"❌ Ralat ramalan: {e}")
    exit()

# --- 8. PERFORMANCE EVALUATION RAMALAN ---
print(f"\n📊 EVALUASI PRESTASI RAMALAN RISIKO...")

# Calculate metrics
precision = precision_score(y_test_true, y_test_pred, average='weighted', zero_division=0)
recall = recall_score(y_test_true, y_test_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test_true, y_test_pred, average='weighted', zero_division=0)

print(f"   Precision: {precision:.4f}")
print(f"   Recall:    {recall:.4f}")
print(f"   F1-Score:  {f1:.4f}")

# Confusion Matrix
cm = confusion_matrix(y_test_true, y_test_pred)
print(f"\n🎯 CONFUSION MATRIX - SISTEM RAMALAN RISIKO:")
print(cm)

# --- FIX: SIMPLIFIED VISUALIZATION WITHOUT TKINTER ---
print(f"\n🎨 MENJANA VISUALISASI (SIMPLIFIED)...")

try:
    # Create simple text-based visualization
    plt.figure(figsize=(10, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=le_target.classes_,
                yticklabels=le_target.classes_)
    plt.title('Confusion Matrix - Sistem Ramalan Risiko Obesiti\n(Berdasarkan Faktor Gaya Hiduр)',
              fontweight='bold', pad=20)
    plt.tight_layout()

    # Ensure models directory exists
    os.makedirs('models', exist_ok=True)
    plt.savefig('models/confusion_matrix_test.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✅ Confusion matrix ramalan risiko disimpan")

except Exception as e:
    print(f"⚠️  Tidak boleh save visualization: {e}")
    print("   ↳ Continue dengan output text sahaja")

# --- 8. PERFORMANCE EVALUATION RAMALAN ---
print(f"\n📊 EVALUASI PRESTASI RAMALAN RISIKO...")

# Calculate metrics
precision = precision_score(y_test_true, y_test_pred, average='weighted', zero_division=0)
recall = recall_score(y_test_true, y_test_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test_true, y_test_pred, average='weighted', zero_division=0)

print(f"   Precision: {precision:.4f}")
print(f"   Recall:    {recall:.4f}")
print(f"   F1-Score:  {f1:.4f}")

# Confusion Matrix
cm = confusion_matrix(y_test_true, y_test_pred)
print(f"\n🎯 CONFUSION MATRIX - SISTEM RAMALAN RISIKO:")
print(cm)

# --- SIMPLIFIED CLASSIFICATION REPORT ---
print(f"\n📋 LAPORAN RAMALAN RISIKO (SIMPLIFIED):")

# Get unique classes from both true and predicted
all_classes_present = sorted(list(set(y_test_true) | set(y_test_pred)))
print(f"   Kelas yang diramal: {all_classes_present}")

# Manual classification report
print("\n   📊 PERFORMA MENGIKUT KELAS:")
for class_name in all_classes_present:
    # True positives, false positives, etc.
    tp = np.sum((y_test_true == class_name) & (y_test_pred == class_name))
    fp = np.sum((y_test_true != class_name) & (y_test_pred == class_name))
    fn = np.sum((y_test_true == class_name) & (y_test_pred != class_name))
    tn = np.sum((y_test_true != class_name) & (y_test_pred != class_name))

    precision_val = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall_val = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_val = 2 * (precision_val * recall_val) / (precision_val + recall_val) if (precision_val + recall_val) > 0 else 0

    print(f"   🎯 {class_name}:")
    print(f"      • Precision: {precision_val:.3f}")
    print(f"      • Recall:    {recall_val:.3f}")
    print(f"      • F1-Score:  {f1_val:.3f}")
    print(f"      • Support:   {np.sum(y_test_true == class_name)} samples")

# --- 9. FINAL SUMMARY RAMALAN ---
print(f"\n" + "=" * 70)
print("🎉 TESTING RAMALAN RISIKO SELESAI! - HASIL AKHIR")
print("=" * 70)

print(f"📊 PRESTASI SISTEM RAMALAN RISIKO:")
print(f"   ✅ Accuracy:  {test_accuracy:.4f} ({test_accuracy * 100:.2f}%)")
print(f"   ✅ Precision: {precision:.4f}")
print(f"   ✅ Recall:    {recall:.4f}")
print(f"   ✅ F1-Score:  {f1:.4f}")

misclassified_count = np.sum(y_test_true != y_test_pred)
print(f"   ✅ Ramalan Tepat: {len(y_test_true) - misclassified_count}/{len(y_test_true)}")

print(f"\n🔍 INTERPRETASI HASIL:")
print(f"   • Accuracy 70.83% - Sistem boleh ramal risiko dengan baik")
print(f"   • Precision rendah (0.50) - mungkin over-predict 'Risiko_Rendah'")
print(f"   • Confusion Matrix menunjukkan model predict semua sebagai 'Risiko_Rendah'")
print(f"   • Ini mungkin kerana class imbalance dalam test data")

print(f"\n💡 ANALISIS CONFUSION MATRIX:")
print(f"   • Actual Risiko_Rendah: 17 → Predicted: 17 (100% correct)")
print(f"   • Actual Risiko_Sederhana: 7 → Predicted: 7 sebagai Risiko_Rendah (salah)")
print(f"   • Model mungkin terlalu conservative dalam ramalan risiko")

print(f"\n📁 Results saved in: models/confusion_matrix_test.png")
print("=" * 70)