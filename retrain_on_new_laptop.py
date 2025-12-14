"""
RETRAIN MODEL ON NEW LAPTOP
Run this once on any new machine to ensure compatibility
"""

import pandas as pd
import pickle
import sys
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score

print("=" * 80)
print("🎓 RETRAINING MODEL FOR THIS LAPTOP")
print("=" * 80)
print()

# Check Python version
print(f"Python version: {sys.version}")

# Check library versions
try:
    import sklearn
    print(f"scikit-learn version: {sklearn.__version__}")
except:
    print("⚠️  scikit-learn not found - installing...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "scikit-learn"])

print()

# STEP 1: Load your training data
print("📥 Looking for training data Excel file...")
print()

# Option 1: Excel file in same folder
import os
excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx')]

if excel_files:
    print("Found Excel files:")
    for i, f in enumerate(excel_files, 1):
        print(f"  {i}. {f}")
    
    if len(excel_files) == 1:
        file_path = excel_files[0]
        print(f"\n✅ Using: {file_path}")
    else:
        choice = input("\nEnter file number to use (or press Enter for first): ")
        idx = int(choice) - 1 if choice else 0
        file_path = excel_files[idx]
else:
    print("❌ No Excel file found in current directory!")
    print()
    print("Please put your training Excel file here:")
    print("  - File name: Suggestion_HR_dept_For_Model_training.xlsx")
    print("  - Must have columns: 'Suggestion' and 'Priority'")
    sys.exit(1)

# STEP 2: Load and prepare data
print(f"\n📊 Loading data from {file_path}...")
df = pd.read_excel(file_path)
df.columns = df.columns.str.strip()
df['Suggestion'] = df['Suggestion'].str.strip()
df['Priority'] = df['Priority'].str.strip()

priority_map = {'High': 'high', 'Medium': 'medium', 'Low': 'low'}
df['Priority'] = df['Priority'].map(priority_map)

print(f"✅ Loaded {len(df)} training examples")
print(f"\nPriority distribution:")
print(df['Priority'].value_counts())
print()

X_text = df['Suggestion'].values
y = df['Priority'].values

# STEP 3: Train model
print("🎓 Training model...")

vectorizer = TfidfVectorizer(
    max_features=800,
    ngram_range=(1, 4),
    analyzer='word',
    min_df=1,
    max_df=0.95,
    sublinear_tf=True
)

X_tfidf = vectorizer.fit_transform(X_text)
X_dense = X_tfidf.toarray()

model = GradientBoostingClassifier(
    n_estimators=500,
    max_depth=5,
    learning_rate=0.05,
    subsample=0.8,
    random_state=42
)

model.fit(X_dense, y)

# STEP 4: Verify
train_pred = model.predict(X_dense)
train_acc = accuracy_score(y, train_pred)

print(f"✅ Training complete!")
print(f"🎯 Training accuracy: {train_acc*100:.1f}%")
print()

# Test on critical examples
print("🧪 Testing on critical examples...")
test_cases = [
    "Term Life Insurance for OTR Team visiting UGM & OCP's- High Risk Work environments",
    "Office Uniform with JK Tyre Branding for All the employee",
    "Job rotation should be mandatory every three years",
    "HYBRID SCHEDULE FOR EMPLOYEES"
]

for text in test_cases:
    features = vectorizer.transform([text]).toarray()
    prediction = model.predict(features)[0]
    prob = model.predict_proba(features)[0]
    conf = max(prob) * 100
    
    print(f"  {text[:50]}...")
    print(f"  → {prediction.upper()} ({conf:.1f}% confidence)")

# STEP 5: Save models
print()
print("💾 Saving models...")

with open('priority_final_model.pkl', 'wb') as f:
    pickle.dump(model, f)

with open('priority_final_vectorizer.pkl', 'wb') as f:
    pickle.dump(vectorizer, f)

print("✅ Saved: priority_final_model.pkl")
print("✅ Saved: priority_final_vectorizer.pkl")

print()
print("=" * 80)
print("✅ SUCCESS! Model is now trained for this laptop!")
print("=" * 80)
print()
print("Next steps:")
print("  1. Delete old database: rm demo_suggestions.db")
print("  2. Run setup: python setup_demo.py")
print("  3. Start demo!")
print()

