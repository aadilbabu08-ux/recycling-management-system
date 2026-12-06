import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
from datetime import date

DB_NAME = "recycling_management.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def create_tables():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS waste_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                waste_type TEXT NOT NULL,
                quantity REAL NOT NULL,
                unit TEXT NOT NULL,
                location TEXT NOT NULL,
                collection_date TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)
        if not conn.execute(
            "SELECT id FROM users WHERE username = ?", ("admin",)
        ).fetchone():
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                ("admin", hash_password("admin123"))
            )


def show_login():
    login = tk.Tk()
    login.title("Login - Recycling Management System")
    login.geometry("420x430")
    login.resizable(False, False)
    login.configure(bg="#edf4ef")

    tk.Label(login, text="♻", font=("Arial", 38, "bold"),
             bg="#176b45", fg="white", pady=10).pack(fill="x")
    tk.Label(login, text="Recycling Management System",
             font=("Arial", 16, "bold"), bg="#edf4ef", fg="#176b45").pack(pady=(18, 4))
    tk.Label(login, text="Please log in to continue",
             font=("Arial", 10), bg="#edf4ef", fg="#555555").pack(pady=(0, 18))

    form = tk.Frame(login, bg="#edf4ef")
    form.pack(fill="x", padx=45)

    tk.Label(form, text="Username", font=("Arial", 10, "bold"), bg="#edf4ef").pack(anchor="w")
    username_entry = ttk.Entry(form, font=("Arial", 12))
    username_entry.pack(fill="x", pady=(5, 14), ipady=4)

    tk.Label(form, text="Password", font=("Arial", 10, "bold"), bg="#edf4ef").pack(anchor="w")
    password_entry = ttk.Entry(form, show="*", font=("Arial", 12))
    password_entry.pack(fill="x", pady=(5, 8), ipady=4)

    show_password_var = tk.BooleanVar(value=False)

    def toggle_password():
        password_entry.configure(show="" if show_password_var.get() else "*")

    ttk.Checkbutton(form, text="Show password", variable=show_password_var,
                    command=toggle_password).pack(anchor="w", pady=(0, 14))

    def attempt_login(_event=None):
        username, password = username_entry.get().strip(), password_entry.get()
        if not username or not password:
            messagebox.showwarning("Missing Details", "Enter username and password.", parent=login)
            return
        try:
            with connect_db() as conn:
                user = conn.execute(
                    "SELECT id FROM users WHERE username=? AND password_hash=?",
                    (username, hash_password(password))
                ).fetchone()
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error), parent=login)
            return
        if user:
            login.destroy()
            show_dashboard(username)
        else:
            messagebox.showerror("Login Failed", "Incorrect username or password.", parent=login)
            password_entry.delete(0, tk.END)
            password_entry.focus_set()

    tk.Button(form, text="LOGIN", command=attempt_login,
              font=("Arial", 11, "bold"), bg="#176b45", fg="white",
              activebackground="#105536", activeforeground="white",
              relief="flat", cursor="hand2", pady=10).pack(fill="x", pady=(0, 12))
    tk.Label(login, text="Demo login: admin  |  Password: admin123",
             font=("Arial", 9), bg="#edf4ef", fg="#555555").pack(pady=8)

    password_entry.bind("<Return>", attempt_login)
    username_entry.bind("<Return>", lambda _event: password_entry.focus_set())
    username_entry.focus_set()
    login.mainloop()


