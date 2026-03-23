import sqlite3

print("🔄 Creating StrokeSafe database...")

# Connect to database (creates history.db file)
conn = sqlite3.connect('history.db')
c = conn.cursor()

# Create predictions table
c.execute('''CREATE TABLE IF NOT EXISTS predictions 
             (id INTEGER PRIMARY KEY, 
              username TEXT, 
              age REAL, 
              bmi REAL, 
              glucose REAL, 
              hypertension INTEGER, 
              heart_disease INTEGER, 
              smoking TEXT, 
              risk_percent REAL, 
              risk_level TEXT, 
              timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

conn.commit()
conn.close()
print("✅ Database created! history.db file ready!")
print("📁 Files now in your folder: history.db (4KB)")
