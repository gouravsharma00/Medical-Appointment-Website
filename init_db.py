import sqlite3

def init_db():
    conn = sqlite3.connect('hospital.db')
    cursor = conn.cursor()
    
    # ... (Keep users, appointments, messages, videos tables as they are) ...

    # NEW TABLE: PUBLIC VIDEOS (Like YouTube)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS public_videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uploader_name TEXT,
            title TEXT,
            video_url TEXT NOT NULL,
            views INTEGER DEFAULT 0,
            upload_date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # NEW TABLE: SERVICES (Treatments)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            image_url TEXT
        )
    ''')

    # NEW TABLE: PATIENT RECORDS
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patient_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            file_name TEXT,
            file_url TEXT,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # MIGRATION: Add Address fields to Users table if they don't exist
    try:
        cursor.execute('ALTER TABLE users ADD COLUMN address TEXT')
        cursor.execute('ALTER TABLE users ADD COLUMN city TEXT')
        cursor.execute('ALTER TABLE users ADD COLUMN state TEXT')
    except sqlite3.OperationalError:
        pass # Columns likely exist
    
    conn.commit()
    conn.close()