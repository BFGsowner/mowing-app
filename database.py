import sqlite3

def init_database():
    conn = sqlite3.connect('lawn_care_db.db')
    c = conn.cursor()
    
    # 1. Weather History Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS weather_history (
            id INTEGER PRIMARY KEY,
            date TEXT UNIQUE,
            temperature REAL,
            precipitation REAL,
            solar_radiation REAL,
            soil_dryness REAL
        )
    ''')
    
    # 2. Mowing Rules Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS mowing_rules (
            id INTEGER PRIMARY KEY,
            min_dryness REAL,
            max_dryness REAL,
            optimal_height REAL
        )
    ''')
    
    # 3. Mowing Logs Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS mowing_logs (
            id INTEGER PRIMARY KEY,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            height REAL,
            notes TEXT
        )
    ''')
    
    # Seed rules if empty
    c.execute('SELECT COUNT(*) FROM mowing_rules')
    if c.fetchone()[0] == 0:
        baseline_rules = [
            (0.0, 2.0, 2.8),  # Wet/Saturated
            (2.1, 5.0, 3.2),  # Optimal
            (5.1, 8.0, 3.6),  # Dry
            (8.1, 10.0, 4.0)  # Bone dry
        ]
        c.executemany('INSERT INTO mowing_rules (min_dryness, max_dryness, optimal_height) VALUES (?, ?, ?)', baseline_rules)
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_database()
    print("Database initialized successfully.")
    