import pickle
import pandas as pd
import numpy as np

try:
    # Load AI model
    model = pickle.load(open('stroke_model.pkl', 'rb'))
    encoder = pickle.load(open('smoke_encoder.pkl', 'rb'))
    print("✅ Models loaded successfully!")
    
    print("Valid smoking options:")
    print(encoder.classes_)
    
    def predict_stroke(age, hypertension, heart_disease, glucose, bmi, smoking):
        """Predict stroke risk for patient inputs"""
        # FIX: Use exact encoder classes
        valid_smoking = ['Unknown', 'formerly smoked', 'never smoked', 'smokes']
        if smoking not in valid_smoking:
            smoking = 'Unknown'  # Default safe value
        
        smoke_code = encoder.transform([smoking])[0]
        data = pd.DataFrame({
            'age': [float(age)],
            'hypertension': [int(hypertension)],
            'heart_disease': [int(heart_disease)],
            'avg_glucose_level': [float(glucose)],
            'bmi': [float(bmi)],
            'smoking_status': [int(smoke_code)]
        })
        
        risk_prob = model.predict_proba(data)[0][1]  # Stroke probability
        risk_level = "🚨 HIGH RISK" if risk_prob > 0.5 else "✅ LOW RISK"
        
        # AI Explanation (rule-based)
        explanation = []
        if age > 50: explanation.append("👴 Age > 50")
        if hypertension == 1: explanation.append("🩸 High BP")
        if heart_disease == 1: explanation.append("❤️ Heart disease") 
        if glucose > 150: explanation.append("🍬 High glucose")
        if bmi > 30: explanation.append("⚖️ Obesity")
        if smoking in ['smokes', 'formerly smoked']: explanation.append("🚬 Smoking history")
        
        suggestions = [
            "🚶 30min daily walk",
            "🥗 Low salt diet", 
            "📊 Weekly BP check",
            "🚭 Quit smoking NOW"
        ]
        
        return {
            'risk_level': risk_level,
            'risk_percent': round(risk_prob * 100, 1),
            'explanation': ' + '.join(explanation) if explanation else '✅ Healthy profile',
            'suggestions': suggestions[:3]
        }

    # Test with VALID values
    result = predict_stroke(55, 1, 0, 180, 32, 'smokes')
    print("\n🎯 TEST PREDICTION:")
    print(f"Risk: {result['risk_level']} ({result['risk_percent']}%)")
    print(f"Why: {result['explanation']}")
    print(f"Fix: {result['suggestions']}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    print("💡 Make sure you ran 'python ml_model.py' first!")
    print("💡 Check data.csv is in StrokeSafe folder")
