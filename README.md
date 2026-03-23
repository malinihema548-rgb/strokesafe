🧠 StrokeSafe AI – Stroke Risk Prediction System
📌 Project Overview

StrokeSafe AI is a web-based healthcare application built using Flask that predicts the risk of stroke based on user health parameters such as age, BMI, glucose level, and medical history.

The system also provides:

Personalized health recommendations
Diet and exercise plans
User history tracking
Doctor dashboard for monitoring patients
🎯 Features
👤 Patient Features
Stroke risk prediction
Health data entry
Personalized recommendations
AI-based health suggestions
View past predictions
👨‍⚕️ Doctor Features
View all patients
Monitor high-risk patients
Access patient health history
Dashboard analytics
🤖 AI Features
Smart risk calculation
Health advice system
Personalized recommendations
🛠️ Technologies Used
Frontend: HTML, CSS, Bootstrap
Backend: Python, Flask
Database: SQLite
Other: Jinja2 Templates
📂 Project Structure
strokesafe-ai/
│── app.py
│── templates/
│     ├── splash.html
│     ├── login.html
│     ├── dashboard.html
│     ├── risk_score.html
│── static/
│     ├── css/
│     ├── images/
⚙️ Installation & Setup
1️⃣ Clone the repository
git clone https://github.com/your-username/strokesafe-ai.git
cd strokesafe-ai
2️⃣ Create virtual environment (optional)
python -m venv venv
venv\Scripts\activate   # Windows
3️⃣ Install dependencies
pip install flask
4️⃣ Run the application
python app.py
5️⃣ Open in browser
http://127.0.0.1:5000/
🧮 Risk Calculation Logic

The system calculates stroke risk based on weighted health parameters such as:

Age
BMI
Glucose levels
Blood pressure
Medical history

The result is categorized into:

🟢 Low Risk
🟡 Medium Risk
🔴 High Risk
🚀 Future Improvements
Integration of Machine Learning model
Real-time health monitoring
Mobile application version
Integration with wearable devices
Advanced AI chatbot
👨‍💻 Author

Your Name

GitHub: https://github.com/your-username
📄 License

This project is for educational purposes.

