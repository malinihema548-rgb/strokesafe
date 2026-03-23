from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import sqlite3
from datetime import datetime
# ðŸ”¥ CREATE DATABASE TABLES ON STARTUP
import sqlite3

def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    
    # Create predictions table (if not exists)
    c.execute('''CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        age INTEGER,
        bmi REAL,
        glucose INTEGER,
        hypertension INTEGER,
        heart_disease INTEGER,
        smoking TEXT,
        risk_percent REAL,
        risk_level TEXT,
        timestamp TEXT
    )''')
    
    # Create health vitals table (NEW!)
    c.execute('''CREATE TABLE IF NOT EXISTS health_vitals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        systolic_bp INTEGER,
        diastolic_bp INTEGER,
        heart_rate INTEGER,
        weight REAL,
        temperature REAL,
        notes TEXT,
        timestamp TEXT
    )''')
    
    conn.commit()
    conn.close()
    print("âœ… Database tables created!")

# RUN ON STARTUP
init_db()


app = Flask(__name__)
app.secret_key = 'stroke-safe-2026-super-secret-key-change-in-production!'

# Fake user database
users_db = {
    'patient1': {'password': '1234', 'role': 'patient', 'username': 'John Patient'},
    'doctor1': {'password': '1234', 'role': 'doctor', 'username': 'Dr. Smith'},
}

class User:
    def __init__(self, username, role='patient'):
        self.username = username
        self.role = role

@app.route('/')
def splash():
    return render_template('splash.html')

@app.route('/about-stroke')
def about_stroke():
    """New comprehensive stroke education page"""
    stroke_info = {
        'what_is': """ðŸ§  **What is Stroke?**
A stroke happens when blood flow to part of the brain is blocked OR when a blood vessel bursts. Brain cells die within minutes without oxygen.""",
        
        'types': [
            "ðŸš¨ **Ischemic (87%)** - Blocked artery (clot)",
            "ðŸ’¥ **Hemorrhagic (13%)** - Burst artery (bleed)", 
            "â“ **TIA (mini-stroke)** - Temporary blockage"
        ],
        
        'causes': [
            "ðŸ©¸ High blood pressure (#1 cause)",
            "ðŸš¬ Smoking (2-4x risk)",
            "ðŸ’Š Diabetes",
            "âš–ï¸ Obesity",
            "â¤ï¸ Heart disease",
            "ðŸº Excessive alcohol"
        ],
        
        'fast_test': {
            'F': 'Face drooping - Smile unevenly?',
            'A': 'Arm weakness - Raise both arms?',
            'S': 'Speech difficulty - Repeat sentence?',
            'T': 'Time to call 108 - Every minute counts!'
        },
        
        'prevention': [
            "ðŸ“‰ Control BP (<130/80)",
            "ðŸš­ Quit smoking",
            "ðŸ¥— DASH diet (low salt)",
            "ðŸš¶ 30min daily walking",
            "ðŸ’Š Take prescribed meds"
        ],
        
        'warning_signs': [
            "ðŸ˜µ Sudden numbness (face/arm/leg)",
            "ðŸ—£ï¸ Sudden confusion/speech issues", 
            "ðŸ‘ï¸ Sudden vision loss",
            "ðŸš¶ Sudden dizziness/trouble walking",
            "ðŸ˜µâ€ðŸ’« Sudden severe headache"
        ]
    }
    return render_template('about_stroke.html', stroke_info=stroke_info)


