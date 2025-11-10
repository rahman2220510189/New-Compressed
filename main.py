from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import sqlite3
from datetime import datetime

# === Database files ===
ADMIN_DB = "admin.db"
TEACHER_DB = "IMS.db"
STUDENT_DB = "student.db"
EQUIP_DB = "equipment.db"

# === Initialize Admin DB ===
def init_admin_db():
    con = sqlite3.connect(ADMIN_DB)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    cur.execute("SELECT * FROM admin WHERE username='admin'")
    if not cur.fetchone():
        cur.execute("INSERT INTO admin (username, password) VALUES (?, ?)", ('admin', 'admin123'))
    con.commit()
    con.close()

# === Dashboard Class ===
class IMS:
    def __init__(self, root, login_root, username="User"):
        self.root = root
        self.login_root = login_root
        self.root.geometry("1350x700+0+0")
        self.root.title("Inventory Management System || Develop By Aronna")
        self.root.config(bg="#f0f2f5")
        self.active_button = None

        # === Title ===
        self.icon_title = Image.open("image/diu4.jpeg").resize((60, 60))
        self.icon_title = ImageTk.PhotoImage(self.icon_title)
        title = Label(self.root, text="Inventory Management System", image=self.icon_title,
                      compound=LEFT, font=("times new roman", 35, "bold"),
                      bg="#010c48", fg="white", anchor="w", padx=20)
        title.place(x=0, y=0, relwidth=1, height=70)

        # === Logout Button ===
        btn_logout = Button(self.root, text="Logout", font=("times new roman", 15, "bold"),
                            bg="#e74c3c", fg="white", cursor="hand2", command=self.logout)
        btn_logout.place(x=1150, y=10, height=50, width=150)

        # === Welcome Frame ===
        self.welcome_frame = Frame(self.root, bg="#1abc9c", bd=0, relief=RIDGE)
        self.welcome_frame.place(x=220, y=80, width=750, height=100)
        self.welcome_text = Label(self.welcome_frame,
                                  text=f"Welcome to Inventory Management System, {username}!",
                                  font=("times new roman", 24, "bold"),
                                  bg="#1abc9c", fg="white")
        self.welcome_text.pack(expand=True, fill=BOTH)

        # === Clock Frame ===
        self.clock_frame = Frame(self.root, bg="#16a085", bd=0, relief=RIDGE)
        self.clock_frame.place(x=980, y=80, width=350, height=100)
        self.lbl_time = Label(self.clock_frame, font=("times new roman", 16, "bold"),
                              bg="#16a085", fg="white")
        self.lbl_time.pack(expand=True, fill=BOTH)
        self.update_clock()

        # === Left Menu ===
        self.LeftMenuShadow = Frame(self.root, bg="#bdc3c7")
        self.LeftMenuShadow.place(x=0, y=102, width=210, height=700)
        self.LeftMenu = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        self.LeftMenu.place(x=0, y=102, width=200, height=700)

        self.menu_logo = Image.open("image/mainmenulogo.jpg").resize((180, 120))
        self.menu_logo = ImageTk.PhotoImage(self.menu_logo)
        lbl_logo = Label(self.LeftMenu, image=self.menu_logo, bg="white")
        lbl_logo.pack(side=TOP, pady=10)

        lbl_menu = Label(self.LeftMenu, text="Main Menu", font=("times new roman", 20, "bold"),
                         bg="#009688", fg="white")
        lbl_menu.pack(side=TOP, fill=X, pady=(0, 10))

        self.side_icon = ImageTk.PhotoImage(Image.open("image/sideicon.webp").resize((25, 25)))

        # === Menu Buttons ===
        self.menu_buttons = []
        menu_items = [
            ("Dashboard", None),
            ("Teacher", self.teacher),
            ("Student", self.student),
            ("Borrowed Items", self.borrow_items),
            ("Equipments", self.equipment)
        ]
        for item, cmd in menu_items:
            b = Button(self.LeftMenu, text=item, command=lambda c=cmd, btn=item: self.menu_click(c, btn),
                       font=("times new roman", 15, "bold"), bd=0, relief=FLAT, cursor="hand2",
                       compound=LEFT, anchor="w", image=self.side_icon, padx=10, bg="white", fg="#2c3e50")
            b.pack(side=TOP, fill=X, pady=5)
            b.bind("<Enter>", lambda e, w=b: w.config(bg="#16a085", fg="white"))
            b.bind("<Leave>", lambda e, w=b: w.config(
                bg="white" if self.active_button != w else "#1abc9c",
                fg="#2c3e50" if self.active_button != w else "white"
            ))
            self.menu_buttons.append(b)

        # === Dashboard Boxes ===
        self.create_dashboard_boxes()

        # === Notifications + Graph ===
        self.create_notification_panel_centered()

        # Auto Refresh
        self.refresh_dashboard()

    # --- Clock update method ---
    def update_clock(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        current_date = now.strftime("%d-%m-%Y")
        self.lbl_time.config(text=f"{current_date}  {current_time}")
        self.root.after(1000, self.update_clock)

    # --- Menu Click Handler ---
    def menu_click(self, cmd, btn_text):
        for b in self.menu_buttons:
            b.config(bg="white", fg="#2c3e50")
        for b in self.menu_buttons:
            if b.cget("text") == btn_text:
                b.config(bg="#1abc9c", fg="white")
                self.active_button = b
        if cmd:
            cmd()

    # --- Dashboard Boxes ---
    def create_dashboard_boxes(self):
        box_width = 250
        box_height = 150
        x_gap = 50
        screen_width = 1350
        total_width = (box_width * 3) + (x_gap * 2)
        x_start = (screen_width - total_width) // 2
        y_pos = 200

        self.lbl_teacher = Label(self.root, text="Total Teacher\n[0]", bg="#33bbf9", fg="white",
                                 font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_teacher.place(x=x_start, y=y_pos, width=box_width, height=box_height)

        self.lbl_student = Label(self.root, text="Total Student\n[0]", bg="#ff5722", fg="white",
                                 font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_student.place(x=x_start + box_width + x_gap, y=y_pos, width=box_width, height=box_height)

        self.lbl_items = Label(self.root, text="Total Equipments\n[0]", bg="#8bc34a", fg="white",
                               font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_items.place(x=x_start + (box_width + x_gap) * 2, y=y_pos, width=box_width, height=box_height)

    # --- Notification Panel + Graph ---
    def create_notification_panel_centered(self):
        notif_width = 400
        notif_height = 250
        graph_width = 300
        total_width = notif_width + graph_width + 30
        x_start = (1350 - total_width) // 2
        y_pos = 400

        # Notifications Frame
        self.notification_frame = Frame(self.root, bg="#2c3e50", bd=5, relief=RIDGE)
        self.notification_frame.place(x=x_start, y=y_pos, width=notif_width, height=notif_height)
        Label(self.notification_frame, text="Notifications", font=("Arial", 16, "bold"),
              bg="#2c3e50", fg="white").pack(side=TOP, fill=X)
        self.notif_box = Text(self.notification_frame, font=("Arial", 12), wrap=WORD, bg="#34495e", fg="white")
        self.notif_box.pack(fill=BOTH, expand=1)
        self.notif_box.tag_config("alert", foreground="red")
        self.notif_box.tag_config("ok", foreground="lightgreen")

        # Graph Canvas
        self.graph_canvas = Canvas(self.root, width=graph_width, height=notif_height, bg="#f0f2f5", highlightthickness=0)
        self.graph_canvas.place(x=x_start + notif_width + 30, y=y_pos)

    # --- Draw Dashboard Graph ---
    def draw_dashboard_graph(self):
        try:
            teacher_count, student_count, equip_count = self.update_counts()
            self.graph_canvas.delete("all")
            canvas_width = 300
            canvas_height = 250
            margin = 30
            bar_width = 50
            max_value = max(teacher_count, student_count, equip_count, 1)
            scale = (canvas_height - 2 * margin) / max_value

            data = [
                ("Teachers", teacher_count, "#3498db"),
                ("Students", student_count, "#e74c3c"),
                ("Equipments", equip_count, "#2ecc71")
            ]

            for i, (label, value, color) in enumerate(data):
                x0 = margin + i * (bar_width + 30)
                y0 = canvas_height - margin
                x1 = x0 + bar_width
                y1 = y0 - value * scale
                self.graph_canvas.create_rectangle(x0, y0, x1, y1, fill=color)
                self.graph_canvas.create_text((x0+x1)/2, y0 + 15, text=label, font=("Arial", 10))
                self.graph_canvas.create_text((x0+x1)/2, y1 - 10, text=str(value), font=("Arial", 10), fill="black")
        except Exception as e:
            print("Graph error:", e)

    # --- Update Notifications ---
    def update_notifications(self):
        try:
            con = sqlite3.connect(EQUIP_DB)
            cur = con.cursor()
            cur.execute("SELECT name, quantity FROM equipments WHERE quantity < 2")
            low_items = cur.fetchall()
            con.close()

            self.notif_box.config(state="normal")
            self.notif_box.delete("1.0", END)

            if low_items:
                for item in low_items:
                    self.notif_box.insert(END, f"⚠ {item[0]} low stock! (Qty: {item[1]})\n", "alert")
            else:
                self.notif_box.insert(END, "✅ All equipments in stock.\n", "ok")

            self.notif_box.config(state="disabled")
        except:
            pass

    # --- Logout ---
    def logout(self):
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if confirm:
            self.root.destroy()
            root_login = Tk()
            Login(root_login)
            root_login.mainloop()

    # --- Teacher ---
    def teacher(self):
        try:
            from teacher import teacherclass
            self.new_win = Toplevel(self.root)
            self.new_obj = teacherclass(self.new_win)
        except:
            messagebox.showerror("Error", "Teacher UI not found!")

    # --- Student ---
    def student(self):
        try:
            from student import studentclass
            self.new_win = Toplevel(self.root)
            self.new_obj = studentclass(self.new_win)
        except:
            messagebox.showerror("Error", "Student UI not found!")

    # --- Equipments ---
    def equipment(self):
        try:
            from equipment import EquipmentPage
            self.new_win = Toplevel(self.root)
            self.new_obj = EquipmentPage(self.new_win)
        except:
            messagebox.showerror("Error", "Equipment UI not found!")

    # --- Borrowed Items ---
    def borrow_items(self):
        try:
            from borrowitem import BorrowPage
            self.new_win = Toplevel(self.root)
            self.new_obj = BorrowPage(self.new_win)
        except Exception as e:
            messagebox.showerror("Error", f"Borrow Page not found! {str(e)}")

    # --- Update Dashboard Counts ---
    def update_counts(self):
        teacher_count = 0
        student_count = 0
        equip_count = 0
        try:
            con = sqlite3.connect(TEACHER_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM teacher")
            teacher_count = cur.fetchone()[0]
            con.close()
        except: pass

        try:
            con = sqlite3.connect(STUDENT_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM student")
            student_count = cur.fetchone()[0]
            con.close()
        except: pass

        try:
            con = sqlite3.connect(EQUIP_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM equipments")
            equip_count = cur.fetchone()[0]
            con.close()
        except: pass

        self.lbl_teacher.config(text=f"Total Teacher\n[{teacher_count}]")
        self.lbl_student.config(text=f"Total Student\n[{student_count}]")
        self.lbl_items.config(text=f"Total Equipments\n[{equip_count}]")
        return teacher_count, student_count, equip_count

    # --- Auto Refresh Dashboard ---
    def refresh_dashboard(self):
        self.update_counts()
        self.update_notifications()
        self.draw_dashboard_graph()  # <-- bar graph
        self.root.after(3000, self.refresh_dashboard)

# === Admin Login Window ===
class Login:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Login || Inventory Management System")
        self.root.geometry("500x350+400+200")
        self.root.resizable(False, False)

        self.bg_image = Image.open("image/university.jpeg").resize((500, 350))
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)
        self.bg_label = Label(root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        title = Label(root, text="Welcome to Inventory Management System",
                      font=("times new roman", 18, "bold"),
                      bg="#16a085", fg="white")
        title.place(x=0, y=10, width=500, height=40)

        Label(root, text="Username", font=("times new roman", 15), bg="#ffffff").place(x=50, y=80)
        self.txt_user = Entry(root, font=("times new roman", 15))
        self.txt_user.place(x=200, y=80, width=200)

        Label(root, text="Password", font=("times new roman", 15), bg="#ffffff").place(x=50, y=130)
        self.txt_pass = Entry(root, font=("times new roman", 15), show="*")
        self.txt_pass.place(x=200, y=130, width=200)

        Button(root, text="Login", font=("times new roman", 15, "bold"),
               bg="#3498db", fg="white", cursor="hand2", command=self.login).place(x=200, y=180, width=100, height=40)

        Button(root, text="Forgot / Reset Password", font=("times new roman", 12, "bold"),
               bg="#f39c12", fg="white", cursor="hand2", command=self.forgot_password).place(x=150, y=240, width=180, height=40)

    def login(self):
        username = self.txt_user.get()
        password = self.txt_pass.get()
        if username == "" or password == "":
            messagebox.showerror("Error", "All fields are required")
            return
        try:
            con = sqlite3.connect(ADMIN_DB)
            cur = con.cursor()
            cur.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password))
            row = cur.fetchone()
            con.close()
            if row:
                self.root.destroy()
                root_dash = Tk()
                IMS(root_dash, self.root, username=username)
                root_dash.mainloop()
            else:
                messagebox.showerror("Error", "Invalid Username or Password")
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}")

    # --- Forgot Password ---
    def forgot_password(self):
        self.fp_win = Toplevel(self.root)
        self.fp_win.title("Reset Admin Credentials")
        self.fp_win.geometry("400x300+450+250")
        self.fp_win.config(bg="white")

        Label(self.fp_win, text="Old Username:", bg="white", font=("times new roman", 12)).place(x=20, y=30)
        self.var_old_user = StringVar()
        Entry(self.fp_win, textvariable=self.var_old_user, font=("times new roman", 12)).place(x=150, y=30)

        Label(self.fp_win, text="Old Password:", bg="white", font=("times new roman", 12)).place(x=20, y=70)
        self.var_old_pass = StringVar()
        Entry(self.fp_win, textvariable=self.var_old_pass, font=("times new roman", 12), show="*").place(x=150, y=70)

        Label(self.fp_win, text="New Username:", bg="white", font=("times new roman", 12)).place(x=20, y=110)
        self.var_new_user = StringVar()
        Entry(self.fp_win, textvariable=self.var_new_user, font=("times new roman", 12)).place(x=150, y=110)

        Label(self.fp_win, text="New Password:", bg="white", font=("times new roman", 12)).place(x=20, y=150)
        self.var_new_pass = StringVar()
        Entry(self.fp_win, textvariable=self.var_new_pass, font=("times new roman", 12), show="*").place(x=150, y=150)

        Button(self.fp_win, text="Update", bg="#27ae60", fg="white", font=("times new roman", 12, "bold"),
               cursor="hand2", command=self.update_admin).place(x=150, y=200, width=100)

    def update_admin(self):
        old_user = self.var_old_user.get()
        old_pass = self.var_old_pass.get()
        new_user = self.var_new_user.get()
        new_pass = self.var_new_pass.get()
        if old_user == "" or old_pass == "" or new_user == "" or new_pass == "":
            messagebox.showerror("Error", "All fields are required")
            return
        try:
            con = sqlite3.connect(ADMIN_DB)
            cur = con.cursor()
            cur.execute("SELECT * FROM admin WHERE username=? AND password=?", (old_user, old_pass))
            row = cur.fetchone()
            if row:
                cur.execute("UPDATE admin SET username=?, password=? WHERE id=?", (new_user, new_pass, row[0]))
                con.commit()
                con.close()
                messagebox.showinfo("Success", "Admin credentials updated successfully")
                self.fp_win.destroy()
            else:
                messagebox.showerror("Error", "Old credentials are incorrect")
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}")

# === Main ===
if __name__ == "__main__":
    init_admin_db()
    root = Tk()
    obj = Login(root)
    root.mainloop()
