import tkinter as tk
from tkinter import font
from tkinter import messagebox
from tkinter import ttk
import random
import string
#import json
#import base64
from database import init_db, add_teacher, check_teacher, update_password, teacher_exists

class PasswordManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Password Manager")
        self.geometry("500x300")

        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {} #dictionary - stores all pages

        # Create all pages
        for F in (MainPage, StudentLogin, TeacherLogin, TeacherSignup, BlankPage, ForgotPasswordPage, ResetPasswordPage):
          frame = F(container, self)
          self.frames[F] = frame
          frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(MainPage) #Calling main page

    def show_frame(self, page): #For selecting page
        frame = self.frames[page]
        frame.tkraise()

class MainPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="Password Manager", font=("Comic Sans MS", 20)).pack(pady=30)

        tk.Button(self, text="Student", width=20,
                  command=lambda: controller.show_frame(StudentLogin)).pack(pady=10)

        tk.Button(self, text="Teacher", width=20,
                  command=lambda: controller.show_frame(TeacherLogin)).pack(pady=10)


class StudentLogin(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        tk.Label(self, text="STUDENT", font=("Arial", 18)).pack(pady=10)

        tk.Label(self, text="Username").pack()
        self.username = tk.Entry(self)
        self.username.pack()

        tk.Label(self, text="Password").pack()
        self.password = tk.Entry(self, show="*")
        self.password.pack()

        tk.Button(self, text="Enter",
                  command=lambda: controller.show_frame(BlankPage)).pack(pady=10)
        #Just goes to blank page for now

        tk.Button(self, text="Forgot Password",
                  relief="flat", fg="blue", cursor="hand2").pack(pady=5)
        #No functionality yet - will send notification to teacher saying this student forgot password

class TeacherLogin(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        title_frame = tk.Frame(self)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="TEACHER LOGIN", font=("Arial", 18)).pack(pady=10)

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x")
        tk.Button(btn_frame, text="Login",
                  command=lambda: controller.show_frame(TeacherLogin)).pack(side="left", expand=True, fill="x")
        tk.Button(btn_frame, text="Signup",
                  command=lambda: controller.show_frame(TeacherSignup)).pack(side="right", expand=True, fill="x")

        tk.Label(self, text="Email").pack()
        self.username = tk.Entry(self)
        self.username.pack()

        tk.Label(self, text="Password").pack()
        self.password = tk.Entry(self, show="*")
        self.password.pack()

        tk.Button(self, text="Enter", command=self.login).pack(pady=10)

        forgot = tk.Label(self, text="Forgot Password?", fg="blue", cursor="hand2")
        forgot.pack()
        forgot.bind("<Button-1>", lambda e: controller.show_frame(ForgotPasswordPage))

        self.controller = controller

    def login(self):
        email = self.username.get().strip()
        pw = self.password.get().strip()

        if check_teacher(email, pw): #Query to SQLite database
            messagebox.showinfo("Success", "Login successful!")
            self.controller.show_frame(BlankPage)
        else:
            messagebox.showerror("Error", "Invalid email or password")

class TeacherSignup(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)

        title_frame = tk.Frame(self)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="TEACHER SIGNUP", font=("Arial", 18)).pack(pady=10)

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x")
        tk.Button(btn_frame, text="Login",
                  command=lambda: controller.show_frame(TeacherLogin)).pack(side="left", expand=True, fill="x")
        tk.Button(btn_frame, text="Signup",
                  command=lambda: controller.show_frame(TeacherSignup)).pack(side="right", expand=True, fill="x")

        #For now, any email can be entered but will be authorised email only so student cant create account
        #Will change entirely
        tk.Label(self, text="Enter school email").pack()
        self.email = tk.Entry(self)
        self.email.pack()

        tk.Label(self, text="Enter password").pack()
        self.password = tk.Entry(self, show="*")
        self.password.pack()

        tk.Button(self, text="Register", command=self.register).pack(pady=10)

        self.controller = controller

    def register(self):
        email = self.email.get().strip()
        pw = self.password.get().strip()

        if teacher_exists(email):
            messagebox.showerror("Error", "Email already registered")
            return

        if len(pw) < 4:
            messagebox.showerror("Error", "Password too short (min 4 chars)")
            return

        add_teacher(email, pw)
        messagebox.showinfo("Success", "Account created!")
        self.controller.show_frame(TeacherLogin)

class ForgotPasswordPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.reset_code = None
        self.user_email = None

        tk.Label(self, text="Forgot Password", font=("Arial", 18)).pack(pady=10)

        tk.Label(self, text="Enter your school email").pack()
        self.email_entry = tk.Entry(self)
        self.email_entry.pack()

        tk.Button(self, text="Send Reset Code", command=self.send_code).pack(pady=10)
        tk.Button(self, text="Back", command=lambda: controller.show_frame(TeacherLogin)).pack(pady=5)

    def send_code(self):
        email = self.email_entry.get().strip()

        if not teacher_exists(email):
            messagebox.showerror("Error", "This email is not registered")
            return

        self.user_email = email
        self.reset_code = "".join(random.choices(string.digits, k=6))

        # Simulate email sending
        messagebox.showinfo("Code Sent", f"Reset code sent to {email}.\n(Code: {self.reset_code})")

        self.controller.frames[ResetPasswordPage].set_email_and_code(email, self.reset_code)
        self.controller.show_frame(ResetPasswordPage)

class ResetPasswordPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.correct_code = None
        self.user_email = None

        tk.Label(self, text="Reset Password", font=("Arial", 18)).pack(pady=10)

        tk.Label(self, text="Enter reset code").pack()
        self.code_entry = tk.Entry(self)
        self.code_entry.pack()

        tk.Label(self, text="Enter new password").pack()
        self.new_password = tk.Entry(self, show="*")
        self.new_password.pack()

        tk.Button(self, text="Confirm", command=self.reset_password).pack(pady=10)
        tk.Button(self, text="Back", command=lambda: controller.show_frame(TeacherLogin)).pack(pady=5)

    def set_email_and_code(self, email, code):
        self.user_email = email
        self.correct_code = code

    def reset_password(self):
        code = self.code_entry.get().strip()
        new_pw = self.new_password.get().strip()

        if code != self.correct_code:
            messagebox.showerror("Error", "Invalid reset code")
            return

        if len(new_pw) < 4:
            messagebox.showerror("Error", "Password too short")
            return

        update_password(self.user_email, new_pw)
        messagebox.showinfo("Success", "Password has been reset.")
        self.controller.show_frame(TeacherLogin)


class BlankPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        tk.Label(self, text="This is a blank page", font=("Arial", 16)).pack(pady=50)
        tk.Button(self, text="Back to Main Menu",
                  command=lambda: controller.show_frame(MainPage)).pack()


if __name__ == "__main__":
    init_db()
    app = PasswordManagerApp()
    app.mainloop()
