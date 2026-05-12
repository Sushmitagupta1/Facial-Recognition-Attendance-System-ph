import sqlite3
import numpy as np
import os
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DB_PATH = os.path.join(DB_DIR, 'students.db')

def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_code TEXT UNIQUE NOT NULL,
                  name TEXT NOT NULL,
                  branch TEXT,
                  session TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS face_encodings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER NOT NULL,
                  encoding BLOB NOT NULL,
                  FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE)''')
    c.execute('''CREATE TABLE IF NOT EXISTS attendance
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  student_id INTEGER,
                  name TEXT,
                  student_code TEXT,
                  branch TEXT,
                  session TEXT,
                  date TEXT,
                  time TEXT,
                  confidence REAL,
                  FOREIGN KEY (student_id) REFERENCES students(id))''')
    conn.commit()
    conn.close()

def add_student(student_code, name, branch, session, face_encoding):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT OR IGNORE INTO students (student_code, name, branch, session) VALUES (?, ?, ?, ?)',
              (student_code, name, branch, session))
    c.execute('SELECT id FROM students WHERE student_code = ?', (student_code,))
    student_id = c.fetchone()[0]
    encoding_blob = face_encoding.tobytes()
    c.execute('INSERT INTO face_encodings (student_id, encoding) VALUES (?, ?)',
              (student_id, encoding_blob))
    conn.commit()
    conn.close()
    return student_id

def get_all_students():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT s.id, s.student_code, s.name, s.branch, s.session, fe.encoding
                 FROM students s
                 JOIN face_encodings fe ON s.id = fe.student_id''')
    rows = c.fetchall()
    conn.close()
    if not rows:
        return [], np.array([])
    students = []
    encodings = []
    for row in rows:
        students.append({
            'id': row[0],
            'student_code': row[1],
            'name': row[2],
            'branch': row[3],
            'session': row[4]
        })
        encodings.append(np.frombuffer(row[5], dtype=np.float64))
    return students, np.array(encodings)

def mark_attendance(student, confidence):
    now = datetime.now()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO attendance (student_id, name, student_code, branch, session, date, time, confidence)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
              (student['id'], student['name'], student['student_code'],
               student['branch'], student['session'],
               now.strftime('%d-%m-%Y'), now.strftime('%H:%M:%S'), float(confidence)))
    conn.commit()
    conn.close()

def is_attendance_taken_today(student_id):
    today = datetime.now().strftime('%d-%m-%Y')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM attendance WHERE student_id = ? AND date = ?',
              (student_id, today))
    count = c.fetchone()[0]
    conn.close()
    return count > 0

def get_attendance_by_date(date_str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT name, student_code, branch, session, time, confidence
                 FROM attendance WHERE date = ? ORDER BY time''', (date_str,))
    rows = c.fetchall()
    conn.close()
    return rows
