import cv2
import numpy as np
import face_recognition
import argparse
from database import init_db, add_student

def parse_args():
    parser = argparse.ArgumentParser(description='Add student face data')
    parser.add_argument('--name', required=True)
    parser.add_argument('--code', required=True)
    parser.add_argument('--branch', required=True)
    parser.add_argument('--session', required=True)
    return parser.parse_args()

def main():
    args = parse_args()
    init_db()

    video = cv2.VideoCapture(0)
    if not video.isOpened():
        print("Error: Could not open camera")
        return

    encodings = []
    max_captures = 10
    frame_count = 0

    while len(encodings) < max_captures:
        ret, frame = video.read()
        if not ret:
            break

        display = frame.copy()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb, model='hog')

        if face_locations:
            frame_count += 1
            face_encs = face_recognition.face_encodings(rgb, face_locations)
            if face_encs and frame_count % 5 == 0:
                encodings.append(face_encs[0])

            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(display, (left, top), (right, bottom), (0, 255, 0), 2)

        cv2.putText(display, f"Captures: {len(encodings)}/{max_captures}",
                    (30, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(display, f"Student: {args.name}",
                    (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(display, "Press 'q' to quit early",
                    (30, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.imshow("Add Face - Attendance System", display)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video.release()
    cv2.destroyAllWindows()

    if len(encodings) >= 3:
        avg_encoding = np.mean(encodings, axis=0)
        add_student(args.code, args.name, args.branch, args.session, avg_encoding)
        print(f"Student {args.name} added with {len(encodings)} face captures!")
    else:
        print(f"Only {len(encodings)} captures. Need at least 3. Try again with better lighting.")

if __name__ == '__main__':
    main()
