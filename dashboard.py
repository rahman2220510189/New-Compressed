from tkinter import *
from PIL import Image, ImageTk
from teacher import teacherclass
from student import studentclass
from equipment import EquipmentPage
import sqlite3

# === Database files ===
TEACHER_DB = "IMS.db"
STUDENT_DB = "student.db"
EQUIP_DB = "equipment.db"


class IMS:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1350x700+0+0")
        self.root.title("IOT Management System || Develop By Aronna")
        self.root.config(bg="white")

        # === Load title image ===
        self.icon_title = Image.open("image/iot.jpg").resize((60, 60))
        self.icon_title = ImageTk.PhotoImage(self.icon_title)

        # === Title label ===
        title = Label(
            self.root,
            text="IOT Management System",
            image=self.icon_title,
            compound=LEFT,
            font=("times new roman", 35, "bold"),
            bg="#010c48",
            fg="white",
            anchor="w",
            padx=20
        )
        title.place(x=0, y=0, relwidth=1, height=70)

        # === Welcome label (below title) ===
        self.lbl_welcome = Label(
            self.root,
            text="Welcome to IOT Management System",
            font=("times new roman", 18, "bold"),
            bg="#34495e",
            fg="white",
            anchor="center"
        )
        self.lbl_welcome.place(x=0, y=70, relwidth=1, height=30)

        # === Logout button ===
        btn_logout = Button(
            self.root,
            text="Logout",
            font=("times new roman", 15, "bold"),
            bg="#f39c12",
            fg="white",
            activebackground="#e67e22",
            activeforeground="white",
            cursor="hand2",
            bd=0
        )
        btn_logout.place(x=1150, y=10, height=50, width=150)

        # === Left menu frame ===
        LeftMenu = Frame(self.root, bd=2, relief=RIDGE, bg="#2c3e50")
        LeftMenu.place(x=0, y=102, width=200, height=700)

        # === Menu logo ===
        self.menu_logo = Image.open("image/mainmenulogo.jpg").resize((180, 120))
        self.menu_logo = ImageTk.PhotoImage(self.menu_logo)

        lbl_logo = Label(LeftMenu, image=self.menu_logo, bg="#2c3e50")
        lbl_logo.pack(side=TOP, pady=10)

        # === Main Menu text ===
        lbl_menu = Label(
            LeftMenu,
            text="Main Menu",
            font=("times new roman", 20, "bold"),
            bg="#16a085",
            fg="white"
        )
        lbl_menu.pack(side=TOP, fill=X, pady=(0, 10))

        # === Side icon for buttons ===
        self.side_icon = ImageTk.PhotoImage(Image.open("image/sideicon.webp").resize((25, 25)))

        # === Button style ===
        btn_style = {
            "font": ("times new roman", 15, "bold"),
            "bd": 0,
            "relief": FLAT,
            "cursor": "hand2",
            "compound": LEFT,
            "anchor": "w",
            "image": self.side_icon,
            "padx": 10,
            "bg": "#34495e",
            "fg": "white",
            "activebackground": "#16a085",
            "activeforeground": "white"
        }

        # === Hover effect ===
        def on_enter(e):
            e.widget['bg'] = "#16a085"

        def on_leave(e):
            e.widget['bg'] = "#34495e"

        # === Menu buttons ===
        menu_items = [
            ("Dashboard", None),
            ("Teacher", self.teacher),
            ("Student", self.student),
            ("Borrowed Items", None),
            ("Equipments", self.equipment)
        ]

        for item, cmd in menu_items:
            b = Button(LeftMenu, text=item, command=cmd, **btn_style)
            b.pack(side=TOP, fill=X)
            b.bind("<Enter>", on_enter)
            b.bind("<Leave>", on_leave)

        # === Dashboard boxes (Centered) ===
        box_width = 250
        box_height = 150
        x_gap = 50
        screen_width = 1350

        # First row (Teacher + Student)
        total_width_first_row = (box_width * 2) + x_gap
        x_start_first_row = (screen_width - total_width_first_row) // 2
        y_first_row = 150

        self.lbl_teacher = Label(self.root, text="Total Teacher\n[0]", bg="#3498db", fg="white",
                                 font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_teacher.place(x=x_start_first_row, y=y_first_row, width=box_width, height=box_height)

        self.lbl_student = Label(self.root, text="Total Student\n[0]", bg="#e74c3c", fg="white",
                                 font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_student.place(x=x_start_first_row + box_width + x_gap, y=y_first_row,
                               width=box_width, height=box_height)

        # Second row (Equipments + Available Equipment)
        total_width_second_row = (box_width * 2) + x_gap
        x_start_second_row = (screen_width - total_width_second_row) // 2
        y_second_row = 350

        self.lbl_items = Label(self.root, text="Total Equipments\n[0]", bg="#2ecc71", fg="white",
                               font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_items.place(x=x_start_second_row, y=y_second_row, width=box_width, height=box_height)

        self.lbl_available = Label(self.root, text="Available Equipments\n[0]", bg="#9b59b6", fg="white",
                                   font=("goudy old style", 20, "bold"), bd=8, relief=RIDGE)
        self.lbl_available.place(x=x_start_second_row + box_width + x_gap, y=y_second_row,
                                 width=box_width, height=box_height)

        # === Footer ===
        lbl_footer = Label(
            self.root,
            text="IOT Management System || Develop By Aronna Das\nFor any technical issue please Contact: aronnacse@gmail.com",
            font=("times new roman", 12),
            bg="#34495e", fg="white"
        )
        lbl_footer.pack(side=BOTTOM, fill=X)

        # === Auto update counts ===
        self.update_counts()

    # === Teacher Window ===
    def teacher(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = teacherclass(self.new_win)

    # === Student Window ===
    def student(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = studentclass(self.new_win)

    # === Equipment Window ===
    def equipment(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = EquipmentPage(self.new_win)

    # === Auto update dashboard counts ===
    def update_counts(self):
        # Teacher
        try:
            con = sqlite3.connect(TEACHER_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM teacher")
            teacher_count = cur.fetchone()[0]
            con.close()
        except:
            teacher_count = 0

        # Student
        try:
            con = sqlite3.connect(STUDENT_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM student")
            student_count = cur.fetchone()[0]
            con.close()
        except:
            student_count = 0

        # Equipment (total)
        try:
            con = sqlite3.connect(EQUIP_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM equipments")
            equip_count = cur.fetchone()[0]
            con.close()
        except:
            equip_count = 0

        # Available equipment (status='available')
        try:
            con = sqlite3.connect(EQUIP_DB)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM equipments WHERE status='available'")
            available_count = cur.fetchone()[0]
            con.close()
        except:
            available_count = 0

        # Update labels
        self.lbl_teacher.config(text=f"Total Teacher\n[{teacher_count}]")
        self.lbl_student.config(text=f"Total Student\n[{student_count}]")
        self.lbl_items.config(text=f"Total Equipments\n[{equip_count}]")
        self.lbl_available.config(text=f"Available Equipments\n[{available_count}]")

        # Auto refresh every 2 sec
        self.root.after(2000, self.update_counts)


if __name__ == "__main__":
    root = Tk()
    obj = IMS(root)
    root.mainloop()
