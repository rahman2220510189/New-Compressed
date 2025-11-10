import sqlite3
from tkinter import *
from tkinter import ttk, messagebox

DB_NAME = "equipment.db"

class BorrowPage:
    def __init__(self, root):
        self.root = root
        self.root.title("Borrow Equipment")
        self.root.geometry("900x500")
        self.root.config(bg="#f0f8ff")

        # --- Equipment Selection Frame ---
        frame_top = Frame(self.root, bg="#f0f8ff")
        frame_top.pack(pady=10, fill=X, padx=10)

        Label(frame_top, text="Select Equipment:", bg="#f0f8ff", font=("Helvetica", 12)).grid(row=0, column=0, padx=5)
        self.equipment_var = StringVar()
        self.dropdown = ttk.Combobox(frame_top, textvariable=self.equipment_var, width=30, font=("Helvetica", 12))
        self.dropdown.grid(row=0, column=1, padx=5)
        self.dropdown.bind("<<ComboboxSelected>>", self.on_equipment_select)

        Label(frame_top, text="Borrower Name:", bg="#f0f8ff", font=("Helvetica", 12)).grid(row=0, column=2, padx=5)
        self.var_name = StringVar()
        Entry(frame_top, textvariable=self.var_name, width=20, font=("Helvetica", 12)).grid(row=0, column=3, padx=5)

        Label(frame_top, text="Quantity:", bg="#f0f8ff", font=("Helvetica", 12)).grid(row=0, column=4, padx=5)
        self.var_qty = StringVar(value="1")
        Entry(frame_top, textvariable=self.var_qty, width=10, font=("Helvetica", 12)).grid(row=0, column=5, padx=5)

        Button(frame_top, text="Borrow", bg="#27ae60", fg="white", font=("Helvetica", 12),
               command=self.borrow_item).grid(row=0, column=6, padx=10)

        # --- Equipment Treeview ---
        columns = ("ID", "Name", "Available Quantity", "Description")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=10)
        self.tree.pack(fill=BOTH, padx=10, pady=10)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor=CENTER)

        # --- Borrow History Treeview ---
        Label(self.root, text="Borrow History:", bg="#f0f8ff", font=("Helvetica", 14, "bold")).pack(pady=5)
        history_cols = ("Borrow ID", "Equipment", "Borrower", "Quantity", "Date")
        self.history_tree = ttk.Treeview(self.root, columns=history_cols, show="headings", height=6)
        self.history_tree.pack(fill=BOTH, padx=10, pady=5)

        for col in history_cols:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=150, anchor=CENTER)

        self.load_data()
        self.load_history()
        self.update_dropdown()

    def load_data(self):
        """Load current equipment data into main treeview"""
        for row in self.tree.get_children():
            self.tree.delete(row)

        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT id, name, quantity, description FROM equipments")
        rows = cur.fetchall()
        con.close()

        for eq_id, name, qty, desc in rows:
            self.tree.insert("", END, values=(eq_id, name, qty, desc))

    def update_dropdown(self):
        """Populate the dropdown with available equipment"""
        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT name FROM equipments WHERE quantity>0")
        rows = cur.fetchall()
        con.close()
        self.dropdown['values'] = [r[0] for r in rows]

    def on_equipment_select(self, event):
        """Auto-set max quantity when equipment selected"""
        eq_name = self.equipment_var.get()
        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT quantity FROM equipments WHERE name=?", (eq_name,))
        data = cur.fetchone()
        con.close()
        if data:
            self.var_qty.set("1")
            self.max_qty = data[0]
        else:
            self.max_qty = 0

    def borrow_item(self):
        eq_name = self.equipment_var.get()
        borrower = self.var_name.get().strip()
        try:
            qty = int(self.var_qty.get())
        except:
            messagebox.showerror("Error", "Enter a valid quantity")
            return

        if not eq_name:
            messagebox.showerror("Error", "Select equipment")
            return
        if not borrower:
            messagebox.showerror("Error", "Enter borrower name")
            return
        if qty <= 0:
            messagebox.showerror("Error", "Quantity must be > 0")
            return

        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("SELECT id, quantity FROM equipments WHERE name=?", (eq_name,))
        data = cur.fetchone()
        if not data:
            messagebox.showerror("Error", "Equipment not found")
            con.close()
            return
        eq_id, available_qty = data
        if qty > available_qty:
            messagebox.showerror("Error", f"Only {available_qty} available")
            con.close()
            return

        # Update equipment quantity
        cur.execute("UPDATE equipments SET quantity=quantity-? WHERE id=?", (qty, eq_id))
        # Create borrow_history table if not exists
        cur.execute("""
            CREATE TABLE IF NOT EXISTS borrow_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                equipment_id INTEGER,
                borrower_name TEXT,
                quantity INTEGER,
                borrow_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Insert borrow record
        cur.execute("INSERT INTO borrow_history (equipment_id, borrower_name, quantity) VALUES (?,?,?)",
                    (eq_id, borrower, qty))
        con.commit()
        con.close()

        messagebox.showinfo("Success", f"{qty} '{eq_name}' borrowed by {borrower}")

        self.load_data()
        self.load_history()
        self.update_dropdown()

    def load_history(self):
        """Load borrow history"""
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)

        con = sqlite3.connect(DB_NAME)
        cur = con.cursor()
        cur.execute("""
            SELECT b.id, e.name, b.borrower_name, b.quantity, b.borrow_date
            FROM borrow_history b
            JOIN equipments e ON b.equipment_id = e.id
            ORDER BY b.borrow_date DESC
        """)
        rows = cur.fetchall()
        con.close()

        for row in rows:
            self.history_tree.insert("", END, values=row)


if __name__ == "__main__":
    root = Tk()
    app = BorrowPage(root)
    root.mainloop()
