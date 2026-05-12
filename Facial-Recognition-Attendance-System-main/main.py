import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import subprocess
import os
import sys
from database import init_db

class AdminVerification:
    def __init__(self, parent, callback):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Admin Verification")
        self.dialog.configure(bg='#1E1E2E')
        self.callback = callback

        w, h = 380, 350
        sw = self.dialog.winfo_screenwidth()
        sh = self.dialog.winfo_screenheight()
        self.dialog.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)

        main = tk.Frame(self.dialog, bg='#1E1E2E', padx=30, pady=20)
        main.pack(fill='both', expand=True)

        tk.Label(main, text="ADMIN PANEL", font=('Segoe UI', 20, 'bold'),
                bg='#1E1E2E', fg='white').pack(pady=(10, 20))

        for label, show in [("User ID:", False), ("Password:", True)]:
            tk.Label(main, text=label, font=('Segoe UI', 11),
                    bg='#1E1E2E', fg='#A0A0C0', anchor='w').pack(fill='x')
            entry = tk.Entry(main, font=('Segoe UI', 11), bg='#2D2D44', fg='white',
                            insertbackground='white', show='*' if show else '',
                            relief='flat', bd=0)
            entry.pack(fill='x', ipady=6, pady=(2, 10))
            setattr(self, 'userid' if not show else 'password', entry)

        tk.Label(main, text="* Authorized Personnel Only", font=('Segoe UI', 9, 'italic'),
                bg='#1E1E2E', fg='#EF4444').pack(pady=5)

        tk.Button(main, text="Verify", command=self.verify,
                 font=('Segoe UI', 12, 'bold'), bg='#2563EB', fg='white',
                 padx=30, pady=8, relief='flat', cursor='hand2',
                 activebackground='#1D4ED8').pack(pady=15)

        self.dialog.bind('<Return>', lambda e: self.verify())

    def verify(self):
        uid = self.userid.get().strip()
        pwd = self.password.get().strip()
        admin_id = os.environ.get('ADMIN_ID', 'admin')
        admin_pass = os.environ.get('ADMIN_PASS', 'admin123')

        if uid == admin_id and pwd == admin_pass:
            self.dialog.destroy()
            self.callback(True)
        else:
            messagebox.showerror("Error", "Invalid credentials")
            self.callback(False)
            self.dialog.destroy()


class StudentDialog:
    def __init__(self, parent):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Add New Student")
        self.dialog.configure(bg='#1E1E2E')
        self.result = None

        w, h = 450, 500
        sw = self.dialog.winfo_screenwidth()
        sh = self.dialog.winfo_screenheight()
        self.dialog.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)

        main = tk.Frame(self.dialog, bg='#1E1E2E', padx=30, pady=20)
        main.pack(fill='both', expand=True)

        tk.Label(main, text="STUDENT DETAILS", font=('Segoe UI', 18, 'bold'),
                bg='#1E1E2E', fg='white').pack(pady=(0, 20))

        fields = ['Student Name', 'Student Code', 'Branch', 'Session']
        self.entries = {}
        for field in fields:
            tk.Label(main, text=field, font=('Segoe UI', 11),
                    bg='#1E1E2E', fg='#A0A0C0', anchor='w').pack(fill='x', pady=(10, 2))
            entry = tk.Entry(main, font=('Segoe UI', 11), bg='#2D2D44',
                            fg='white', insertbackground='white',
                            relief='flat', bd=0)
            entry.pack(fill='x', ipady=6)
            self.entries[field] = entry

        btn_frame = tk.Frame(main, bg='#1E1E2E')
        btn_frame.pack(pady=(25, 0))

        tk.Button(btn_frame, text="Start Capture", command=self.submit,
                 font=('Segoe UI', 12, 'bold'), bg='#2563EB', fg='white',
                 padx=25, pady=8, relief='flat', cursor='hand2',
                 activebackground='#1D4ED8').pack(side='left', padx=5)
        tk.Button(btn_frame, text="Cancel", command=self.dialog.destroy,
                 font=('Segoe UI', 12, 'bold'), bg='#DC2626', fg='white',
                 padx=25, pady=8, relief='flat', cursor='hand2',
                 activebackground='#B91C1C').pack(side='left', padx=5)

        self.dialog.bind('<Return>', lambda e: self.submit())
        self.entries['Student Name'].focus()

    def submit(self):
        values = {f: e.get().strip() for f, e in self.entries.items()}
        if not all(values.values()):
            messagebox.showerror("Error", "All fields are required")
            return
        self.result = {
            'name': values['Student Name'],
            'code': values['Student Code'],
            'branch': values['Branch'],
            'session': values['Session']
        }
        self.dialog.destroy()


class AttendanceSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Recognition Attendance System")
        self.root.configure(bg='#1E1E2E')

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.geometry(f"{sw}x{sh}")
        root.state('zoomed')

        self.bg_photo = None
        parent = None
        try:
            img = Image.open("bg_main.png")
            img = img.resize((sw, sh), Image.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(img)
            canvas = tk.Canvas(root, width=sw, height=sh, highlightthickness=0)
            canvas.pack(fill='both', expand=True)
            canvas.create_image(0, 0, image=self.bg_photo, anchor='nw')
            parent = canvas
        except:
            parent = root

        overlay = tk.Frame(parent, bg='#1E1E2E')
        overlay.place(relx=0.5, rely=0.5, anchor='center')

        tk.Label(overlay, text="Facial Recognition\nAttendance System",
                font=('Segoe UI', 36, 'bold'), bg='#1E1E2E', fg='white',
                justify='center').pack(pady=(0, 50))

        buttons = [
            ("ADD STUDENT", self.open_add_student, '#2563EB', '#1D4ED8'),
            ("TAKE ATTENDANCE", self.open_take_attendance, '#059669', '#047857'),
            ("VIEW ATTENDANCE", self.open_attendance_folder, '#D97706', '#B45309'),
        ]

        for text, cmd, bg, hover in buttons:
            btn = tk.Button(overlay, text=text, command=cmd,
                          font=('Segoe UI', 18, 'bold'), bg=bg, fg='white',
                          width=22, height=2, relief='flat', cursor='hand2',
                          activebackground=hover, activeforeground='white')
            btn.pack(pady=10)
            btn.bind('<Enter>', lambda e, b=btn, h=hover: b.configure(bg=h))
            btn.bind('<Leave>', lambda e, b=btn, c=bg: b.configure(bg=c))

    def open_add_student(self):
        def after_verify(success):
            if success:
                dialog = StudentDialog(self.root)
                self.root.wait_window(dialog.dialog)
                if dialog.result:
                    d = dialog.result
                    subprocess.run([sys.executable, "add_faces.py",
                                  "--name", d['name'],
                                  "--code", d['code'],
                                  "--branch", d['branch'],
                                  "--session", d['session']])
        AdminVerification(self.root, after_verify)

    def open_take_attendance(self):
        subprocess.run([sys.executable, "attendance.py"])

    def open_attendance_folder(self):
        def after_verify(success):
            if success:
                path = os.path.join(os.getcwd(), "Attendance")
                os.makedirs(path, exist_ok=True)
                os.startfile(path)
        AdminVerification(self.root, after_verify)


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = AttendanceSystem(root)
    root.mainloop()
