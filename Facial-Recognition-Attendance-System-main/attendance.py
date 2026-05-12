import cv2
import numpy as np
import face_recognition
import os
import csv
from datetime import datetime
from database import init_db, get_all_students, mark_attendance, is_attendance_taken_today

def main():
    init_db()

    students, known_encodings = get_all_students()
    if len(students) == 0:
        print("No students found. Please add students first.")
        return

    video = cv2.VideoCapture(0)
    if not video.isOpened():
        print("Error: Could not open camera")
        return

    ATTENDANCE_TOLERANCE = 0.5
    marked_today = set()

    while True:
        ret, frame = video.read()
        if not ret:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb, model='hog')
        face_encodings = face_recognition.face_encodings(rgb, face_locations)

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=ATTENDANCE_TOLERANCE)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)

            if True in matches:
                best_match_idx = int(np.argmin(face_distances))
                confidence = 1 - float(face_distances[best_match_idx])
                student = students[best_match_idx]
                name = student['name']

                if student['id'] not in marked_today and not is_attendance_taken_today(student['id']):
                    mark_attendance(student, confidence)
                    marked_today.add(student['id'])

                color = (0, 255, 0) if confidence > 0.6 else (0, 255, 255)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, -1)
                cv2.putText(frame, f"{name} ({confidence:.0%})",
                            (left + 6, bottom - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
            else:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
                cv2.putText(frame, "Unknown", (left, top - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1)

        cv2.putText(frame, "Press 'o' to export CSV  |  Press 'q' to quit",
                    (30, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.imshow("Attendance System", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('o'):
            today = datetime.now().strftime('%d-%m-%Y')
            os.makedirs("Attendance", exist_ok=True)
            filename = f"Attendance/Attendance_{today}.csv"

            from database import DB_PATH
            import sqlite3
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute('''SELECT name, student_code, branch, session, time, confidence
                         FROM attendance WHERE date = ? ORDER BY time''', (today,))
            rows = c.fetchall()
            conn.close()

            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['NAME', 'STUDENT_CODE', 'BRANCH', 'SESSION', 'TIME', 'CONFIDENCE'])
                writer.writerows(rows)

            print(f"Attendance exported to {filename}")

    video.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
