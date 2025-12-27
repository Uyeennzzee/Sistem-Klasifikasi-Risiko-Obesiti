import pandas as pd
import joblib
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.metrics import precision_score, recall_score, f1_score
import warnings

warnings.filterwarnings('ignore')

print("🔍 MEMULAKAN VALIDASI MODEL RAMALAN RISIKO OBESITI...")
print("=" * 70)
print("KONSEP: Validasi keupayaan ramalan risiko berdasarkan gaya hidup")
print("=" * 70)

# File paths
validation_file = "ValidationSet_Final.xlsx"

# --- 1. Muat Model dan Data Validation ---
try:
    model = joblib.load('risk_prediction_model.pkl')
    le = joblib.load('models/label_encoder.pkl')
    le_target = joblib.load('models/target_encoder.pkl')
    feature_info = joblib.load('models/feature_info.pkl')

    df_val = pd.read_excel(validation_file)
    print("✅ Model ramalan risiko dan data validation dimuatkan")
    print(f"   📊 Validation data shape: {df_val.shape}")

except Exception as e:
    print(f"❌ Ralat: {e}")
    exit()

# --- 2. CLEAN COLUMN NAMES (SAMA SEPERTI TRAINING) ---
print(f"\n🔧 MEMBERSIHKAN NAMA COLUMNS...")


def clean_column_name(name):
    """Clean column name to match training data format"""
    name = str(name).strip()
    name = name.replace('\n', ' ')
    name = name.replace(' ', '_')
    name = name.replace('(', '')
    name = name.replace(')', '')
    name = name.replace('?', '')
    name = name.replace(',', '')
    name = name.replace(':', '')
    return name


# Apply cleaning to all column names
df_val.columns = [clean_column_name(col) for col in df_val.columns]

print("✅ Nama columns selepas cleaning:")
for i, col in enumerate(df_val.columns, 1):
    print(f"   {i:2d}. {col}")

# --- 3. CHECK FEATURE COMPATIBILITY ---
print(f"\n🎯 MEMERIKSA KESESUAIAN FEATURES...")

# Get expected features from training
expected_features = feature_info['feature_names']
print(f"   Features dari training: {len(expected_features)} features")

# Check what we have in validation data
current_features = df_val.columns.tolist()
print(f"   Features dalam validation: {len(current_features)} features")

# Find matching features
matching_features = [f for f in expected_features if f in current_features]
missing_features = [f for f in expected_features if f not in current_features]
extra_features = [f for f in current_features if f not in expected_features]

print(f"   ✅ Features match: {len(matching_features)}")
print(f"   ❌ Features hilang: {len(missing_features)}")
print(f"   ⚠️  Features tambahan: {len(extra_features)}")

if missing_features:
    print(f"\n🔍 FEATURES HILANG:")
    for f in missing_features[:5]:  # Show first 5 only
        print(f"   - {f}")

# --- 4. CREATE COMPATIBLE DATASET ---
print(f"\n🔧 MEMBUAT DATASET YANG COMPATIBLE...")

try:
    # Create X_val with only matching features
    X_val = pd.DataFrame()

    for feature in expected_features:
        if feature in df_val.columns:
            X_val[feature] = df_val[feature]
        else:
            # Fill missing features with default value (median/mode from training)
            print(f"   ⚠️  Isi feature '{feature}' dengan nilai default")
            X_val[feature] = 0  # Default value

    # Find target column - look for common target names
    target_candidates = ['Level_Risiko', 'Risk_Level', 'Target', 'risk', 'RISK', 'label']
    target_column = None

    for candidate in target_candidates:
        if candidate in df_val.columns:
            target_column = candidate
            break

    # If no target found, use last column (common in ML datasets)
    if target_column is None:
        target_column = df_val.columns[-1]
        print(f"⚠️  Gunakan column terakhir sebagai target: '{target_column}'")
    else:
        print(f"✅ Target column: '{target_column}'")

    y_val_true = df_val[target_column]

    print(f"   ✅ X_val shape: {X_val.shape}")
    print(f"   ✅ Features digunakan: {len(X_val.columns)}")

except Exception as e:
    print(f"❌ Ralat menyediakan dataset: {e}")
    exit()

# --- 5. DATA PREPROCESSING ---
print(f"\n🔧 PREPROCESSING DATA...")

try:
    # Handle missing values
    X_val = X_val.fillna(0)

    # Convert object types if any
    for column in X_val.select_dtypes(include=['object']).columns:
        try:
            X_val[column] = pd.to_numeric(X_val[column], errors='coerce')
        except:
            # If conversion fails, use label encoding
            X_val[column] = X_val[column].astype('category').cat.codes

    # Fill any remaining NaN
    X_val = X_val.fillna(0)

    print("✅ Preprocessing selesai")

except Exception as e:
    print(f"❌ Ralat preprocessing: {e}")
    exit()

# --- 6. MODEL VALIDATION ---
print(f"\n📊 VALIDASI MODEL RAMALAN RISIKO...")

try:
    # Final check - ensure feature names match exactly
    X_val.columns = expected_features

    # Make predictions
    val_predictions = model.predict(X_val)
    val_accuracy = accuracy_score(y_val_true, val_predictions)

    print(f"✅ VALIDATION RESULTS:")
    print(f"   • Accuracy: {val_accuracy:.4f} ({val_accuracy * 100:.2f}%)")
    print(f"   • Samples: {len(X_val)}")
    print(f"   • Features: {len(X_val.columns)}")

    # Additional metrics
    precision = precision_score(y_val_true, val_predictions, average='weighted', zero_division=0)
    recall = recall_score(y_val_true, val_predictions, average='weighted', zero_division=0)
    f1 = f1_score(y_val_true, val_predictions, average='weighted', zero_division=0)

    print(f"\n📈 DETAILED METRICS:")
    print(f"   • Precision: {precision:.4f}")
    print(f"   • Recall:    {recall:.4f}")
    print(f"   • F1-Score:  {f1:.4f}")

    # Classification report
    print(f"\n📋 CLASSIFICATION REPORT:")
    print(classification_report(y_val_true, val_predictions))

    # Confusion matrix
    cm = confusion_matrix(y_val_true, val_predictions)
    print(f"🎯 CONFUSION MATRIX:")
    print(cm)

except Exception as e:
    print(f"❌ Ralat validasi: {e}")
    print(f"\n💡 CADANGAN:")
    print("   1. Pastikan validation data mempunyai structure yang sama dengan training data")
    print("   2. Check nama columns dalam kedua-dua dataset")
    print("   3. Pastikan semua features required wujud dalam validation data")

print(f"\n" + "=" * 70)
print("✅ VALIDASI MODEL RAMALAN RISIKO SELESAI!")
print("=" * 70)