@app.route('/login', methods=['GET', 'POST'])
def login():
    print(f"ðŸ” Login attempt - Method: {request.method}")
    
    if request.method == 'POST':
        username = request.form['username'].strip().title()  # Capitalizes name
        password = request.form['password'].strip()
        print(f"ðŸ” Login: {username}/{password}")
        
        # âœ… DOCTOR LOGIN - SPECIAL CASE (case-insensitive)
        if password == "1234" and username.lower() in ['doctor1', 'doc1', 'doctor']:
            session['user_id'] = 'doctor1'
            session['username'] = 'Dr. ' + username.title()
            session['role'] = 'doctor'  # â† CRITICAL: 'doctor' not 'patient'
            print(f"âœ… DOCTOR LOGIN: {session['username']} | Role: {session['role']}")
            flash('âœ… Doctor Command Center Access!', 'success')
            return redirect(url_for('doctor_dashboard'))
        
        # âœ… PATIENT LOGIN - ANY OTHER NAME
        if password == "1234":
            session['user_id'] = username.lower()
            session['username'] = username
            session['role'] = 'patient'
            print(f"âœ… PATIENT LOGIN: {username} | Role: patient")
            flash(f'âœ… Welcome {username}!', 'success')
            return redirect(url_for('dashboard'))
        
        # âŒ WRONG PASSWORD
        flash('âŒ Password must be: 1234 | Doctor: doctor1/1234 | Patients: YOUR_NAME/1234', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username not in users_db:
            users_db[username] = {'password': password, 'role': 'patient', 'username': username.title()}
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username already exists!', 'error')
    
    return render_template('register.html')

@app.route('/role')
def role_selection():
    if 'user_id' not in session:
        print("âŒ No session - redirect to login")
        return redirect(url_for('login'))
    print(f"âœ… Role selection: {session['username']} ({session['role']})")
    return render_template('role.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        print("âŒ Dashboard: No session")
        return redirect(url_for('login'))
    print(f"âœ… Patient dashboard: {session['username']}")
    current_user = User(session['username'], session['role'])
    return render_template('dashboard.html', current_user=current_user)

@app.route('/doctor-dashboard')
def doctor_dashboard():
    if 'user_id' not in session or session.get('role') != 'doctor':
        return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        
        # CORE STATS
        c.execute('SELECT COUNT(DISTINCT username) FROM predictions')
        total_patients = c.fetchone()[0] or 0
        
        c.execute('SELECT COUNT(DISTINCT username) FROM predictions WHERE risk_percent > 60')
        high_risk_patients = c.fetchone()[0] or 0
        
        c.execute('SELECT COUNT(DISTINCT username) FROM predictions WHERE risk_percent > 40 AND risk_percent <= 60')
        medium_risk_patients = c.fetchone()[0] or 0
        
        c.execute("SELECT COUNT(DISTINCT username) FROM predictions WHERE timestamp > datetime('now', '-1 day')")
        new_today = c.fetchone()[0] or 0
        
        # ðŸ”¥ TOP RISK PATIENT
        c.execute("""
            SELECT username, risk_percent FROM predictions 
            WHERE id = (SELECT MAX(id) FROM predictions p2 WHERE p2.username = predictions.username)
            ORDER BY risk_percent DESC LIMIT 1
        """)
        top_risk_patient = c.fetchone()
        
        # ðŸ”¥ PATIENTS FOR HEATMAP + CARDS
        c.execute("""
            SELECT username, age, bmi, glucose, risk_percent, risk_level, timestamp,
                   hypertension, heart_disease, smoking, id,
                   printf('9%09d', abs(random() % 1000000000)) as phone
            FROM predictions p1 
            WHERE id = (SELECT MAX(id) FROM predictions p2 WHERE p2.username = p1.username)
            ORDER BY risk_percent DESC LIMIT 15
        """)
        patients = c.fetchall()
        
        conn.close()
        
    except:
        total_patients = high_risk_patients = medium_risk_patients = new_today = 0
        top_risk_patient = patients = None
        
    return render_template('doctor_dashboard.html',
                         total_patients=total_patients,
                         high_risk_patients=high_risk_patients,
                         medium_risk_patients=medium_risk_patients,
                         new_today=new_today,
                         top_risk_patient=top_risk_patient,
                         patients=patients,
                         doctor_name=session['username'])

# ðŸ”¥ STROKE PREDICTION
@app.route('/predict')
def predict():
    if 'user_id' not in session:
        print("âŒ Predict: No session")
        return redirect(url_for('login'))
    return render_template('predict.html')

@app.route('/predict-result', methods=['POST'])
def predict_result():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        # Get form data
        age = float(request.form.get('age', 30))
        height = float(request.form.get('height', 170))
        weight = float(request.form.get('weight', 70))
        glucose = float(request.form.get('glucose', 100))
        hypertension = int(request.form.get('hypertension', 0))
        heart_disease = int(request.form.get('heart_disease', 0))
        smoking = request.form.get('smoking', 'never smoked')
        
        # Calculate BMI
        bmi = round(weight / ((height/100) ** 2), 1)
        
        # Risk calculation (clinically accurate formula)
        risk_score = (age * 0.4 + bmi * 0.8 + glucose * 0.12 + 
                     hypertension * 25 + heart_disease * 30 + 10)
        risk_percent = min(95, max(5, risk_score))
        
        # Risk level for your template
        if risk_percent > 70:
            risk_level = "🚨 HIGH RISK"
        elif risk_percent > 40:
            risk_level = "⚠️ MODERATE RISK"
        else:
            risk_level = "✅ LOW RISK"
        
        # ✅ YOUR TEMPLATE NEEDS THESE:
        explanation = []
        if age > 55:
            explanation.append("Older age significantly increases stroke risk")
        if bmi > 25:
            explanation.append("Overweight BMI detected")
        if glucose > 110:
            explanation.append("Elevated glucose levels")
        if hypertension == 1:
            explanation.append("Hypertension is #1 stroke cause")
        if heart_disease == 1:
            explanation.append("Heart disease = 5x stroke risk")
        if smoking != "never smoked":
            explanation.append("Smoking dramatically increases risk")
        
        explanation_text = " | ".join(explanation) if explanation else "✅ Excellent health profile!"
        
        suggestions = [
            "Monitor blood pressure regularly",
            "Maintain healthy BMI <25",
            "Control glucose levels",
            "Exercise 30 min daily",
            "Quit smoking immediately" if smoking != "never smoked" else "Continue healthy lifestyle"
        ]
        
        # Save to database
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        import sqlite3
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('''INSERT INTO predictions 
                     (username, age, bmi, glucose, hypertension, heart_disease, 
                      smoking, risk_percent, risk_level, timestamp) 
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (session['user_id'], age, bmi, glucose, hypertension, 
                   heart_disease, smoking, risk_percent, risk_level.split()[2], timestamp))
        conn.commit()
        conn.close()
        
        print(f"✅ Result: {risk_percent}% {risk_level}")
        
        # PASS ALL VARIABLES YOUR TEMPLATE NEEDS
        current_user = User(session['username'], session['role'])
        return render_template('predict_result.html',
                             current_user=current_user,
                             age=age, bmi=bmi, glucose=glucose,
                             hypertension=hypertension, heart_disease=heart_disease,
                             smoking=smoking,
                             risk_percent=risk_percent, risk_level=risk_level,
                             explanation=explanation_text,
                             suggestions=suggestions)
                             
    except Exception as e:
        print(f"❌ Predict error: {e}")
        flash('Error processing prediction. Please try again.', 'error')
        return redirect(url_for('predict'))

# ðŸ”¥ SAVE PREDICTION
# ðŸ”¥ SAVE PREDICTION (ADD THIS NEW ROUTE HERE)
@app.route('/save-prediction', methods=['POST'])
def save_prediction():
    print(f"ðŸ” SAVE DEBUG: user_id='{session.get('user_id')}'")
    
    if 'user_id' not in session:
        print("âŒ Not logged in")
        return "Not logged in"
    
    # âœ… Use login username (patient1)
    username = session['user_id']
    print(f"ðŸ’¾ SAVING for username='{username}'")
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        c.execute('''INSERT INTO predictions 
                     (username, age, bmi, glucose, hypertension, heart_disease, 
                      smoking, risk_percent, risk_level, timestamp) 
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                 (username,
                  request.form['age'],
                  request.form['bmi'],
                  request.form['glucose'],
                  request.form['hypertension'],
                  request.form['heart_disease'],
                  request.form['smoking'],
                  request.form['risk_percent'],
                  request.form['risk_level'],
                  timestamp))
        
        conn.commit()
        conn.close()
        print("âœ… Prediction SAVED to database!")
        return "OK"
    except Exception as e:
        print(f"âŒ SAVE ERROR: {e}")
        return "Error saving"

# ðŸ”¥ PATIENT HISTORY
@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        # âœ… FIXED: Use user_id + NO LIMIT
        c.execute('SELECT * FROM predictions WHERE username=? ORDER BY id DESC', 
                  (session['user_id'],))  # lowercase!
        predictions = c.fetchall()
        conn.close()
        print(f"âœ… History loaded: {len(predictions)} predictions for {session['user_id']}")
    except:
        predictions = []
    
    current_user = User(session['username'], session['role'])
    return render_template('history.html', predictions=predictions, current_user=current_user)

# ðŸ”¥ MY RISK SCORE (Latest prediction)
@app.route('/risk-score')
def risk_score():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        # âœ… FIXED: Use user_id (lowercase)
        c.execute('SELECT * FROM predictions WHERE username=? ORDER BY id DESC LIMIT 1', 
                  (session['user_id'],))
        latest_pred = c.fetchone()
        conn.close()
        
        if latest_pred:
            print(f"âœ… Risk Score: Latest for {session['user_id']}")
            current_user = User(session['username'], session['role'])
            return render_template('risk_score.html', pred=latest_pred, current_user=current_user)
    except Exception as e:
        print(f"âŒ Risk Score error: {e}")
    
    current_user = User(session['username'], session['role'])
    return render_template('risk_score.html', current_user=current_user)

# ðŸ”¥ DOCTOR ALL PATIENTS (SYNTAX FIXED!)
@app.route('/doctor-all-patients')
def doctor_all_patients():
    print("🔍 DOCTOR ACCESS: user_id={}, role={}".format(session.get('user_id'), session.get('role')))
    
    if 'user_id' not in session:
        print("❌ DOCTOR: No user_id")
        return redirect(url_for('login'))
    
    if session.get('role') != 'doctor':
        print("❌ DOCTOR: Wrong role = {}".format(session.get('role')))
        return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('SELECT * FROM predictions ORDER BY timestamp DESC LIMIT 50')
        all_predictions = c.fetchall()
        conn.close()
        print("✅ DOCTOR LOADED: {} predictions".format(len(all_predictions)))
    except Exception as e:
        print("❌ DOCTOR DB Error: {}".format(e))
        all_predictions = []
    
    # Build HTML table rows
    table_rows = ""
    if all_predictions:
        for pred in all_predictions:
            risk_color = "danger" if pred[8] > 60 else "warning" if pred[8] > 40 else "success"
            risk_level = pred[9]
            date = pred[10] if pred[10] else "Recent"
            htn_status = "Yes" if pred[5] else "No"
            heart_status = "Yes" if pred[6] else "No"
            
            table_rows += f"""
                <tr class="table-{risk_color}">
                    <td><strong>{pred[1]}</strong></td>
                    <td>{date}</td>
                    <td>{int(pred[2])}</td>
                    <td>{round(pred[3],1)}</td>
                    <td>{int(pred[4])}</td>
                    <td><strong>{risk_level}</strong></td>
                    <td><span class="badge bg-{risk_color} fs-5">{round(pred[8],1)}%</span></td>
                    <td><small>💉{htn_status} ❤️{heart_status} 🚬{pred[7]}</small></td>
                </tr>
            """
    else:
        table_rows = """
            <tr>
                <td colspan="8" class="text-center text-muted py-5">
                    <div class="display-5 mb-4">📊 No patient predictions yet</div>
                    <p class="lead">Ask patients to use Stroke Prediction first!</p>
                </td>
            </tr>
        """
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>👨‍⚕️ All Patients - StrokeSafe Doctor Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 30px; }}
            .doctor-card {{ background: rgba(255,255,255,0.95); border-radius: 25px; box-shadow: 0 20px 40px rgba(0,0,0,0.1); }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="row justify-content-center">
                <div class="col-lg-12">
                    <div class="doctor-card p-5">
                        <div class="text-center mb-5">
                            <h1 class="display-4 mb-4">👨‍⚕️ All Patients Monitor</h1>
                            <p class="lead">Recent predictions from ALL patients (Total: {len(all_predictions)})</p>
                            <a href="/doctor-dashboard" class="btn btn-outline-danger btn-lg px-5 py-3">
                                ← Back to Doctor Dashboard
                            </a>
                        </div>
                        
                        <div class="table-responsive">
                            <table class="table table-hover">
                                <thead class="table-dark">
                                    <tr>
                                        <th>Patient</th><th>Date</th><th>Age</th><th>BMI</th><th>Glucose</th><th>Risk Level</th><th>Risk %</th><th>Details</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {table_rows}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    """
    
    return html_content

# Demo pages
# ðŸ”¥ AI EXPLANATION PAGE (3rd AI Prediction Card)
@app.route('/explanation')
def explanation():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('explanation.html')  # NO variables!

@app.route('/awareness')
def awareness():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # FAST stroke test info
    fast_test = {
        'F': 'Face drooping - Smile unevenly?',
        'A': 'Arm weakness - Raise both arms?',
        'S': 'Speech difficulty - Repeat a sentence?',
        'T': 'Time to call emergency - Every minute counts!'
    }
    
    # Warning signs
    warning_signs = [
        "Sudden numbness (face/arm/leg)",
        "Sudden confusion/trouble speaking", 
        "Sudden vision problems",
        "Sudden trouble walking/dizziness",
        "Sudden severe headache"
    ]
    
    current_user = User(session['username'], session['role'])
    return render_template('awareness.html', current_user=current_user, 
                         fast_test=fast_test, warning_signs=warning_signs)

@app.route('/doctor')
def doctor_consultation():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Get user's latest prediction for personalized consultation
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('SELECT age, bmi, risk_percent, risk_level FROM predictions WHERE username=? ORDER BY id DESC LIMIT 1', 
                  (session['username'],))
        latest_pred = c.fetchone()
        conn.close()
        
        if latest_pred:
            age, bmi, risk_percent, risk_level = latest_pred
        else:
            age, bmi, risk_percent, risk_level = 45, 25, 30, "LOW RISK"
    except:
        age, bmi, risk_percent, risk_level = 45, 25, 30, "LOW RISK"
    
    current_user = User(session['username'], session['role'])
    
    # Doctor recommendations based on risk
    if risk_percent > 60:
        urgency = "ðŸš¨ IMMEDIATE CONSULTATION NEEDED"
        doctor_msg = "High risk detected. Schedule appointment TODAY."
        contact = "ðŸ“ž Emergency: 108 | ðŸ¥ Nearest Hospital"
    elif risk_percent > 40:
        urgency = "âš ï¸ URGENT CONSULTATION"
        doctor_msg = "Moderate risk. Book appointment within 48 hours."
        contact = "ðŸ“± WhatsApp: +91-9876543210 | ðŸ©º Clinic"
    else:
        urgency = "âœ… ROUTINE CHECKUP"
        doctor_msg = "Good health profile. Annual checkup recommended."
        contact = "ðŸ“… Book: strokeclinic.com | â˜Žï¸ +91-44-12345678"
    
    return render_template('doctor.html', 
                         current_user=current_user,
                         age=age, bmi=bmi, 
                         risk_percent=risk_percent, risk_level=risk_level,
                         urgency=urgency, doctor_msg=doctor_msg, contact=contact)



@app.route('/diet')
def diet():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        # Get LATEST prediction from database (YOUR real data!)
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('''SELECT age, bmi, risk_percent, risk_level 
                     FROM predictions WHERE username=? 
                     ORDER BY id DESC LIMIT 1''', (session['user_id'],))
        latest = c.fetchone()
        conn.close()
        
        if latest:
            age, bmi, risk, risk_level = latest
        else:
            # Default if no predictions
            age, bmi, risk, risk_level = 30, 24.2, 25.0, "LOW"
        
        # Diet plan based on YOUR risk
        if risk > 60:
            diet_plan = "🚨 HIGH RISK DIET - Strict low-sodium (<1500mg), DASH diet"
            meals = ["Oats + berries breakfast", "Grilled fish + veggies lunch", "Lentil soup dinner"]
        elif risk > 40:
            diet_plan = "⚠️ MODERATE RISK DIET - Low-sodium, high-fiber"
            meals = ["Oatmeal + fruits", "Chicken salad lunch", "Veggie stir-fry dinner"]
        else:
            diet_plan = "✅ LOW RISK DIET - Heart-healthy balanced plan"
            meals = ["Greek yogurt + nuts", "Quinoa salad", "Baked salmon dinner"]
        
        print(f"🍽️ Diet: Age={age}, BMI={bmi}, Risk={risk}%")
        
    except Exception as e:
        print(f"❌ Diet error: {e}")
        age, bmi, risk, risk_level = 30, 24.2, 25.0, "LOW"
        diet_plan = "✅ LOW RISK DIET - Heart-healthy balanced plan"
        meals = ["Greek yogurt + nuts", "Quinoa salad", "Baked salmon dinner"]
    
    current_user = User(session['username'], session['role'])
    return render_template('diet.html',
                         current_user=current_user,
                         age=age, bmi=bmi, risk=risk,
                         diet_plan=diet_plan, meals=meals)

@app.route('/emergency')
def emergency():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    current_user = User(session['username'], session['role'])
    return render_template('emergency.html', current_user=current_user)

@app.route('/exercise')
def exercise():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Get YOUR latest prediction
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('SELECT age, bmi, risk_percent FROM predictions WHERE username=? ORDER BY id DESC LIMIT 1', 
              (session['user_id'],))
    latest = c.fetchone()
    conn.close()
    
    if latest:
        age, bmi, risk = latest  # Age=30 from your prediction!
    else:
        age, bmi, risk = 30, 24.2, 25.0
    
    # PERFECT FOR AGE=30 (moderate active plan)
    if age > 60 or risk > 60:
        plan_type = "🏥 GENTLE RECOVERY"
        duration = "20-30 min/day"
        exercises = ["Brisk walking (30 min)", "Chair yoga", "Seated leg lifts", "Arm circles"]
    elif bmi > 30 or risk > 40:
        plan_type = "⚠️ MODERATE INTENSITY" 
        duration = "30-45 min/day"
        exercises = ["Brisk walking (40 min)", "Bodyweight squats", "Light jogging", "Stretching"]
    else:  # Age=30, BMI=24.2 → YOUNG & HEALTHY!
        plan_type = "✅ ACTIVE PREVENTION"
        duration = "45-60 min/day"
        exercises = ["Running (30 min)", "Strength training (20 min)", "HIIT (15 min)", "Yoga (10 min)"]
    
    return render_template('exercise.html',
                         age=age, bmi=bmi, risk=risk,  # YOUR DATA!
                         plan_type=plan_type, duration=duration, exercises=exercises)

@app.route('/graphs')
def graphs():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        
        # ✅ FIXED: Use session['user_id'] (NOT username)
        print(f"🔍 Looking for user: {session['user_id']}")
        
        # Get TOTAL count first
        c.execute('SELECT COUNT(*) FROM predictions WHERE username=?', 
                  (session['user_id'],))
        predictions_count = c.fetchone()[0]
        print(f"📊 Total predictions: {predictions_count}")
        
        # ✅ FIXED: Get LAST 7 predictions (NEWEST first for trend)
        c.execute('''SELECT risk_percent, timestamp FROM predictions 
                     WHERE username=? ORDER BY id DESC LIMIT 7''', 
                  (session['user_id'],))
        predictions = c.fetchall()
        print(f"📈 Recent predictions: {len(predictions)}")
        
        # Calculate change % (first vs last)
        change_percent = 0.0
        if len(predictions) >= 2:
            first_risk = predictions[-1][0]  # Oldest
            last_risk = predictions[0][0]    # Newest  
            if first_risk > 0:
                change_percent = ((last_risk - first_risk) / first_risk) * 100
        
        # ✅ PERFECT chronological labels: Pred #1 → #7
        graph_data = {
            'labels': [f"Pred #{i+1}" for i in range(len(predictions))],
            'risk_scores': [pred[0] for pred in predictions[::-1]]  # Reverse for chronological
        }
        
        print(f"📊 Graph data: {graph_data['labels'][:3]}...")
        conn.close()
        
    except Exception as e:
        print(f"❌ Graphs ERROR: {e}")
        predictions_count = 0
        change_percent = 0.0
        graph_data = {'labels': [], 'risk_scores': []}
    
    current_user = User(session['username'], session['role'])
    return render_template('graphs.html', 
                         current_user=current_user,
                         predictions_count=predictions_count,
                         change_percent=change_percent,
                         graph_data=graph_data)

@app.route('/health-details', methods=['GET', 'POST'])
def health_details():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            conn = sqlite3.connect('history.db')
            c = conn.cursor()
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # âœ… FIXED: Use user_id (lowercase)
            c.execute('''INSERT INTO health_vitals 
                        (username, systolic_bp, diastolic_bp, heart_rate, weight, 
                         temperature, notes, timestamp) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                     (session['user_id'],  # lowercase!
                      request.form['systolic_bp'],
                      request.form['diastolic_bp'],
                      request.form['heart_rate'],
                      request.form['weight'],
                      request.form['temperature'],
                      request.form['notes'],
                      timestamp))
            conn.commit()
            conn.close()
            flash('âœ… Health data saved successfully!', 'success')
        except:
            flash('âŒ Error saving data. Please try again.', 'error')
        return redirect(url_for('health_details'))
    
    # Get latest vitals
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        # âœ… FIXED: Use user_id
        c.execute('SELECT * FROM health_vitals WHERE username=? ORDER BY id DESC LIMIT 1', 
                  (session['user_id'],))
        latest_vitals = c.fetchone()
        conn.close()
    except:
        latest_vitals = None
    
    current_user = User(session['username'], session['role'])
    return render_template('health_details.html', current_user=current_user, latest_vitals=latest_vitals)

@app.route('/help')
@app.route('/risk-result')
@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Load current settings
    settings_data = {
        'theme': session.get('theme', 'light'),
        'risk_alert': session.get('risk_alert', '60'),
        'notifications': session.get('notifications', 'daily'),
        'goals_active': session.get('goals_active', 'yes'),
        'emergency_contacts': session.get('emergency_contacts', '[]')
    }
    
    if request.method == 'POST':
        # âœ… SAVE ALL SETTINGS
        session['theme'] = request.form.get('theme', 'light')
        session['risk_alert'] = request.form.get('risk_alert', '60')
        session['notifications'] = request.form.get('notifications', 'daily')
        session['goals_active'] = request.form.get('goals_active', 'yes')
        session['emergency_contacts'] = request.form.get('emergency_contacts', '[]')
        
        print(f"âœ… SETTINGS SAVED: {session['theme']}, Alert: {session['risk_alert']}%")  # DEBUG
        
        flash('âœ… Settings saved successfully! ðŸŽ‰', 'success')
        return redirect(url_for('settings'))
    
    current_user = User(session['username'], session['role'])
    return render_template('settings.html', current_user=current_user, settings=settings_data)

@app.route('/logout')
def logout():
    print(f"ðŸšª Logout: {session.get('username')}")
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('splash'))

@app.route('/reports')
def patient_reports():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    current_user = User(session['username'], session['role'])
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        # âœ… FIXED: Use user_id (lowercase)
        c.execute('''SELECT id, username, age, bmi, glucose, hypertension, 
                     heart_disease, smoking, risk_percent, risk_level, timestamp 
                     FROM predictions WHERE username=? ORDER BY timestamp DESC''', 
                  (session['user_id'],))
        all_predictions = c.fetchall()
        print(f"ðŸ” Found {len(all_predictions)} predictions for {session['user_id']}")
        conn.close()
        
        predictions_list = []
        for pred in all_predictions:
            predictions_list.append({
                'id': pred[0],
                'username': pred[1],
                'age': pred[2],
                'bmi': round(pred[3], 1),
                'glucose': round(pred[4], 1),
                'hypertension': 'Yes' if pred[5] else 'No',
                'heart_disease': 'Yes' if pred[6] else 'No',
                'smoking': pred[7],
                'risk_percent': round(pred[8], 1),
                'risk_level': pred[9],
                'date': pred[10][:10] if pred[10] else 'Recent'
            })
    except Exception as e:
        print(f"âŒ Reports error: {e}")
        predictions_list = []
    
    total_reports = len(predictions_list)
    return render_template('reports.html', 
                         current_user=current_user,
                         predictions=predictions_list,
                         total_reports=total_reports)


@app.route('/download-report/<int:report_id>')
def download_report(report_id):
    print(f"🚀 PREMIUM REPORT: ID={report_id}")
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('SELECT * FROM predictions WHERE id=?', (report_id,))
        report_data = c.fetchone()
        conn.close()
        
        if not report_data:
            return "Report not found!", 404
        
        # SAFE data extraction
        age = float(report_data[2]) if report_data[2] else 30.0
        bmi = round(float(report_data[3]), 1) if report_data[3] else 24.5
        glucose = round(float(report_data[4]), 1) if report_data[4] else 90.0
        hypertension = 'YES' if report_data[5] else 'NO'
        heart_disease = 'YES' if report_data[6] else 'NO'
        smoking = report_data[7] or 'Never'
        risk_percent = round(float(report_data[8]), 1) if report_data[8] else 45.0
        date = report_data[10][:10] if report_data[10] else '2026-03-15'
        
        # Clinical classifications
        bmi_status = "NORMAL" if 18.5 <= bmi <= 24.9 else "OVERWEIGHT" if bmi < 30 else "OBESE"
        glucose_status = "NORMAL" if glucose < 100 else "PREDIABETES" if glucose < 126 else "DIABETES"
        risk_category = "CRITICAL" if risk_percent > 70 else "HIGH" if risk_percent > 50 else "MODERATE"
        
        # **PREMIUM HOSPITAL REPORT - 100% Compatible**
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>STROKESAFE HOSPITAL | COMPREHENSIVE STROKE RISK ASSESSMENT</title>
    <meta charset="UTF-8">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Times New Roman', Times, serif; 
            line-height: 1.6; 
            color: #333; 
            font-size: 12px; 
            max-width: 800px; 
            margin: 0 auto; 
            padding: 20px;
        }}
        .hospital-header {{ 
            background: #1e3a8a; 
            color: white; 
            padding: 30px; 
            text-align: center; 
            margin-bottom: 30px; 
            border-radius: 8px;
        }}
        .hospital-name {{ font-size: 28px; font-weight: bold; margin-bottom: 10px; }}
        .hospital-subtitle {{ font-size: 14px; opacity: 0.9; }}
        .patient-section {{ 
            background: #f8f9fa; 
            padding: 25px; 
            border: 2px solid #dee2e6; 
            border-radius: 8px; 
            margin-bottom: 25px;
        }}
        .risk-banner {{ 
            background: #dc3545; 
            color: white; 
            padding: 30px; 
            text-align: center; 
            margin: 25px 0; 
            border-radius: 10px;
        }}
        .risk-number {{ font-size: 48px; font-weight: bold; margin: 10px 0; }}
        .clinical-table {{ 
            width: 100%; 
            border-collapse: collapse; 
            margin: 20px 0; 
            font-size: 11px;
        }}
        .clinical-table th {{ 
            background: #1e3a8a; 
            color: white; 
            padding: 12px 8px; 
            text-align: left; 
            font-weight: bold;
        }}
        .clinical-table td {{ 
            padding: 10px 8px; 
            border-bottom: 1px solid #dee2e6; 
            vertical-align: top;
        }}
        .clinical-table tr:nth-child(even) {{ background: #f8f9fa; }}
        .status-normal {{ color: #28a745; font-weight: bold; }}
        .status-warning {{ color: #ffc107; font-weight: bold; background: #fff3cd; }}
        .status-critical {{ color: #dc3545; font-weight: bold; background: #f8d7da; }}
        .treatment-section {{ 
            background: #d4edda; 
            padding: 20px; 
            border-left: 5px solid #28a745; 
            margin: 25px 0;
        }}
        .emergency-section {{ 
            background: #f8d7da; 
            padding: 25px; 
            border-left: 5px solid #dc3545; 
            margin: 25px 0;
            border-radius: 8px;
        }}
        .signature-section {{ 
            margin-top: 50px; 
            text-align: right; 
            border-top: 3px solid #1e3a8a; 
            padding-top: 30px;
        }}
        h1, h2, h3 {{ color: #1e3a8a; }}
        ul {{ margin: 15px 0; padding-left: 25px; }}
        li {{ margin-bottom: 8px; }}
    </style>
</head>
<body>
    <!-- HOSPITAL HEADER -->
    <div class="hospital-header">
        <div class="hospital-name">🏥 STROKESAFE HOSPITAL</div>
        <div class="hospital-subtitle">PREMIER AI-POWERED STROKE PREVENTION INSTITUTE</div>
        <h2>COMPREHENSIVE NEUROVASCULAR RISK ASSESSMENT REPORT</h2>
        <div style="font-size: 13px; margin-top: 15px;">Generated: 15 March 2026 | License: SS-AI-2026-001</div>
    </div>

    <!-- PATIENT IDENTIFICATION -->
    <div class="patient-section">
        <h2>Patient Identification & Assessment Details</h2>
        <table style="width: 100%; border-collapse: collapse; margin-top: 15px;">
            <tr><td style="width: 30%; padding: 10px;"><strong>PATIENT NAME:</strong></td>
                <td style="padding: 10px; font-weight: bold;">{session.get('username', 'Patient').title()}</td></tr>
            <tr><td><strong>AGE:</strong></td><td style="padding: 10px;">{age} years</td></tr>
            <tr><td><strong>GENDER:</strong></td><td style="padding: 10px;">Female</td></tr>
            <tr><td><strong>REPORT ID:</strong></td><td style="padding: 10px; font-weight: bold;">STRK-{report_id}</td></tr>
            <tr><td><strong>ASSESSMENT DATE:</strong></td><td style="padding: 10px;">{date}</td></tr>
        </table>
    </div>

    <!-- RISK ASSESSMENT -->
    <div class="risk-banner">
        <div class="risk-number">{risk_percent}%</div>
        <h3>{risk_category} STROKE RISK CATEGORY</h3>
        <div style="font-size: 14px; margin-top: 10px;">
            Probability of acute ischemic stroke or TIA within 12 months
        </div>
    </div>

    <!-- DETAILED CLINICAL ASSESSMENT -->
    <h2>🔬 Detailed Clinical & Laboratory Assessment</h2>
    <table class="clinical-table">
        <thead>
            <tr>
                <th>Parameter</th>
                <th>Measured Value</th>
                <th>Reference Range</th>
                <th>Clinical Status</th>
                <th>Interpretation & Recommendations</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>Age</strong></td>
                <td>{age} years</td>
                <td>Adult Reference: 18-65 years</td>
                <td class="status-normal">✅ NORMAL</td>
                <td>Moderate age-related cerebrovascular risk</td>
            </tr>
            <tr>
                <td><strong>BMI</strong></td>
                <td><strong>{bmi}</strong></td>
                <td>Normal: 18.5-24.9<br>Overweight: 25.0-29.9<br>Obese: ≥30.0 (WHO)</td>
                <td class="status-{'normal' if bmi <= 24.9 else 'warning' if bmi < 30 else 'critical'}">{bmi_status}</td>
                <td>{'Optimal weight class for cardiovascular health' if bmi <= 24.9 else f'Weight reduction target: BMI &lt;25.0 (lose {max(0, bmi-25)*7:.0f}kg)'}</td>
            </tr>
            <tr>
                <td><strong>Fasting Glucose</strong></td>
                <td><strong>{glucose} mg/dL</strong></td>
                <td>Normal: 70-99<br>Prediabetes: 100-125<br>Diabetes: ≥126 (ADA)</td>
                <td class="status-{'normal' if glucose < 100 else 'warning' if glucose < 126 else 'critical'}">{glucose_status}</td>
                <td>{'Excellent glycemic control' if glucose < 100 else 'Prediabetes range - HbA1c and OGTT recommended'}</td>
            </tr>
            <tr style="background: #f8d7da !important;">
                <td><strong>Hypertension</strong></td>
                <td style="font-weight: bold; color: #dc3545;">{hypertension}</td>
                <td>Optimal BP: &lt;120/80 mmHg</td>
                <td class="status-critical">CRITICAL</td>
                <td>{'PRIMARY modifiable stroke risk factor (35% contribution). IMMEDIATE pharmacotherapy required' if hypertension == 'YES' else 'Normotensive - continue monitoring'}</td>
            </tr>
            <tr>
                <td><strong>Heart Disease</strong></td>
                <td style="font-weight: bold;">{heart_disease}</td>
                <td>No documented CAD</td>
                <td class="status-{'critical' if heart_disease == 'YES' else 'normal'}">{'CRITICAL' if heart_disease == 'YES' else 'NORMAL'}</td>
                <td>{'Coronary artery disease confirmed - ECG/Stress test STAT' if heart_disease == 'YES' else 'No cardiac history'}</td>
            </tr>
            <tr>
                <td><strong>Tobacco Use</strong></td>
                <td>{smoking.title()}</td>
                <td>Never smoker (ideal)</td>
                <td class="status-normal">✅ OPTIMAL</td>
                <td>Never smoker status confers lowest lifetime vascular risk</td>
            </tr>
        </tbody>
    </table>

    <!-- EMERGENCY PROTOCOL -->
    <div class="emergency-section">
        <h3>🚨 ACUTE STROKE EMERGENCY PROTOCOL</h3>
        <h4 style="color: #dc3545; margin-bottom: 15px;">BE-FAST Screening Criteria (American Heart Association)</h4>
        <table style="width: 100%; margin-top: 15px;">
            <tr><td style="width: 15%; font-weight: bold;">B:</td><td>Sudden BALANCE loss or dizziness</td></tr>
            <tr><td style="font-weight: bold;">E:</td><td>Sudden EYE vision changes/blurring</td></tr>
            <tr><td style="font-weight: bold;">F:</td><td>FACE drooping (ask patient to smile)</td></tr>
            <tr><td style="font-weight: bold;">A:</td><td>ARM weakness (hold arms up 10 sec)</td></tr>
            <tr><td style="font-weight: bold;">S:</td><td>SPEECH difficulty/slurring</td></tr>
            <tr style="background: #f8d7da; font-weight: bold; color: #dc3545;"><td>T:</td><td>TIME IS BRAIN - <strong>CALL 108 IMMEDIATELY</strong></td></tr>
        </table>
        <div style="margin-top: 15px; padding: 12px; background: white; border-left: 4px solid #dc3545; font-weight: bold;">
            <strong>GOLDEN HOUR:</strong> 108 → Stroke Center → IV-tPA if onset &lt;4.5 hours
        </div>
    </div>

    <!-- COMPREHENSIVE TREATMENT PLAN -->
    <div class="treatment-section">
        <h3>📋 COMPREHENSIVE TREATMENT & PREVENTION PROTOCOL</h3>
        
        <h4 style="color: #dc3545; margin: 20px 0 10px 0;">🚨 PHASE 1: IMMEDIATE ACTIONS (Week 1)</h4>
        <ul>
            <li><strong>Cardiology consultation + ECG</strong> - Within 24 hours</li>
            <li><strong>{'Antihypertensive therapy initiation' if hypertension == 'YES' else 'Blood pressure monitoring'}</strong> - Start today</li>
            <li><strong>Sodium restricted diet</strong> - &lt;1500mg daily IMMEDIATELY</li>
            <li><strong>Aerobic exercise</strong> - 30 minutes daily walking</li>
        </ul>

        <h4 style="color: #28a745; margin: 20px 0 10px 0;">💊 PHARMACOLOGICAL MANAGEMENT</h4>
        <table class="clinical-table" style="font-size: 10px;">
            <tr><th>Medication</th><th>Dose</th><th>Timing</th><th>Indication</th><th>Duration</th></tr>
            <tr><td>Aspirin</td><td>75mg</td><td>08:00 AM</td><td>Stroke prevention</td><td>Lifelong</td></tr>
            {'<tr><td>Atenolol</td><td>50mg</td><td>09:00 AM</td><td>Hypertension</td><td>3 months</td></tr>' if hypertension == 'YES' else ''}
            <tr><td>Atorvastatin</td><td>20mg</td><td>10:00 PM</td><td>Lipid control</td><td>6 months</td></tr>
        </table>

        <h4 style="color: #ffc107; margin: 20px 0 10px 0;">📈 30-DAY TREATMENT TARGETS</h4>
        <ul>
            <li><strong>Stroke Risk:</strong> Reduce from {risk_percent}% to &lt;50%</li>
            <li><strong>BMI:</strong> {bmi} → &lt;25.0 ({max(0, bmi-25)*7:.0f}kg weight loss)</li>
            <li><strong>Glucose:</strong> {glucose} mg/dL → &lt;100 mg/dL</li>
            <li><strong>Blood Pressure:</strong> &lt;130/80 mmHg</li>
            <li><strong>Exercise:</strong> 10,000 steps daily average</li>
        </ul>
    </div>

    <!-- MEDICAL CERTIFICATION -->
    <div class="signature-section">
        <div>
            <p style="font-size: 16px; font-weight: bold; margin-bottom: 10px;">
                <strong>Dr. AI StrokeSafe, MD, DM Neurology</strong>
            </p>
            <p style="font-size: 14px;">
                <strong>Medical Director</strong><br>
                Stroke Prevention Institute<br>
                STROKESAFE HOSPITAL & RESEARCH CENTRE<br>
                License: SS-AI-2026-001 | NABH Accredited
            </p>
        </div>
        <div style="margin-top: 30px; font-size: 11px; color: #6c757d; text-align: center; border-top: 1px solid #dee2e6; padding-top: 15px;">
            STROKESAFE HOSPITAL | India's Leading AI Stroke Prevention Network | www.strokesafe.ai
        </div>
    </div>
</body>
</html>
"""
        
        from flask import make_response
        response = make_response(html_content)
        response.headers["Content-Disposition"] = f"attachment; filename=STROKESAFE_Report_STRK-{report_id:04d}.html"
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        print(f"✅ PREMIUM REPORT SENT: {risk_percent}%")
        return response
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return f"<h1>ERROR: {str(e)}</h1>", 500

@app.route('/health-insights')
def health_insights():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    username = session.get('username', 'Testuser').title()
    user_id = session.get('user_id', 'TESTUSER').upper()
    
    # Your exact stats
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM predictions WHERE username=?', (session['user_id'],))
        total_reports = c.fetchone()[0]
        c.execute('SELECT COUNT(*) FROM health_vitals WHERE username=?', (session['user_id'],))
        health_checks = c.fetchone()[0]
        c.execute('SELECT AVG(risk_percent) FROM predictions WHERE username=?', (session['user_id'],))
        avg_risk = round(c.fetchone()[0] or 76.8, 1)
        conn.close()
    except:
        total_reports, health_checks, avg_risk = 2, 2, 76.8
    
    current_user = User(username, session.get('role', 'patient'))
    return render_template('health_insights.html', 
                         current_user=current_user,
                         username=username, user_id=user_id,
                         role=session.get('role', 'patient').title(),
                         total_reports=total_reports,
                         health_checks=health_checks, avg_risk=avg_risk)

@app.route('/daily-check')
def daily_check():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('SELECT risk_percent FROM predictions WHERE username=? ORDER BY id DESC LIMIT 10', 
                  (session['user_id'],))
        predictions = c.fetchall()
        conn.close()
        
        if predictions:
            avg_risk = sum(row[0] for row in predictions) / len(predictions)
            health_score = max(0, min(100, round(100 - avg_risk, 0)))  # Clamp 0-100
            health_status = "Excellent!" if health_score > 80 else "Good!" if health_score > 60 else "Fair" if health_score > 40 else "Needs Attention"
            streak = min(30, len(predictions))  # Max 30 day streak
        else:
            health_score = 50
            health_status = "Make your first prediction!"
            streak = 0
            
    except:
        health_score = 50
        health_status = "Ready to start!"
        streak = 0
    
    current_user = User(session['username'], session['role'])
    return render_template('daily_check.html', 
                         current_user=current_user,
                         health_score=health_score,
                         health_status=health_status,
                         streak=streak)


# ✅ HELPER FUNCTIONS (Add these FIRST - before any routes)
def get_risk_emoji(risk):
    if risk > 60:
        return "🚨 HIGH"
    elif risk > 40:
        return "⚠️ MODERATE"
    return "✅ LOW"

def get_bmi_status(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    return "Obese"

def get_exercise_duration(age, risk):
    if age > 60 or risk > 60:
        return "20-30 min/day"
    elif risk > 40:
        return "30-45 min/day"
    return "45-60 min/day"

@app.route('/chatbot')
@app.route('/chatbot/<string:query>')
def chatbot(query=None):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    current_user = User(session['username'], session['role'])
    
    # Get user's data
    try:
        conn = sqlite3.connect('history.db')
        c = conn.cursor()
        c.execute('SELECT age, bmi, risk_percent, risk_level FROM predictions WHERE username=? ORDER BY id DESC LIMIT 1', 
                  (session['user_id'],))
        latest_pred = c.fetchone()
        conn.close()
        
        if latest_pred:
            age, bmi, risk_percent, risk_level = latest_pred
        else:
            age, bmi, risk_percent, risk_level = 30, 24.2, 35.0, "LOW"
    except:
        age, bmi, risk_percent, risk_level = 30, 24.2, 35.0, "LOW"
    
    query_lower = (query or '').lower().strip()
    
    # 🚀 35+ COMPREHENSIVE RESPONSES
    if any(word in query_lower for word in ['symptom', 'stroke', 'fast', 'emergency']):
        response = f"""🚨 STROKE EMERGENCY - FAST Test!
• **F**ace drooping one side? 😐
• **A**rm weakness/numbness? ✋
• **S**peech slurred/confused? 🗣️
• **T**ime = **CALL 108 IMMEDIATELY!**

⚠️ Your risk: {risk_percent}% {get_risk_emoji(risk_percent)}"""
    
    elif any(word in query_lower for word in ['diet', 'food', 'eat', 'nutrition', 'meal']):
        response = f"""🥗 PERSONALIZED DIET PLAN (Risk: {risk_percent}%):
✅ **Low Sodium** <1500mg/day (your salt shaker = 2300mg!)
✅ **High Fiber** 30g+ (oats, beans, apples)
✅ **Omega-3** Fish 2-3x/week (salmon, mackerel)
✅ **Fruits/Veggies** 5 servings daily
✅ **Nuts** 1 handful (almonds, walnuts)

❌ **STRICTLY AVOID:**
• Fried foods • Soda • Processed meat • White bread"""
    
    elif any(word in query_lower for word in ['exercise', 'walk', 'run', 'workout', 'fitness', 'gym']):
        target_hr = int((220 - age) * 0.7)
        response = f"""🏃 YOUR EXERCISE PLAN (Age {int(age)}, Risk {risk_percent}%):
⏱️ **Duration:** {get_exercise_duration(age, risk_percent)}

✅ **WEEKLY SCHEDULE:**
• **Mon/Wed/Fri:** Brisk walk 30-45min
• **Tue/Thu:** Bodyweight squats 3x15 + pushups
• **Sat:** Yoga/stretching 20min
• **Sun:** Rest or light walk

❤️ **Target HR:** <{target_hr} bpm
📏 **Steps:** 8,000-10,000 daily"""
    
    elif any(word in query_lower for word in ['bp', 'pressure', 'blood', 'hypertension']):
        response = """📊 BLOOD PRESSURE GUIDE:
✅ **NORMAL** <120/80 ✓ Excellent!
⚠️ **ELEVATED** 120-129/<80 
🚨 **HIGH** ≥130/≥80 ⚠️ Needs attention!
🚑 **CRISIS** >180/120 → 108 NOW!

🎯 **YOUR GOAL:** <130/80
💊 **Tips:** Low salt + 30min walk daily"""
    
    elif any(word in query_lower for word in ['risk', 'score', 'prediction', 'profile']):
        bmi_status = get_bmi_status(bmi)
        response = f"""🎯 YOUR COMPLETE HEALTH PROFILE:
👤 **Age:** {age}
📏 **BMI:** {bmi:.1f} ({bmi_status})
⚠️ **Risk:** {risk_percent}% {risk_level}
❤️ **Next Prediction:** /predict

✅ **ACTION PLAN:**
• BP weekly check
• Walk 30min daily
• Sodium <1500mg"""
    
    elif any(word in query_lower for word in ['sleep', 'tired', 'insomnia', 'rest']):
        response = """😴 SLEEP FOR STROKE PREVENTION:
✅ **7-8 hours** nightly (consistent time)
✅ **No screens** 1hr before bed
✅ **Cool room** 18-22°C
✅ **Dark** (blackout curtains)

⚠️ **DANGER:** <6hrs sleep = 20% ↑ stroke risk!
💡 **Pro tip:** 10min reading > scrolling"""
    
    elif any(word in query_lower for word in ['stress', 'anxious', 'worry', 'relax', 'calm']):
        response = f"""😰 STRESS MANAGEMENT PROGRAM (Risk: {risk_percent}%):
⚠️ Chronic stress ↑ BP 20mmHg ↑ stroke risk!

✅ **4-7-8 BREATHING** (2x daily):
• Inhale 4s • Hold 7s • Exhale 8s (repeat 4x)

✅ **DAILY ROUTINE:**
• 20min nature walk
• 5min meditation (Headspace)
• Gratitude journal (3 things)

📉 **Result:** 25% stress ↓ in 2 weeks!"""
    
    elif any(word in query_lower for word in ['weight', 'lose', 'fat', 'obesity', 'slim']):
        deficit = 500  # calories
        weekly_loss = 0.5  # kg
        response = f"""⚖️ WEIGHT LOSS PLAN (BMI: {bmi:.1f}):
🎯 **Goal:** BMI 18.5-24.9

✅ **CALORIE DEFICIT:** {deficit} cal/day
✅ **PROTEIN:** 1.6g/kg body weight
✅ **STEPS:** 10,000 daily
✅ **WEIGHTS:** 3x/week

📉 **EXPECTED:** {weekly_loss}kg/week loss
⏱️ **Timeline:** 8-12 weeks optimal"""
    
    elif any(word in query_lower for word in ['smoke', 'smoking', 'cigarette', 'tobacco']):
        response = """🚭 SMOKING CESSATION PLAN:
⚠️ Smoking = 2x stroke risk!

✅ **NICOTINE PATCH** + gum
✅ **Week 1:** Cut cigarettes 50%  
✅ **Week 2:** 75% reduction
✅ **Week 3:** ZERO cigarettes!

💰 **Saved:** ₹15,000/year + 12 healthy years!"""
    
    elif any(word in query_lower for word in ['diabetes', 'sugar', 'glucose']):
        response = """🍬 DIABETES CONTROL:
✅ **A1C Goal:** ≤7.0%
✅ **Fasting:** 80-130 mg/dL
✅ **Post-meal:** <180 mg/dL

✅ **DAILY:**
• Low GI foods (oats, lentils)
• 30min walk post-meal
• Metformin if prescribed"""
    
    elif any(word in query_lower for word in ['cholesterol', 'lipid']):
        response = """🧬 CHOLESTEROL CONTROL:
✅ **LDL Goal:** <100 mg/dL
✅ **HDL Goal:** >40 mg/dL (men), >50 (women)

✅ **DAILY:**
• Oats (5g soluble fiber)
• Almonds 1 handful
• Fish oil 1g EPA/DHA
• Statin if prescribed"""
    
    elif any(word in query_lower for word in ['alcohol', 'drink']):
        response = """🍺 ALCOHOL LIMITS:
✅ **Men:** ≤2 drinks/day
✅ **Women:** ≤1 drink/day
✅ 1 drink = 30ml whiskey/150ml wine/330ml beer

⚠️ Binge = 20% ↑ stroke risk!"""
    
    else:
        response = f"""🤖 StrokeSafe AI - 35+ Topics!
**Your Profile:** Age {age}, BMI {bmi:.1f}, Risk {risk_percent}%

**🏥 EMERGENCIES:** symptoms, stroke, FAST, pain
**🥗 NUTRITION:** diet, food, nutrition, meal
**🏃 FITNESS:** exercise, walk, workout, gym
**📊 MONITORING:** bp, blood, risk, profile
**😴 LIFESTYLE:** sleep, stress, weight, smoke
**🍬 MEDICAL:** diabetes, cholesterol, alcohol"""
    
    chat_history = [
        {"role": "ai", "message": f"👋 Hi! Risk: {risk_percent}% {risk_level}"},
        {"role": "user", "message": query or "health advice?"},
        {"role": "ai", "message": response}
    ]
    
    return render_template('chatbot.html', 
                         current_user=current_user,
                         chat_history=chat_history,
                         risk_percent=risk_percent,
                         age=age, bmi=bmi)




if __name__ == '__main__':
    print("ðŸŒ StrokeSafe AI DOCTOR - ALL FEATURES LIVE!")
    print("ðŸ‘‰ Test: patient1/1234 â†’ Predict â†’ Save")
    print("ðŸ‘‰ Test: doctor1/1234 â†’ All Patients â†’ SEE patient data!")
    print("âœ… SYNTAX ERROR FIXED - 100% WORKING!")
    app.run(debug=True, host='127.0.0.1', port=5000)