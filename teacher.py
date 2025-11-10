from tkinter import *
from tkinter import ttk, messagebox
import sqlite3

class teacherclass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x650+220+100")
        self.root.title("Inventory Management System || Develop By Aronna")
        self.root.focus_force()

        # ===== Variables =====
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()
        self.var_user_type = StringVar(value="Teacher")
        self.var_teacher_id = StringVar()
        self.var_name = StringVar()
        self.var_email = StringVar()
        self.var_contact = StringVar()
        self.var_gender = StringVar()
        self.var_department = StringVar()

        # ===== Search Frame =====
        SearchFrame = LabelFrame(self.root, text="Search Teacher", bg="#ffe0b2",
                                 font=("Times New Roman", 12, "bold"), bd=2, relief=RIDGE)
        SearchFrame.place(x=250, y=10, width=600, height=70)

        cmb_search = ttk.Combobox(SearchFrame, textvariable=self.var_searchby,
                                  values=("Select", "TeacherID", "Name"),
                                  state='readonly', justify=CENTER, font=("Times New Roman", 12))
        cmb_search.place(x=10, y=15, width=180)
        cmb_search.current(0)

        txt_search = Entry(SearchFrame, textvariable=self.var_searchtxt,
                           font=("Goudy Old Style", 15), bg="#fff3e0", fg="#bf360c")
        txt_search.place(x=200, y=15, width=200)

        btn_search = Button(SearchFrame, text="Search",
                            font=("Goudy Old Style", 15), bg="#fb8c00", fg="white", cursor="hand2",
                            command=self.search)
        btn_search.place(x=410, y=15, width=150, height=30)
        btn_search.bind("<Enter>", lambda e: btn_search.config(bg="#ef6c00"))
        btn_search.bind("<Leave>", lambda e: btn_search.config(bg="#fb8c00"))

        # ===== Stylish Input Frame =====
        self.frame = Frame(self.root, bd=2, relief=RIDGE, bg="#e0f7fa")
        self.frame.place(x=20, y=100, width=1060, height=220)

        y_position = 20
        x_left = 20
        x_right = 520
        gap_y = 50

        # Custom colors
        label_color = "#00796b"
        entry_bg = "#b2dfdb"
        entry_fg = "#004d40"

        # Left column
        self.create_label_entry(self.frame, "TeacherID", self.var_teacher_id, x_left, y_position, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Name", self.var_name, x_left, y_position + gap_y, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Email", self.var_email, x_left, y_position + 2*gap_y, label_color, entry_bg, entry_fg)

        # Right column
        self.create_label_entry(self.frame, "Contact", self.var_contact, x_right, y_position, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Gender", self.var_gender, x_right, y_position + gap_y, label_color, entry_bg, entry_fg)

        # === Department Combobox ===
        lbl_dept = Label(self.frame, text="Department", font=("Goudy Old Style", 15, "bold"),
                         bg="#e0f7fa", fg=label_color)
        lbl_dept.place(x=x_right, y=y_position + 2*gap_y)
        cmb_department = ttk.Combobox(self.frame, textvariable=self.var_department,
                                      values=("CSE", "EEE", "BBA", "Civil", "Mechanical", "Architecture"),
                                      state='readonly', font=("Times New Roman", 12), justify=CENTER)
        cmb_department.place(x=x_right + 120, y=y_position + 2*gap_y, width=200)
        cmb_department.current(0)

        # User Type
        lbl_usertype = Label(self.frame, text="User Type", font=("Goudy Old Style", 15, "bold"),
                             bg="#e0f7fa", fg="#00796b")
        lbl_usertype.place(x=x_left, y=y_position + 3*gap_y)
        cmb_usertype = ttk.Combobox(self.frame, textvariable=self.var_user_type,
                                    values=("Teacher", "Admin"), state='readonly',
                                    font=("Times New Roman", 12), justify=CENTER)
        cmb_usertype.place(x=x_left + 120, y=y_position + 3*gap_y, width=200)
        cmb_usertype.current(0)

        # ===== Buttons Frame =====
        btn_frame = Frame(self.root, bd=2, relief=RIDGE, bg="#f3e5f5")
        btn_frame.place(x=20, y=330, width=1060, height=50)

        self.btn_save = self.create_button(btn_frame, "Save", 200, 10, "#145F82", "#0e3d56", self.add)
        self.btn_update = self.create_button(btn_frame, "Update", 350, 10, "#4caf50", "#449d48", self.update)
        self.btn_delete = self.create_button(btn_frame, "Delete", 500, 10, "#f44336", "#d32f2f", self.delete)
        self.btn_clear = self.create_button(btn_frame, "Clear", 650, 10, "#9c27b0", "#7b1fa2", self.clear)

        # ===== Teacher Table =====
        teacher_frame = Frame(self.root, bd=3, relief=RIDGE, bg="#fffde7")
        teacher_frame.place(x=20, y=390, width=1060, height=240)

        scroll_x = Scrollbar(teacher_frame, orient=HORIZONTAL)
        scroll_y = Scrollbar(teacher_frame, orient=VERTICAL)

        self.TeacherTable = ttk.Treeview(
            teacher_frame,
            columns=("TeacherId", "Name", "Email", "Contact", "Gender", "Department", "UserType"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.TeacherTable.xview)
        scroll_y.config(command=self.TeacherTable.yview)

        self.TeacherTable.pack(fill=BOTH, expand=1)

        # Table styling
        style = ttk.Style()
        style.configure("Treeview", font=("Goudy Old Style", 12), rowheight=25)
        style.configure("Treeview.Heading", font=("Goudy Old Style", 13, "bold"), background="#ffcc80", foreground="#bf360c")

        for col, width in zip(["TeacherId", "Name", "Email", "Contact", "Gender", "Department", "UserType"],
                              [80, 150, 200, 120, 100, 120, 100]):
            self.TeacherTable.column(col, width=width)
            self.TeacherTable.heading(col, text=col)

        self.TeacherTable['show'] = 'headings'
        self.TeacherTable.bind("<ButtonRelease-1>", self.get_data)

        self.fetch_data()

    # ===== Utility Functions =====
    def create_label_entry(self, parent, text, variable, x, y, lbl_color="#000", ent_bg="lightyellow", ent_fg="black", show=None):
        lbl = Label(parent, text=text, font=("Goudy Old Style", 15, "bold"), bg="#e0f7fa", fg=lbl_color)
        lbl.place(x=x, y=y)
        txt = Entry(parent, textvariable=variable, font=("Goudy Old Style", 15),
                    bg=ent_bg, fg=ent_fg, relief=RIDGE, bd=2, show=show)
        txt.place(x=x + 120, y=y, width=200)
        return txt

    def create_button(self, parent, text, x, y, color, hover_color, command=None):
        btn = Button(parent, text=text, font=("Goudy Old Style", 15),
                     bg=color, fg="white", cursor="hand2", command=command)
        btn.place(x=x, y=y, width=110, height=30)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    # ===== CRUD Functions =====
    def add(self):
        con = sqlite3.connect("IMS.db")
        cur = con.cursor()
        try:
            if self.var_teacher_id.get() == "" or self.var_name.get() == "":
                messagebox.showerror("Error", "TeacherID & Name are Required", parent=self.root)
            else:
                cur.execute("INSERT INTO teacher(teacherid, Name, Email, Contact, Gender, Department, UserType) VALUES(?,?,?,?,?,?,?)", (
                    self.var_teacher_id.get(),
                    self.var_name.get(),
                    self.var_email.get(),
                    self.var_contact.get(),
                    self.var_gender.get(),
                    self.var_department.get(),
                    self.var_user_type.get()
                ))
                con.commit()
                messagebox.showinfo("Success", "Teacher Added Successfully", parent=self.root)
                self.fetch_data()
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    def fetch_data(self):
        con = sqlite3.connect("IMS.db")
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM teacher")
            rows = cur.fetchall()
            self.TeacherTable.delete(*self.TeacherTable.get_children())
            for row in rows:
                self.TeacherTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def search(self):
        con = sqlite3.connect("IMS.db")
        cur = con.cursor()
        try:
            if self.var_searchby.get() == "Select":
                messagebox.showerror("Error", "Select Search By Option", parent=self.root)
            elif self.var_searchtxt.get() == "":
                messagebox.showerror("Error", "Enter Search Text", parent=self.root)
            else:
                if self.var_searchby.get() == "TeacherID":
                    cur.execute("SELECT * FROM teacher WHERE teacherid LIKE ?", ('%'+self.var_searchtxt.get()+'%',))
                else:
                    cur.execute("SELECT * FROM teacher WHERE Name LIKE ?", ('%'+self.var_searchtxt.get()+'%',))
                rows = cur.fetchall()
                self.TeacherTable.delete(*self.TeacherTable.get_children())
                for row in rows:
                    self.TeacherTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def get_data(self, ev):
        f = self.TeacherTable.focus()
        content = self.TeacherTable.item(f)
        row = content["values"]
        if row:
            self.var_teacher_id.set(row[0])
            self.var_name.set(row[1])
            self.var_email.set(row[2])
            self.var_contact.set(row[3])
            self.var_gender.set(row[4])
            self.var_department.set(row[5])
            self.var_user_type.set(row[6])

    def update(self):
        con = sqlite3.connect("IMS.db")
        cur = con.cursor()
        try:
            if self.var_teacher_id.get() == "":
                messagebox.showerror("Error", "Select teacher from table", parent=self.root)
            else:
                cur.execute("UPDATE teacher SET Name=?, Email=?, Contact=?, Gender=?, Department=?, UserType=? WHERE teacherid=?", (
                    self.var_name.get(),
                    self.var_email.get(),
                    self.var_contact.get(),
                    self.var_gender.get(),
                    self.var_department.get(),
                    self.var_user_type.get(),
                    self.var_teacher_id.get()
                ))
                con.commit()
                messagebox.showinfo("Success", "Teacher Updated Successfully", parent=self.root)
                self.fetch_data()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    def delete(self):
        con = sqlite3.connect("IMS.db")
        cur = con.cursor()
        try:
            if self.var_teacher_id.get() == "":
                messagebox.showerror("Error", "Select teacher from table", parent=self.root)
            else:
                cur.execute("DELETE FROM teacher WHERE teacherid=?", (self.var_teacher_id.get(),))
                con.commit()
                messagebox.showinfo("Success", "Teacher Deleted Successfully", parent=self.root)
                self.fetch_data()
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.root)
        finally:
            con.close()

    def clear(self):
        self.var_teacher_id.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.var_contact.set("")
        self.var_gender.set("")
        self.var_department.set("CSE")  # default selection
        self.var_user_type.set("Teacher")
        self.fetch_data()


if __name__ == "__main__":
    root = Tk()
    obj = teacherclass(root)
    root.mainloop()
