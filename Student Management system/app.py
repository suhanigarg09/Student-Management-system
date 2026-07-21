import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Management System")
        self.root.geometry("1300x750")
        self.root.minsize(1100, 650)
        self.root.configure(bg="#f8fafc")

        # --- DATABASE SETUP ---
        self.conn = sqlite3.connect("students.db")
        self.cursor = self.conn.cursor()
        self.create_table()

        # --- VARIABLES ---
        self.roll_no_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.gender_var = tk.StringVar()
        self.contact_var = tk.StringVar()
        self.dob_var = tk.StringVar()
        
        self.search_by_var = tk.StringVar()
        self.search_txt_var = tk.StringVar()

        # --- THEME & STYLES ---
        self.setup_styles()

        # --- LAYOUT COMPONENTS ---
        # 1. Title bar
        title_label = tk.Label(
            self.root,
            text="STUDENT MANAGEMENT SYSTEM",
            font=("Segoe UI", 24, "bold"),
            bg="#1e293b",
            fg="#f8fafc",
            pady=15
        )
        title_label.pack(side=tk.TOP, fill=tk.X)

        # Main Container holding Left (Manage) & Right (Details) frames
        main_container = tk.Frame(self.root, bg="#f8fafc")
        main_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Configure Grid layout weights for responsiveness
        main_container.columnconfigure(0, weight=1)  # Left column (Manage form)
        main_container.columnconfigure(1, weight=2)  # Right column (Table details)
        main_container.rowconfigure(0, weight=1)

        # 2. Left Frame: Manage Students
        self.create_manage_frame(main_container)

        # 3. Right Frame: Display Details & Search
        self.create_detail_frame(main_container)

        # Initial data load
        self.fetch_all_records()

    def create_table(self):
        """Creates the student database table if it doesn't already exist."""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    roll_no TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT,
                    gender TEXT,
                    contact TEXT,
                    dob TEXT,
                    address TEXT
                )
            """)
            self.conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to initialize database: {e}")

    def setup_styles(self):
        """Initializes custom ttk styles to give a modern, clean visual appearance."""
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Configure treeview styling
        self.style.configure(
            "Treeview",
            background="#ffffff",
            foreground="#1e293b",
            rowheight=28,
            fieldbackground="#ffffff",
            font=("Segoe UI", 10)
        )
        self.style.map(
            "Treeview",
            background=[("selected", "#3b82f6")],
            foreground=[("selected", "#ffffff")]
        )
        
        # Configure treeview headers
        self.style.configure(
            "Treeview.Heading",
            background="#e2e8f0",
            foreground="#0f172a",
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )
        
        # Custom button styles
        self.style.configure("FormLabel.TLabel", font=("Segoe UI", 11, "bold"), background="#ffffff", foreground="#334155")
        self.style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=6)

    def create_manage_frame(self, parent):
        """Builds the left frame containing entry fields for student details."""
        manage_frame = tk.LabelFrame(
            parent,
            text="Manage Students",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#1e293b",
            bd=2,
            relief=tk.GROOVE,
            padx=15,
            pady=15
        )
        manage_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Config Grid layout inside Manage Frame
        for i in range(7):
            manage_frame.rowconfigure(i, weight=1)
        manage_frame.columnconfigure(1, weight=1)

        # Fields definitions (Label and Entry)
        fields = [
            ("Roll No *", self.roll_no_var),
            ("Full Name *", self.name_var),
            ("Email", self.email_var),
            ("Gender", self.gender_var),
            ("Contact", self.contact_var),
            ("Date of Birth", self.dob_var)
        ]

        # Render Form Entries
        for index, (label_text, var) in enumerate(fields):
            lbl = ttk.Label(manage_frame, text=label_text, style="FormLabel.TLabel")
            lbl.grid(row=index, column=0, sticky="w", pady=6)

            if label_text == "Gender":
                # Use a Combobox for Gender selection
                combo = ttk.Combobox(
                    manage_frame,
                    textvariable=var,
                    values=["Male", "Female", "Other"],
                    state="readonly",
                    font=("Segoe UI", 10)
                )
                combo.grid(row=index, column=1, sticky="ew", padx=10, pady=6)
                combo.set("Male")
            else:
                entry = ttk.Entry(manage_frame, textvariable=var, font=("Segoe UI", 10))
                entry.grid(row=index, column=1, sticky="ew", padx=10, pady=6)
                if label_text == "Roll No *":
                    self.roll_no_entry = entry

        # Address Text Area (requires Scrollbar/Text widget instead of standard entry)
        lbl_addr = ttk.Label(manage_frame, text="Address", style="FormLabel.TLabel")
        lbl_addr.grid(row=6, column=0, sticky="nw", pady=6)
        
        self.txt_address = tk.Text(manage_frame, width=25, height=3, font=("Segoe UI", 10), bd=1, relief=tk.SOLID)
        self.txt_address.grid(row=6, column=1, sticky="nsew", padx=10, pady=6)

        # --- FORM BUTTONS FRAME ---
        btn_frame = tk.Frame(manage_frame, bg="#ffffff")
        btn_frame.grid(row=7, column=0, columnspan=2, pady=15, sticky="ew")
        
        # Grid layout for 4 buttons in a row
        for i in range(4):
            btn_frame.columnconfigure(i, weight=1)

        # Style colors configurations for modern look
        btn_configs = [
            ("Add", self.add_student, "#10b981", "#ffffff"),       # Emerald
            ("Update", self.update_student, "#3b82f6", "#ffffff"), # Blue
            ("Delete", self.delete_student, "#ef4444", "#ffffff"), # Red
            ("Clear", self.clear_fields, "#6b7280", "#ffffff")     # Gray
        ]

        for idx, (text, command, bg_col, fg_col) in enumerate(btn_configs):
            # Using standard TK Button to easily apply solid custom background/hover colors
            btn = tk.Button(
                btn_frame,
                text=text,
                command=command,
                bg=bg_col,
                fg=fg_col,
                activebackground=fg_col,
                activeforeground=bg_col,
                font=("Segoe UI", 10, "bold"),
                relief=tk.FLAT,
                bd=0,
                cursor="hand2",
                pady=6
            )
            btn.grid(row=0, column=idx, padx=4, sticky="ew")

    def create_detail_frame(self, parent):
        """Builds the right frame containing Search Controls and the Treeview Table."""
        detail_frame = tk.Frame(parent, bg="#ffffff", bd=2, relief=tk.GROOVE, padx=15, pady=15)
        detail_frame.grid(row=0, column=1, sticky="nsew")

        # Config Grid weights
        detail_frame.rowconfigure(1, weight=1)
        detail_frame.columnconfigure(0, weight=1)

        # --- SEARCH CONTROLS FRAME ---
        search_frame = tk.Frame(detail_frame, bg="#ffffff")
        search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))

        lbl_search = ttk.Label(search_frame, text="Search By:", font=("Segoe UI", 11, "bold"), background="#ffffff")
        lbl_search.pack(side=tk.LEFT, padx=(0, 10))

        combo_search = ttk.Combobox(
            search_frame,
            textvariable=self.search_by_var,
            values=["Roll No", "Name", "Contact"],
            state="readonly",
            width=12,
            font=("Segoe UI", 10)
        )
        combo_search.pack(side=tk.LEFT, padx=5)
        combo_search.set("Name")

        entry_search = ttk.Entry(search_frame, textvariable=self.search_txt_var, font=("Segoe UI", 10), width=20)
        entry_search.pack(side=tk.LEFT, padx=10)

        # Bind Enter key to search trigger
        entry_search.bind("<Return>", lambda e: self.search_data())

        btn_search = tk.Button(
            search_frame,
            text="Search",
            command=self.search_data,
            bg="#2563eb",
            fg="#ffffff",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4
        )
        btn_search.pack(side=tk.LEFT, padx=5)

        btn_show_all = tk.Button(
            search_frame,
            text="Show All",
            command=self.fetch_all_records,
            bg="#4b5563",
            fg="#ffffff",
            font=("Segoe UI", 9, "bold"),
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            padx=12,
            pady=4
        )
        btn_show_all.pack(side=tk.LEFT, padx=5)

        # --- TREEVIEW RECORDS TABLE ---
        table_container = tk.Frame(detail_frame, bg="#ffffff")
        table_container.grid(row=1, column=0, sticky="nsew")

        # Scrollbars
        scroll_y = ttk.Scrollbar(table_container, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(table_container, orient=tk.HORIZONTAL)

        # Columns
        columns = ("roll_no", "name", "email", "gender", "contact", "dob", "address")
        self.student_table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.student_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scroll_y.config(command=self.student_table.yview)
        scroll_x.config(command=self.student_table.xview)

        # Heading Names & Column Widths
        headers = {
            "roll_no": ("Roll No.", 80),
            "name": ("Full Name", 140),
            "email": ("Email", 160),
            "gender": ("Gender", 70),
            "contact": ("Contact", 100),
            "dob": ("D.O.B", 90),
            "address": ("Address", 180)
        }

        for col, (heading_text, width) in headers.items():
            self.student_table.heading(col, text=heading_text, anchor="w")
            self.student_table.column(col, width=width, minwidth=width, anchor="w")

        # Bind event to select a row
        self.student_table.bind("<<TreeviewSelect>>", self.get_selected_row)

    # --- CRUD OPERATIONS & FUNCTIONS ---

    def add_student(self):
        """Adds a student record to the SQLite database."""
        roll = self.roll_no_var.get().strip()
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        gender = self.gender_var.get()
        contact = self.contact_var.get().strip()
        dob = self.dob_var.get().strip()
        address = self.txt_address.get("1.0", tk.END).strip()

        # Validation Checks
        if not roll or not name:
            messagebox.showerror("Error", "Roll No. and Name are required fields!")
            return

        try:
            self.cursor.execute(
                "INSERT INTO students VALUES (?, ?, ?, ?, ?, ?, ?)",
                (roll, name, email, gender, contact, dob, address)
            )
            self.conn.commit()
            self.fetch_all_records()
            self.clear_fields()
            messagebox.showinfo("Success", "Student record successfully added.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"A student with Roll No '{roll}' already exists.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Operation failed: {e}")

    def fetch_all_records(self):
        """Loads all student records from the database and inserts them into Treeview."""
        try:
            self.cursor.execute("SELECT * FROM students")
            rows = self.cursor.fetchall()
            self.populate_table(rows)
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Could not load records: {e}")

    def populate_table(self, rows):
        """Helper to clear Treeview and fill with new list of rows."""
        self.student_table.delete(*self.student_table.get_children())
        for row in rows:
            self.student_table.insert("", tk.END, values=row)

    def get_selected_row(self, event):
        """Fills entry fields with selected Treeview item's details."""
        selected_item = self.student_table.selection()
        if not selected_item:
            return
        
        # Get content of selected row
        row = self.student_table.item(selected_item[0], "values")
        if not row:
            return

        # Populate Entry boxes
        self.roll_no_var.set(row[0])
        self.name_var.set(row[1])
        self.email_var.set(row[2])
        self.gender_var.set(row[3])
        self.contact_var.set(row[4])
        self.dob_var.set(row[5])
        
        self.txt_address.delete("1.0", tk.END)
        self.txt_address.insert(tk.END, row[6])

        # Lock Roll No entry for modification since it's the primary key
        self.roll_no_entry.config(state="disabled")

    def update_student(self):
        """Updates the selected student record."""
        roll = self.roll_no_var.get().strip()
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        gender = self.gender_var.get()
        contact = self.contact_var.get().strip()
        dob = self.dob_var.get().strip()
        address = self.txt_address.get("1.0", tk.END).strip()

        if not roll:
            messagebox.showerror("Error", "Please select a student record from the table to update.")
            return
        
        if not name:
            messagebox.showerror("Error", "Name field cannot be empty.")
            return

        # Confirmation box
        confirm = messagebox.askyesno("Confirm Update", f"Are you sure you want to update Roll No '{roll}'?")
        if not confirm:
            return

        try:
            self.cursor.execute(
                "UPDATE students SET name=?, email=?, gender=?, contact=?, dob=?, address=? WHERE roll_no=?",
                (name, email, gender, contact, dob, address, roll)
            )
            self.conn.commit()
            self.fetch_all_records()
            self.clear_fields()
            messagebox.showinfo("Success", "Student record successfully updated.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Update failed: {e}")

    def delete_student(self):
        """Deletes the selected student record from the database."""
        roll = self.roll_no_var.get().strip()

        if not roll:
            messagebox.showerror("Error", "Please select a student record from the table to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete student with Roll No '{roll}'?")
        if not confirm:
            return

        try:
            self.cursor.execute("DELETE FROM students WHERE roll_no=?", (roll,))
            self.conn.commit()
            self.fetch_all_records()
            self.clear_fields()
            messagebox.showinfo("Success", "Student record successfully deleted.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Deletion failed: {e}")

    def clear_fields(self):
        """Clears all input widgets on the left panel."""
        self.roll_no_var.set("")
        self.name_var.set("")
        self.email_var.set("")
        self.gender_var.set("Male")
        self.contact_var.set("")
        self.dob_var.set("")
        self.txt_address.delete("1.0", tk.END)
        
        # Unlock Roll No entry box so user can write a new roll no.
        self.roll_no_entry.config(state="normal")
        self.student_table.selection_remove(self.student_table.selection())

    def search_data(self):
        """Filters students in Treeview based on selected criteria and user query."""
        search_by = self.search_by_var.get()
        search_txt = self.search_txt_var.get().strip()

        if not search_txt:
            messagebox.showwarning("Warning", "Please enter a value to search.")
            return

        # Map display labels to DB columns
        column_mapping = {
            "Roll No": "roll_no",
            "Name": "name",
            "Contact": "contact"
        }
        
        db_col = column_mapping.get(search_by, "name")

        try:
            # Using LIKE for fuzzy searching
            self.cursor.execute(f"SELECT * FROM students WHERE {db_col} LIKE ?", (f"%{search_txt}%",))
            rows = self.cursor.fetchall()
            if len(rows) > 0:
                self.populate_table(rows)
            else:
                self.populate_table([])
                messagebox.showinfo("Search Results", "No matching records found.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Search operation failed: {e}")

    def __del__(self):
        """Destructor to cleanly close database connection."""
        try:
            self.conn.close()
        except:
            pass


if __name__ == "__main__":
    window = tk.Tk()
    app = StudentManagementSystem(window)
    window.mainloop()
