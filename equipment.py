import sqlite3
import os
import webbrowser
from tkinter import *
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageOps
import shutil

DB_NAME = "equipment.db"
IMAGE_FOLDER = "equipment_images"

if not os.path.exists(IMAGE_FOLDER):
    os.makedirs(IMAGE_FOLDER)

def init_db():
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS equipments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        quantity INTEGER DEFAULT 1,
        image_path TEXT,
        url TEXT
    )
    """)
    con.commit()
    con.close()

init_db()

# --- Button with hover effect ---
class HoverButton(Button):
    def __init__(self, master, **kw):
        Button.__init__(self, master=master, **kw)
        self.default_bg = self["bg"]
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, e):
        self["bg"] = "#1abc9c"

    def on_leave(self, e):
        self["bg"] = self.default_bg

class EquipmentPage:
    def __init__(self, root):
        self.root = root
        self.root.title("Equipment Management Interactive")
        self.root.geometry("1350x700")
        self.root.config(bg="#eaf2f8")

        # Title bar
        title_frame = Frame(self.root, bg="#6a11cb")
        title_frame.pack(fill=X)
        Label(title_frame, text="⚙ Equipment Management", font=("Helvetica", 26, "bold"),
              bg="#6a11cb", fg="white", pady=10).pack()

        # Buttons
        btn_frame = Frame(self.root, bg="#eaf2f8")
        btn_frame.pack(fill=X, pady=5)

        HoverButton(btn_frame, text="➕ Add Equipment", bg="#27ae60", fg="white", font=("Helvetica", 14, "bold"),
                    command=self.add_equipment_ui).pack(side=LEFT, padx=5)
        HoverButton(btn_frame, text="✏ Edit Selected", bg="#2980b9", fg="white", font=("Helvetica", 14, "bold"),
                    command=self.edit_selected).pack(side=LEFT, padx=5)
        HoverButton(btn_frame, text="🗑 Delete Selected", bg="#c0392b", fg="white", font=("Helvetica", 14, "bold"),
                    command=self.delete_selected).pack(side=LEFT, padx=5)
        HoverButton(btn_frame, text="🔄 Refresh", bg="#f39c12", fg="white", font=("Helvetica", 14, "bold"),
                    command=self.load_equipments).pack(side=LEFT, padx=5)

        # Treeview Frame
        tree_frame = Frame(self.root, bg="#eaf2f8")
        tree_frame.pack(fill=BOTH, expand=1, padx=10, pady=10)

        scroll_y = Scrollbar(tree_frame, orient=VERTICAL)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x = Scrollbar(tree_frame, orient=HORIZONTAL)
        scroll_x.pack(side=BOTTOM, fill=X)

        columns = ("ID", "Name", "Quantity", "Description", "More Details")
        self.tree = ttk.Treeview(tree_frame,
                                 columns=columns,
                                 show="tree headings",
                                 yscrollcommand=scroll_y.set,
                                 xscrollcommand=scroll_x.set,
                                 height=25)
        self.tree.pack(fill=BOTH, expand=1)
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        font=("Helvetica", 13),
                        rowheight=130,
                        background="#fdfefe",
                        foreground="#2c3e50",
                        fieldbackground="#fdfefe")
        style.map("Treeview",
                  background=[('selected', '#16a085')],
                  foreground=[('selected', 'white')])
        style.configure("Treeview.Heading",
                        font=("Helvetica", 15, "bold"),
                        background="#8e44ad",
                        foreground="white")

        self.tree.heading("#0", text="Image")
        self.tree.column("#0", width=140, anchor=CENTER)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=CENTER if col in ("ID", "Quantity") else W, width=150)

        self.images = {}
        self.buttons = {}

        self.load_data()
        self.root.after(500, self.update_buttons_loop)

        # Bind click for image enlarge
        self.tree.bind("<ButtonRelease-1>", self.on_tree_click)

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.images.clear()

        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT id, name, description, quantity, image_path FROM equipments")
        rows = cur.fetchall()
        con.close()

        for i, (eq_id, name, desc, qty, img_path) in enumerate(rows):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'

            photo = None
            if img_path and os.path.exists(img_path):
                img = Image.open(img_path).resize((100, 100))
                img = ImageOps.expand(img, border=3, fill="black")
                img = ImageOps.pad(img, (110, 110), color="white")
                photo = ImageTk.PhotoImage(img)
                self.images[eq_id] = photo

            self.tree.insert("",
                             END,
                             iid=eq_id,
                             text="",
                             image=photo,
                             values=(eq_id, name, qty, desc, ""),
                             tags=(tag,))

        self.tree.tag_configure('evenrow', background="#f0f8ff")
        self.tree.tag_configure('oddrow', background="#fef9e7")

    # --- Refresh / Reload function ---
    def load_equipments(self):
        """Reload equipment table (for external calls e.g. after return)."""
        self.load_data()

    def update_buttons_loop(self):
        self.update_buttons()
        self.root.after(500, self.update_buttons_loop)

    def update_buttons(self):
        for btn in self.buttons.values():
            btn.destroy()
        self.buttons.clear()

        for eq_id in self.tree.get_children():
            bbox = self.tree.bbox(eq_id, column=4)
            if not bbox:
                continue
            x, y, width, height = bbox
            btn_width = 100
            btn_height = 30
            btn_x = x + (width - btn_width)//2
            btn_y = y + (height - btn_height)//2

            btn = HoverButton(self.tree, text="See More", bg="#2980b9", fg="white",
                              command=lambda eq_id=eq_id: self.open_url(eq_id))
            btn.place(x=btn_x, y=btn_y, width=btn_width, height=btn_height)
            self.buttons[eq_id] = btn

    # --- Image enlarge ---
    def on_tree_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "tree":
            return
        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return
        eq_id = int(row_id)
        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT image_path FROM equipments WHERE id=?", (eq_id,))
        data = cur.fetchone()
        con.close()
        if data and data[0] and os.path.exists(data[0]):
            self.show_large_image(data[0])

    def show_large_image(self, img_path):
        top = Toplevel(self.root)
        top.title("Image Preview")
        top.config(bg="black")

        img = Image.open(img_path)
        w, h = img.size
        max_size = 600
        scale = min(max_size/w, max_size/h, 1)
        img = img.resize((int(w*scale), int(h*scale)))
        photo = ImageTk.PhotoImage(img)

        label = Label(top, image=photo, bg="black")
        label.image = photo
        label.pack(padx=10, pady=10)

    # --- URL open ---
    def open_url(self, eq_id):
        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT url FROM equipments WHERE id=?", (eq_id,))
        data = cur.fetchone()
        con.close()
        if data and data[0]:
            webbrowser.open(data[0])
        else:
            messagebox.showinfo("Info", "No URL available for this equipment.")

    # --- Add/Edit/Delete ---
    def add_equipment_ui(self):
        self.add_win = Toplevel(self.root)
        self.add_win.title("Add Equipment")
        self.add_win.geometry("400x450")
        self.add_win.config(bg="#fef9e7")

        Label(self.add_win, text="Name:", bg="#fef9e7", font=("Helvetica", 12)).place(x=20, y=30)
        self.var_name = StringVar()
        Entry(self.add_win, textvariable=self.var_name, width=30, font=("Helvetica", 12)).place(x=120, y=30)

        Label(self.add_win, text="Description:", bg="#fef9e7", font=("Helvetica", 12)).place(x=20, y=70)
        self.var_desc = StringVar()
        Entry(self.add_win, textvariable=self.var_desc, width=30, font=("Helvetica", 12)).place(x=120, y=70)

        Label(self.add_win, text="Quantity:", bg="#fef9e7", font=("Helvetica", 12)).place(x=20, y=110)
        self.var_qty = StringVar(value="1")
        Entry(self.add_win, textvariable=self.var_qty, width=10, font=("Helvetica", 12)).place(x=120, y=110)

        Label(self.add_win, text="Image:", bg="#fef9e7", font=("Helvetica", 12)).place(x=20, y=150)
        self.var_image_path = StringVar()
        Entry(self.add_win, textvariable=self.var_image_path, width=25, state='readonly', font=("Helvetica", 12)).place(x=120, y=150)
        Button(self.add_win, text="Browse", command=self.browse_image, font=("Helvetica", 12), bg="#d35400", fg="white").place(x=300, y=145)

        Label(self.add_win, text="URL:", bg="#fef9e7", font=("Helvetica", 12)).place(x=20, y=190)
        self.var_url = StringVar()
        Entry(self.add_win, textvariable=self.var_url, width=30, font=("Helvetica", 12)).place(x=120, y=190)

        HoverButton(self.add_win, text="Add Equipment", bg="#27ae60", fg="white", font=("Helvetica", 14),
                    command=self.add_equipment).place(x=120, y=230)

    def browse_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg *.webp")])
        if file_path:
            self.var_image_path.set(file_path)

    def add_equipment(self):
        name = self.var_name.get().strip()
        desc = self.var_desc.get().strip()
        qty = self.var_qty.get().strip()
        img_path = self.var_image_path.get().strip()
        url = self.var_url.get().strip()

        if not name:
            messagebox.showerror("Error", "Equipment name required")
            return

        try:
            qty = int(qty)
        except:
            qty = 1

        saved_path = ""
        if img_path:
            ext = os.path.splitext(img_path)[1]
            saved_path = os.path.join(IMAGE_FOLDER, name.replace(" ", "_")+ext)
            shutil.copyfile(img_path, saved_path)

        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("INSERT INTO equipments(name, description, quantity, image_path, url) VALUES(?,?,?,?,?)",
                    (name, desc, qty, saved_path, url))
        con.commit()
        con.close()

        messagebox.showinfo("Success", "Equipment added successfully")
        self.add_win.destroy()
        self.load_data()

    def edit_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an equipment to edit")
            return
        eq_id = int(selected[0])
        self.edit_equipment_ui(eq_id)

    def edit_equipment_ui(self, eq_id):
        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT name, description, quantity, image_path, url FROM equipments WHERE id=?", (eq_id,))
        data = cur.fetchone()
        con.close()
        if not data:
            messagebox.showerror("Error", "Equipment not found")
            return
        name, desc, qty, img_path, url = data

        self.edit_win = Toplevel(self.root)
        self.edit_win.title("Edit Equipment")
        self.edit_win.geometry("400x450")
        self.edit_win.config(bg="#eaf2f8")

        Label(self.edit_win, text="Name:", bg="#eaf2f8", font=("Helvetica", 12)).place(x=20, y=30)
        self.var_edit_name = StringVar(value=name)
        Entry(self.edit_win, textvariable=self.var_edit_name, width=30, font=("Helvetica", 12)).place(x=120, y=30)

        Label(self.edit_win, text="Description:", bg="#eaf2f8", font=("Helvetica", 12)).place(x=20, y=70)
        self.var_edit_desc = StringVar(value=desc)
        Entry(self.edit_win, textvariable=self.var_edit_desc, width=30, font=("Helvetica", 12)).place(x=120, y=70)

        Label(self.edit_win, text="Quantity:", bg="#eaf2f8", font=("Helvetica", 12)).place(x=20, y=110)
        self.var_edit_qty = StringVar(value=str(qty))
        Entry(self.edit_win, textvariable=self.var_edit_qty, width=10, font=("Helvetica", 12)).place(x=120, y=110)

        Label(self.edit_win, text="Image:", bg="#eaf2f8", font=("Helvetica", 12)).place(x=20, y=150)
        self.var_edit_image_path = StringVar(value=img_path)
        Entry(self.edit_win, textvariable=self.var_edit_image_path, width=25, state='readonly', font=("Helvetica", 12)).place(x=120, y=150)
        Button(self.edit_win, text="Browse", command=self.browse_edit_image, font=("Helvetica", 12), bg="#d35400", fg="white").place(x=300, y=145)

        Label(self.edit_win, text="URL:", bg="#eaf2f8", font=("Helvetica", 12)).place(x=20, y=190)
        self.var_edit_url = StringVar(value=url)
        Entry(self.edit_win, textvariable=self.var_edit_url, width=30, font=("Helvetica", 12)).place(x=120, y=190)

        HoverButton(self.edit_win, text="Update", bg="#27ae60", fg="white", font=("Helvetica", 14),
                    command=lambda: self.update_equipment(eq_id)).place(x=120, y=230)

    def browse_edit_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg *.webp")])
        if file_path:
            self.var_edit_image_path.set(file_path)

    def update_equipment(self, eq_id):
        name = self.var_edit_name.get().strip()
        desc = self.var_edit_desc.get().strip()
        qty = self.var_edit_qty.get().strip()
        img_path = self.var_edit_image_path.get().strip()
        url = self.var_edit_url.get().strip()

        try:
            qty = int(qty)
        except:
            qty = 1

        saved_path = img_path
        if os.path.isfile(img_path) and not img_path.startswith(IMAGE_FOLDER):
            ext = os.path.splitext(img_path)[1]
            saved_path = os.path.join(IMAGE_FOLDER, name.replace(" ", "_")+ext)
            shutil.copyfile(img_path, saved_path)

        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("UPDATE equipments SET name=?, description=?, quantity=?, image_path=?, url=? WHERE id=?",
                    (name, desc, qty, saved_path, url, eq_id))
        con.commit()
        con.close()

        messagebox.showinfo("Success", "Equipment updated successfully")
        self.edit_win.destroy()
        self.load_data()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an equipment to delete")
            return
        eq_id = int(selected[0])
        if not messagebox.askyesno("Confirm", "Are you sure you want to delete this equipment?"):
            return
        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT image_path FROM equipments WHERE id=?", (eq_id,))
        img_path = cur.fetchone()
        if img_path and img_path[0] and os.path.exists(img_path[0]):
            os.remove(img_path[0])
        cur.execute("DELETE FROM equipments WHERE id=?", (eq_id,))
        con.commit()
        con.close()
        messagebox.showinfo("Deleted", "Equipment deleted successfully")
        self.load_data()

if __name__ == "__main__":
    root = Tk()
    app = EquipmentPage(root)
    root.mainloop()
