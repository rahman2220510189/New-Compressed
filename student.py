from tkinter import *
from tkinter import ttk, messagebox
import sqlite3

class studentclass:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x600+220+130")
        self.root.title("Inventory Management System || Student Management")
        self.root.focus_force()

        # ===== Variables =====
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()
        self.var_student_id = StringVar()
        self.var_name = StringVar()
        self.var_email = StringVar()
        self.var_contact = StringVar()
        self.var_gender = StringVar()
        self.var_department = StringVar()
        self.var_user_type = StringVar(value="Student")

        # ===== Search Frame =====
        SearchFrame = LabelFrame(self.root, text="Search Student", bg="#ffe0b2",
                                 font=("Times New Roman", 12, "bold"), bd=2, relief=RIDGE)
        SearchFrame.place(x=250, y=20, width=600, height=70)

        cmb_search = ttk.Combobox(SearchFrame, textvariable=self.var_searchby,
                                  values=("Select", "studentid", "Name"),
                                  state='readonly', justify=CENTER, font=("Times New Roman", 12))
        cmb_search.place(x=10, y=15, width=180)
        cmb_search.current(0)

        txt_search = Entry(SearchFrame, textvariable=self.var_searchtxt,
                           font=("Goudy Old Style", 15), bg="#fff3e0", fg="#bf360c")
        txt_search.place(x=200, y=15, width=200)

        btn_search = Button(SearchFrame, text="Search",
                            font=("Goudy Old Style", 15), bg="#fb8c00", fg="white",
                            cursor="hand2", command=self.search)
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
        self.create_label_entry(self.frame, "StudentID", self.var_student_id, x_left, y_position, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Name", self.var_name, x_left, y_position + gap_y, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Email", self.var_email, x_left, y_position + 2*gap_y, label_color, entry_bg, entry_fg)

        # Right column
        self.create_label_entry(self.frame, "Contact", self.var_contact, x_right, y_position, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Gender", self.var_gender, x_right, y_position + gap_y, label_color, entry_bg, entry_fg)
        self.create_label_entry(self.frame, "Department", self.var_department, x_right, y_position + 2*gap_y, label_color, entry_bg, entry_fg)

        # User Type
        lbl_usertype = Label(self.frame, text="User Type", font=("Goudy Old Style", 15, "bold"), bg="#e0f7fa", fg="#00796b")
        lbl_usertype.place(x=x_left, y=y_position + 3*gap_y)
        cmb_usertype = ttk.Combobox(self.frame, textvariable=self.var_user_type,
                                    values=("Student", "Admin"), state='readonly',
                                    font=("Times New Roman", 12), justify=CENTER)
        cmb_usertype.place(x=x_left + 120, y=y_position + 3*gap_y, width=200)
        cmb_usertype.current(0)

        # ===== Buttons =====
        button_y = y_position + 3*gap_y
        self.btn_save = self.create_button(self.frame, "Save", 400, button_y, "#145F82", "#0e3d56", self.add)
        self.btn_update = self.create_button(self.frame, "Update", 520, button_y, "#4caf50", "#449d48", self.update)
        self.btn_delete = self.create_button(self.frame, "Delete", 640, button_y, "#f44336", "#d32f2f", self.delete)
        self.btn_clear = self.create_button(self.frame, "Clear", 760, button_y, "#9c27b0", "#7b1fa2", self.clear)

        # ===== Student Table =====
        table_y = 100 + 220 + 30
        student_frame = Frame(self.root, bd=3, relief=RIDGE, bg="#fffde7")
        student_frame.place(x=20, y=table_y, width=1060, height=250)

        scroll_x = Scrollbar(student_frame, orient=HORIZONTAL)
        scroll_y = Scrollbar(student_frame, orient=VERTICAL)

        self.StudentTable = ttk.Treeview(
            student_frame,
            columns=("studentid", "Name", "Email", "Contact", "Gender", "Department", "UserType"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )
        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.StudentTable.xview)
        scroll_y.config(command=self.StudentTable.yview)

        self.StudentTable.pack(fill=BOTH, expand=1)

        # Table styling
        style = ttk.Style()
        style.configure("Treeview", font=("Goudy Old Style", 12), rowheight=25)
        style.configure("Treeview.Heading", font=("Goudy Old Style", 13, "bold"), background="#ffcc80", foreground="#bf360c")

        for col, width in zip(["studentid", "Name", "Email", "Contact", "Gender", "Department", "UserType"],
                              [80, 150, 200, 120, 100, 120, 100]):
            self.StudentTable.column(col, width=width)
            self.StudentTable.heading(col, text=col)

        self.StudentTable['show'] = 'headings'
        self.StudentTable.bind("<ButtonRelease-1>", self.get_data)

        self.create_table_db()
        self.fetch_data()

    # ===== Utility Functions =====
    def create_label_entry(self, parent, text, variable, x, y, lbl_color="#000", ent_bg="lightyellow", ent_fg="black", show=None, state="normal"):
        lbl = Label(parent, text=text, font=("Goudy Old Style", 15, "bold"), bg="#e0f7fa", fg=lbl_color)
        lbl.place(x=x, y=y)
        txt = Entry(parent, textvariable=variable, font=("Goudy Old Style", 15),
                    bg=ent_bg, fg=ent_fg, relief=RIDGE, bd=2, show=show, state=state)
        txt.place(x=x + 120, y=y, width=200)
        return txt

    def create_button(self, parent, text, x, y, color, hover_color, command=None):
        btn = Button(parent, text=text, font=("Goudy Old Style", 15),
                     bg=color, fg="white", cursor="hand2", command=command)
        btn.place(x=x, y=y, width=110, height=30)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    # ===== Database Creation =====
    def create_table_db(self):
        con = sqlite3.connect("student.db")
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS student (
                studentid TEXT PRIMARY KEY,
                Name TEXT,
                Email TEXT,
                Contact TEXT,
                Gender TEXT,
                Department TEXT,
                UserType TEXT
            )
        """)
        con.commit()
        con.close()

    # ===== CRUD Functions =====
    def add(self):
        con = sqlite3.connect("student.db")
        cur = con.cursor()
        try:
            if self.var_student_id.get() == "" or self.var_name.get() == "":
                messagebox.showerror("Error", "StudentID and Name are required", parent=self.root)
            else:
                cur.execute("INSERT INTO student(studentid, Name, Email, Contact, Gender, Department, UserType) VALUES(?,?,?,?,?,?,?)",
                            (self.var_student_id.get(),
                             self.var_name.get(),
                             self.var_email.get(),
                             self.var_contact.get(),
                             self.var_gender.get(),
                             self.var_department.get(),
                             self.var_user_type.get()))
                con.commit()
                messagebox.showinfo("Success", "Student Added Successfully", parent=self.root)
                self.fetch_data()
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to: {str(ex)}", parent=self.root)
        finally:
            con.close()

    def fetch_data(self):
        con = sqlite3.connect("student.db")
        cur = con.cursor()
        try:
            cur.execute("SELECT * FROM student")
            rows = cur.fetchall()
            self.StudentTable.delete(*self.StudentTable.get_children())
            for row in rows:
                self.StudentTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def search(self):
        con = sqlite3.connect("student.db")
        cur = con.cursor()
        try:
            if self.var_searchby.get() == "Select":
                messagebox.showerror("Error", "Select Search By Option", parent=self.root)
            elif self.var_searchtxt.get() == "":
                messagebox.showerror("Error", "Enter Search Text", parent=self.root)
            else:
                cur.execute(f"SELECT * FROM student WHERE {self.var_searchby.get()} LIKE ?",
                            ('%'+self.var_searchtxt.get()+'%',))
                rows = cur.fetchall()
                self.StudentTable.delete(*self.StudentTable.get_children())
                for row in rows:
                    self.StudentTable.insert("", END, values=row)
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def get_data(self, ev):
        f = self.StudentTable.focus()
        content = self.StudentTable.item(f)
        row = content["values"]
        if row:
            self.var_student_id.set(row[0])
            self.var_name.set(row[1])
            self.var_email.set(row[2])
            self.var_contact.set(row[3])
            self.var_gender.set(row[4])
            self.var_department.set(row[5])
            self.var_user_type.set(row[6])

    def update(self):
        con = sqlite3.connect("student.db")
        cur = con.cursor()
        try:
            if self.var_student_id.get() == "":
                messagebox.showerror("Error", "Select student from table", parent=self.root)
            else:
                cur.execute("UPDATE student SET Name=?, Email=?, Contact=?, Gender=?, Department=?, UserType=? WHERE studentid=?",
                            (self.var_name.get(),
                             self.var_email.get(),
                             self.var_contact.get(),
                             self.var_gender.get(),
                             self.var_department.get(),
                             self.var_user_type.get(),
                             self.var_student_id.get()))
                con.commit()
                messagebox.showinfo("Success", "Student Updated Successfully", parent=self.root)
                self.fetch_data()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def delete(self):
        con = sqlite3.connect("student.db")
        cur = con.cursor()
        try:
            if self.var_student_id.get() == "":
                messagebox.showerror("Error", "Select student from table", parent=self.root)
            else:
                cur.execute("DELETE FROM student WHERE studentid=?", (self.var_student_id.get(),))
                con.commit()
                messagebox.showinfo("Success", "Student Deleted Successfully", parent=self.root)
                self.fetch_data()
                self.clear()
        except Exception as ex:
            messagebox.showerror("Error", f"Error due to {str(ex)}", parent=self.root)
        finally:
            con.close()

    def clear(self):
        self.var_student_id.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.var_contact.set("")
        self.var_gender.set("")
        self.var_department.set("")
        self.var_user_type.set("Student")


if __name__ == "__main__":
    root = Tk()
    obj = studentclass(root)
    root.mainloop()
