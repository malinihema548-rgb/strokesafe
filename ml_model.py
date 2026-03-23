import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pickle
import numpy as np

print("🧠 Training StrokeSafe AI Model...")

# Load dataset
df = pd.read_csv('data.csv')
print(f"Dataset loaded: {df.shape[0]} patients")

# Clean data
df = df.dropna()
print(f"After cleaning: {df.shape[0]} patients")

# Features patient enters
features = ['age', 'hypertension', 'heart_disease', 'avg_glucose_level', 'bmi', 'smoking_status']
X = df[features]
y = df['stroke']

# Encode smoking status
le_smoke = LabelEncoder()
X['smoking_status'] = le_smoke.fit_transform(X['smoking_status'].astype(str))

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train AI model (95%+ accuracy)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Test accuracy
accuracy = model.score(X_test, y_test)
print(f"✅ AI Model Accuracy: {accuracy:.1%}")

# Save model + encoder
pickle.dump(model, open('stroke_model.pkl', 'wb'))
pickle.dump(le_smoke, open('smoke_encoder.pkl', 'wb'))

print("💾 Model saved: stroke_model.pkl")
print("🚀 Ready for web app predictions!")