def show_dashboard(username):
    root = tk.Tk()
    root.title("Recycling Management System")
    root.geometry("1050x650")
    root.minsize(900, 580)
    root.configure(bg="#f2f6f3")

    waste_type_var = tk.StringVar(value="Plastic")
    quantity_var = tk.StringVar()
    unit_var = tk.StringVar(value="kg")
    location_var = tk.StringVar()
    date_var = tk.StringVar(value=str(date.today()))
    status_var = tk.StringVar(value="Collected")
    search_var = tk.StringVar()
    selected_id_var = tk.StringVar()
    summary_var = tk.StringVar(value="Loading summary...")

    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("Treeview", rowheight=28, font=("Arial", 10))
    style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
    style.configure("TButton", font=("Arial", 10), padding=6)

    header = tk.Frame(root, bg="#176b45", pady=12)
    header.pack(fill="x")
    tk.Label(header, text="RECYCLING MANAGEMENT SYSTEM",
             font=("Arial", 20, "bold"), bg="#176b45", fg="white").pack()
    tk.Label(header, text=f"Welcome, {username}", font=("Arial", 10),
             bg="#176b45", fg="white").pack(pady=(4, 0))

    def logout():
        if messagebox.askyesno("Logout", "Do you want to log out?", parent=root):
            root.destroy()
            show_login()

    ttk.Button(header, text="Logout", command=logout).pack(pady=(8, 0))

    form = ttk.LabelFrame(root, text="Waste Record Details", padding=12)
    form.pack(fill="x", padx=16, pady=12)
    labels = ["Waste Type", "Quantity", "Unit", "Collection Location",
              "Collection Date (YYYY-MM-DD)", "Status"]
    for col, text in enumerate(labels):
        ttk.Label(form, text=text).grid(row=0, column=col, sticky="w", padx=5, pady=5)

    ttk.Combobox(form, textvariable=waste_type_var,
                 values=("Plastic", "Paper", "Glass", "Metal", "E-waste", "Organic", "Other"),
                 state="readonly", width=16).grid(row=1, column=0, sticky="ew", padx=5)
    ttk.Entry(form, textvariable=quantity_var, width=12).grid(row=1, column=1, sticky="ew", padx=5)
    ttk.Combobox(form, textvariable=unit_var, values=("kg", "g", "items", "bags"),
                 state="readonly", width=8).grid(row=1, column=2, sticky="ew", padx=5)
    ttk.Entry(form, textvariable=location_var, width=18).grid(row=1, column=3, sticky="ew", padx=5)
    ttk.Entry(form, textvariable=date_var, width=17).grid(row=1, column=4, sticky="ew", padx=5)
    ttk.Combobox(form, textvariable=status_var, values=("Collected", "Pending", "Recycled"),
                 state="readonly", width=12).grid(row=1, column=5, sticky="ew", padx=5)

    table_frame = ttk.LabelFrame(root, text="Saved Waste Records (select a row to edit)", padding=8)
    table_frame.pack(fill="both", expand=True, padx=16, pady=8)
    columns = ("ID", "Waste Type", "Quantity", "Unit", "Location", "Date", "Status")
    records_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
    for column in columns:
        records_tree.heading(column, text=column)
        records_tree.column(column, width=110, anchor="center")
    records_tree.column("ID", width=55)
    records_tree.column("Location", width=180)
    records_tree.pack(side="left", fill="both", expand=True)
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=records_tree.yview)
    scrollbar.pack(side="right", fill="y")
    records_tree.configure(yscrollcommand=scrollbar.set)

    def clear_inputs():
        waste_type_var.set("Plastic")
        quantity_var.set("")
        unit_var.set("kg")
        location_var.set("")
        date_var.set(str(date.today()))
        status_var.set("Collected")
        selected_id_var.set("")
        records_tree.selection_remove(records_tree.selection())

    def get_form_data():
        waste_type, location, collection_date, status = (
            waste_type_var.get().strip(), location_var.get().strip(),
            date_var.get().strip(), status_var.get().strip()
        )
        if not all((waste_type, location, collection_date, status)):
            raise ValueError("Please fill in all fields.")
        try:
            quantity = float(quantity_var.get())
            if quantity <= 0:
                raise ValueError
        except ValueError:
            raise ValueError("Quantity must be a number greater than 0.")
        return (waste_type, quantity, unit_var.get(), location, collection_date, status)

    def update_summary():
        with connect_db() as conn:
            count, total = conn.execute(
                "SELECT COUNT(*), COALESCE(SUM(quantity), 0) FROM waste_records"
            ).fetchone()
            collected = conn.execute(
                "SELECT COUNT(*) FROM waste_records WHERE status='Collected'"
            ).fetchone()[0]
        summary_var.set(f"Total records: {count}     Total quantity: {total:g}     Collected records: {collected}")

    def refresh_records():
        for item in records_tree.get_children():
            records_tree.delete(item)
        search = search_var.get().strip().lower()
        with connect_db() as conn:
            rows = conn.execute(
                "SELECT id, waste_type, quantity, unit, location, collection_date, status "
                "FROM waste_records ORDER BY id DESC"
            ).fetchall()
        for row in rows:
            if search in f"{row[0]} {row[1]} {row[4]} {row[6]}".lower():
                records_tree.insert("", tk.END, values=row)
        update_summary()

    def add_record():
        try:
            data = get_form_data()
            with connect_db() as conn:
                conn.execute(
                    "INSERT INTO waste_records "
                    "(waste_type, quantity, unit, location, collection_date, status) "
                    "VALUES (?, ?, ?, ?, ?, ?)", data
                )
            refresh_records()
            clear_inputs()
            messagebox.showinfo("Success", "Waste record added.", parent=root)
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Error", str(error), parent=root)

    def select_record(_event=None):
        selected = records_tree.selection()
        if not selected:
            return
        values = records_tree.item(selected[0], "values")
        selected_id_var.set(values[0])
        waste_type_var.set(values[1])
        quantity_var.set(values[2])
        unit_var.set(values[3])
        location_var.set(values[4])
        date_var.set(values[5])
        status_var.set(values[6])

    def update_record():
        if not selected_id_var.get():
            messagebox.showwarning("Select Record", "Select a row first.", parent=root)
            return
        try:
            data = get_form_data()
            with connect_db() as conn:
                conn.execute(
                    "UPDATE waste_records SET waste_type=?, quantity=?, unit=?, location=?, "
                    "collection_date=?, status=? WHERE id=?", (*data, selected_id_var.get())
                )
            refresh_records()
            clear_inputs()
            messagebox.showinfo("Success", "Record updated.", parent=root)
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Error", str(error), parent=root)

    def delete_record():
        if not selected_id_var.get():
            messagebox.showwarning("Select Record", "Select a row first.", parent=root)
            return
        if not messagebox.askyesno("Confirm Delete", "Delete this record?", parent=root):
            return
        with connect_db() as conn:
            conn.execute("DELETE FROM waste_records WHERE id=?", (selected_id_var.get(),))
        refresh_records()
        clear_inputs()

    buttons = ttk.Frame(root)
    buttons.pack(fill="x", padx=16, pady=(0, 6))
    ttk.Button(buttons, text="Add Record", command=add_record).pack(side="left", padx=4)
    ttk.Button(buttons, text="Update Selected", command=update_record).pack(side="left", padx=4)
    ttk.Button(buttons, text="Delete Selected", command=delete_record).pack(side="left", padx=4)
    ttk.Button(buttons, text="Clear Form", command=clear_inputs).pack(side="left", padx=4)
    ttk.Button(buttons, text="Refresh", command=refresh_records).pack(side="left", padx=4)

    search_frame = ttk.Frame(root)
    search_frame.pack(fill="x", padx=16, pady=(5, 4))
    ttk.Label(search_frame, text="Search by ID, type, location or status:").pack(side="left", padx=(0, 8))
    ttk.Entry(search_frame, textvariable=search_var, width=35).pack(side="left")
    search_var.trace_add("write", lambda *_: refresh_records())
    records_tree.bind("<<TreeviewSelect>>", select_record)

    tk.Label(root, textvariable=summary_var, font=("Arial", 10, "bold"),
             bg="#dcece2", fg="#174b32", pady=10).pack(fill="x", side="bottom")
    refresh_records()
    root.mainloop()


if __name__ == "__main__":
    create_tables()
    show_login()
