# Save as: check_all_files.py
import os

print("🔍 CHECKING ALL FILES IN PROJECT...")
print("=" * 50)

all_pkl_files = []

for root, dirs, files in os.walk('.'):
    # Skip virtual environment folders
    if '.venv' in root or '__pycache__' in root:
        continue

    for file in files:
        if file.endswith('.pkl'):
            full_path = os.path.join(root, file)
            size = os.path.getsize(full_path) / 1024  # KB
            all_pkl_files.append((full_path, size))

            print(f"📁 {root}/")
            print(f"   📄 {file} ({size:.1f} KB)")

print("\n" + "=" * 50)
print(f"📊 TOTAL .pkl FILES FOUND: {len(all_pkl_files)}")

if all_pkl_files:
    print("\n📋 LIST OF ALL .pkl FILES:")
    for i, (path, size) in enumerate(all_pkl_files, 1):
        print(f"{i}. {path} ({size:.1f} KB)")
else:
    print("\n❌ NO .pkl FILES FOUND IN PROJECT!")

# Also check for model files with other extensions
print("\n🔍 CHECKING FOR MODEL FILES (any extension)...")
model_files = []
for root, dirs, files in os.walk('.'):
    if '.venv' in root:
        continue
    for file in files:
        lower_file = file.lower()
        if ('model' in lower_file or 'risk' in lower_file or 'prediction' in lower_file) and not file.endswith('.py'):
            full_path = os.path.join(root, file)
            model_files.append(full_path)

if model_files:
    print(f"\n✅ FOUND {len(model_files)} MODEL-RELATED FILES:")
    for file in model_files:
        print(f"   - {file}")
else:
    print("\n❌ NO MODEL FILES FOUND!")