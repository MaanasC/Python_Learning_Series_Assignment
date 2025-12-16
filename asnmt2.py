import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import mysql.connector
from mysql.connector import Error
import csv
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',          
    'password': 'DBMSLAB#2526',  
    'database': 'asset_tracking_db'
}
# Database Setup
def initialize_database():
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        cursor.execute("CREATE DATABASE IF NOT EXISTS asset_tracking_db")
        cursor.execute("USE asset_tracking_db")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assets (
                asset_id INT AUTO_INCREMENT PRIMARY KEY,
                asset_name VARCHAR(100) NOT NULL,
                serial_number VARCHAR(50) UNIQUE NOT NULL,
                purchase_date DATE NOT NULL,
                location VARCHAR(100) NOT NULL,
                condition_status VARCHAR(20) NOT NULL,
                next_maintenance_date DATE NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_records (
                record_id INT AUTO_INCREMENT PRIMARY KEY,
                asset_id INT NOT NULL,
                service_date DATE NOT NULL,
                work_description TEXT NOT NULL,
                maintenance_cost DECIMAL(10, 2) NOT NULL,
                FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
            )
        """)
        
        cursor.execute("SELECT * FROM users WHERE username = 'admin'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin123')")
        
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialized successfully!")
        
    except Error as e:
        messagebox.showerror("Database Error", f"Error initializing database: {e}")

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        messagebox.showerror("Connection Error", f"Error connecting to database: {e}")
        return None

# Login
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Asset Tracking System - Login")
        self.root.geometry("400x250")
        self.root.resizable(False, False)
        self.center_window()
        # Title
        title = tk.Label(root, text="Asset Tracking System", font=("Arial", 18, "bold"))
        title.pack(pady=20)
        # Login frame
        frame = tk.Frame(root)
        frame.pack(pady=20)
        # Username
        tk.Label(frame, text="Username:", font=("Arial", 11)).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.username_entry = tk.Entry(frame, font=("Arial", 11), width=20)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)
        # Password
        tk.Label(frame, text="Password:", font=("Arial", 11)).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.password_entry = tk.Entry(frame, font=("Arial", 11), width=20, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)
        # Login button
        login_btn = tk.Button(root, text="Login", font=("Arial", 12, "bold"), 
                             bg="#4CAF50", fg="white", width=15, command=self.login)
        login_btn.pack(pady=10)
        # Default credentials hint
        hint = tk.Label(root, text="Default: admin / admin123", font=("Arial", 9), fg="gray")
        hint.pack()
        
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Please enter both username and password")
            return
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", 
                          (username, password))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if user:
                messagebox.showinfo("Success", "Login successful!")
                self.root.destroy()
                dashboard_root = tk.Tk()
                MainDashboard(dashboard_root)
                dashboard_root.mainloop()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password")

# Main Dashboard
class MainDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Asset Tracking System - Dashboard")
        self.root.geometry("700x500")
        # Title
        title = tk.Label(root, text="Main Dashboard", font=("Arial", 20, "bold"), bg="#2196F3", fg="white")
        title.pack(fill=tk.X, pady=10)
        # Summary frame
        summary_frame = tk.LabelFrame(root, text="Summary", font=("Arial", 12, "bold"), padx=20, pady=20)
        summary_frame.pack(padx=20, pady=20, fill=tk.X)
        
        self.total_assets_var = tk.StringVar()
        self.due_maintenance_var = tk.StringVar()
        
        self.total_assets_label = tk.Label(summary_frame, textvariable=self.total_assets_var, font=("Arial", 14))
        self.total_assets_label.grid(row=0, column=0, padx=30, pady=10)
        
        self.due_maintenance_label = tk.Label(summary_frame, textvariable=self.due_maintenance_var, 
                                             font=("Arial", 14), fg="red")
        self.due_maintenance_label.grid(row=0, column=1, padx=30, pady=10)
        self.update_summary()
        # Navigation buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="Manage Assets", font=("Arial", 12, "bold"), 
                 bg="#4CAF50", fg="white", width=20, height=2, 
                 command=self.open_asset_management).grid(row=0, column=0, padx=15, pady=10)
        
        tk.Button(btn_frame, text="Maintenance Records", font=("Arial", 12, "bold"), 
                 bg="#FF9800", fg="white", width=20, height=2, 
                 command=self.open_maintenance_records).grid(row=0, column=1, padx=15, pady=10)
        
        tk.Button(btn_frame, text="Reports", font=("Arial", 12, "bold"), 
                 bg="#2196F3", fg="white", width=20, height=2, 
                 command=self.open_reports).grid(row=1, column=0, padx=15, pady=10)
        
        tk.Button(btn_frame, text="Logout", font=("Arial", 12, "bold"), 
                 bg="#f44336", fg="white", width=20, height=2, 
                 command=self.logout).grid(row=1, column=1, padx=15, pady=10)
        
    def update_summary(self):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
        
            cursor.execute("SELECT COUNT(*) FROM assets")
            total = cursor.fetchone()[0]
            self.total_assets_var.set(f"Total Assets: {total}")
            today = datetime.now().date()
            cursor.execute("SELECT COUNT(*) FROM assets WHERE next_maintenance_date <= %s", (today,))
            due = cursor.fetchone()[0]
            self.due_maintenance_var.set(f"Assets Due for Maintenance: {due}")

            cursor.close()
            conn.close()
    
    def open_asset_management(self):
        AssetManagementWindow(tk.Toplevel(self.root), self)
    
    def open_maintenance_records(self):
        MaintenanceRecordsWindow(tk.Toplevel(self.root), None)
    
    def open_reports(self):
        ReportsWindow(tk.Toplevel(self.root))
    
    def logout(self):
        confirm_dialog = tk.Toplevel()
        confirm_dialog.withdraw()
        confirm_dialog.title("Logout")
        confirm_dialog.geometry("350x120")
        confirm_dialog.resizable(False, False)
        confirm_dialog.transient()
        
        confirm_dialog.update_idletasks()
        x = (confirm_dialog.winfo_screenwidth() // 2) - (175)
        y = (confirm_dialog.winfo_screenheight() // 2) - (60)
        confirm_dialog.geometry(f"350x120+{x}+{y}")
        
        tk.Label(confirm_dialog, text="Are you sure you want to logout?", 
                font=("Arial", 11)).pack(pady=20)
        
        result = {'confirmed': False}
        
        def on_yes():
            result['confirmed'] = True
            confirm_dialog.destroy()
        
        def on_no():
            result['confirmed'] = False
            confirm_dialog.destroy()
        
        btn_frame = tk.Frame(confirm_dialog)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Yes", command=on_yes, width=10, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="No", command=on_no, width=10, bg="#f44336", fg="white").pack(side=tk.LEFT, padx=10)
        
        confirm_dialog.deiconify()
        confirm_dialog.focus_force()
        confirm_dialog.wait_window()
        
        if result['confirmed']:
            self.root.destroy()
            login_root = tk.Tk()
            LoginWindow(login_root)
            login_root.mainloop()

# Asset Management
class AssetManagementWindow:
    def __init__(self, window, dashboard=None):
        self.window = window
        self.dashboard = dashboard
        self.window.title("Asset Management")
        self.window.geometry("1000x600")
        # Title
        title = tk.Label(window, text="Asset Management (CRUD)", font=("Arial", 16, "bold"), bg="#4CAF50", fg="white")
        title.pack(fill=tk.X)
        # Input frame
        input_frame = tk.LabelFrame(window, text="Asset Details", font=("Arial", 11, "bold"), padx=10, pady=10)
        input_frame.pack(padx=10, pady=10, fill=tk.X)
        # Form fields
        tk.Label(input_frame, text="Asset Name:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_entry = tk.Entry(input_frame, font=("Arial", 10), width=25)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Serial Number:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.serial_entry = tk.Entry(input_frame, font=("Arial", 10), width=25)
        self.serial_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(input_frame, text="Purchase Date (YYYY-MM-DD):", font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.purchase_entry = tk.Entry(input_frame, font=("Arial", 10), width=25)
        self.purchase_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Location:", font=("Arial", 10)).grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.location_entry = tk.Entry(input_frame, font=("Arial", 10), width=25)
        self.location_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(input_frame, text="Condition:", font=("Arial", 10)).grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.condition_var = tk.StringVar()
        self.condition_combo = ttk.Combobox(input_frame, textvariable=self.condition_var, 
                                           values=["Good", "Needs Repair", "Critical"], 
                                           font=("Arial", 10), width=23, state="readonly")
        self.condition_combo.grid(row=2, column=1, padx=5, pady=5)
        self.condition_combo.current(0)
        
        tk.Label(input_frame, text="Next Maintenance (YYYY-MM-DD):", font=("Arial", 10)).grid(row=2, column=2, padx=5, pady=5, sticky="e")
        self.maintenance_entry = tk.Entry(input_frame, font=("Arial", 10), width=25)
        self.maintenance_entry.grid(row=2, column=3, padx=5, pady=5)
        # Buttons
        btn_frame = tk.Frame(window)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Add Asset", font=("Arial", 10, "bold"), bg="#4CAF50", fg="white", 
                 width=12, command=self.add_asset).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Update Asset", font=("Arial", 10, "bold"), bg="#FF9800", fg="white", 
                 width=12, command=self.update_asset).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Delete Asset", font=("Arial", 10, "bold"), bg="#f44336", fg="white", 
                 width=12, command=self.delete_asset).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Clear Fields", font=("Arial", 10), bg="#9E9E9E", fg="white", 
                 width=12, command=self.clear_fields).grid(row=0, column=3, padx=5)
        # Search frame
        search_frame = tk.Frame(window)
        search_frame.pack(pady=5)
        
        tk.Label(search_frame, text="Search Asset:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Search", font=("Arial", 10), bg="#2196F3", fg="white", 
                 command=self.search_asset).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Show All", font=("Arial", 10), bg="#2196F3", fg="white", 
                 command=self.load_assets).pack(side=tk.LEFT, padx=5)
        # Treeview for displaying assets
        tree_frame = tk.Frame(window)
        tree_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Serial", "Purchase", "Location", "Condition", "Next Maintenance"), 
                                show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)
        # Column headings
        self.tree.heading("ID", text="Asset ID")
        self.tree.heading("Name", text="Asset Name")
        self.tree.heading("Serial", text="Serial Number")
        self.tree.heading("Purchase", text="Purchase Date")
        self.tree.heading("Location", text="Location")
        self.tree.heading("Condition", text="Condition")
        self.tree.heading("Next Maintenance", text="Next Maintenance")
        # Column widths
        self.tree.column("ID", width=60)
        self.tree.column("Name", width=150)
        self.tree.column("Serial", width=120)
        self.tree.column("Purchase", width=100)
        self.tree.column("Location", width=120)
        self.tree.column("Condition", width=100)
        self.tree.column("Next Maintenance", width=120)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        
        self.load_assets()
        
        self.selected_id = None
    
    def load_assets(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM assets ORDER BY asset_id")
            rows = cursor.fetchall()
            
            for row in rows:
                self.tree.insert("", tk.END, values=row)
            
            cursor.close()
            conn.close()
    
    def add_asset(self):
        # Validate inputs
        if not all([self.name_entry.get(), self.serial_entry.get(), self.purchase_entry.get(),
                   self.location_entry.get(), self.maintenance_entry.get()]):
            messagebox.showwarning("Input Error", "All fields are required!")
            return
        
        try:
            # Validate date formats
            datetime.strptime(self.purchase_entry.get(), "%Y-%m-%d")
            datetime.strptime(self.maintenance_entry.get(), "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Date Error", "Invalid date format! Use YYYY-MM-DD")
            return
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO assets (asset_name, serial_number, purchase_date, location, 
                                      condition_status, next_maintenance_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (self.name_entry.get(), self.serial_entry.get(), self.purchase_entry.get(),
                     self.location_entry.get(), self.condition_var.get(), self.maintenance_entry.get()))
                
                conn.commit()
                cursor.close()
                conn.close()
                
                success_dialog = tk.Toplevel()
                success_dialog.withdraw()  
                success_dialog.title("Success")
                success_dialog.geometry("300x100")
                success_dialog.resizable(False, False)
                
                success_dialog.update_idletasks()
                x = (success_dialog.winfo_screenwidth() // 2) - (300 // 2)
                y = (success_dialog.winfo_screenheight() // 2) - (100 // 2)
                success_dialog.geometry(f"300x100+{x}+{y}")
                tk.Label(success_dialog, text="Asset added successfully!", font=("Arial", 11)).pack(pady=20)
                tk.Button(success_dialog, text="OK", command=success_dialog.destroy, width=10).pack()
                success_dialog.deiconify()  
                success_dialog.focus_force()
                
                self.clear_fields()
                self.load_assets()
                
                if self.dashboard:
                    self.dashboard.update_summary()
                
            except Error as e:
                messagebox.showerror("Database Error", f"Error adding asset: {e}")
    
    def update_asset(self):
        if not self.selected_id:
            messagebox.showwarning("Selection Error", "Please select an asset to update")
            return
        
        if not all([self.name_entry.get(), self.serial_entry.get(), self.purchase_entry.get(),
                   self.location_entry.get(), self.maintenance_entry.get()]):
            messagebox.showwarning("Input Error", "All fields are required!")
            return
        
        try:
            datetime.strptime(self.purchase_entry.get(), "%Y-%m-%d")
            datetime.strptime(self.maintenance_entry.get(), "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Date Error", "Invalid date format! Use YYYY-MM-DD")
            return
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE assets 
                    SET asset_name = %s, serial_number = %s, purchase_date = %s, 
                        location = %s, condition_status = %s, next_maintenance_date = %s
                    WHERE asset_id = %s
                """, (self.name_entry.get(), self.serial_entry.get(), self.purchase_entry.get(),
                     self.location_entry.get(), self.condition_var.get(), 
                     self.maintenance_entry.get(), self.selected_id))
                
                conn.commit()
                cursor.close()
                conn.close()
                
                success_dialog = tk.Toplevel()
                success_dialog.withdraw()
                success_dialog.title("Success")
                success_dialog.geometry("300x100")
                success_dialog.resizable(False, False)
                success_dialog.transient()  
                
                success_dialog.update_idletasks()
                x = (success_dialog.winfo_screenwidth() // 2) - (150)
                y = (success_dialog.winfo_screenheight() // 2) - (50)
                success_dialog.geometry(f"300x100+{x}+{y}")
                
                tk.Label(success_dialog, text="Asset updated successfully!", font=("Arial", 11)).pack(pady=20)
                tk.Button(success_dialog, text="OK", command=success_dialog.destroy, width=10).pack()
                success_dialog.deiconify()
                success_dialog.focus_force()
                
                self.clear_fields()
                self.load_assets()
                self.clear_fields()
                self.load_assets()
                
            except Error as e:
                messagebox.showerror("Database Error", f"Error updating asset: {e}")
    
    def delete_asset(self):
        """Delete selected asset"""
        if not self.selected_id:
            messagebox.showwarning("Selection Error", "Please select an asset to delete")
            return
        
        confirm_dialog = tk.Toplevel()
        confirm_dialog.withdraw()
        confirm_dialog.title("Confirm Delete")
        confirm_dialog.geometry("350x120")
        confirm_dialog.resizable(False, False)
        confirm_dialog.transient()  

        confirm_dialog.update_idletasks()
        x = (confirm_dialog.winfo_screenwidth() // 2) - (175)
        y = (confirm_dialog.winfo_screenheight() // 2) - (60)
        confirm_dialog.geometry(f"350x120+{x}+{y}")
        
        tk.Label(confirm_dialog, text="Are you sure you want to delete this asset?", 
                font=("Arial", 11)).pack(pady=20)
        
        result = {'confirmed': False}
        
        def on_yes():
            result['confirmed'] = True
            confirm_dialog.destroy()
        
        def on_no():
            result['confirmed'] = False
            confirm_dialog.destroy()
        
        btn_frame = tk.Frame(confirm_dialog)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Yes", command=on_yes, width=10, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="No", command=on_no, width=10, bg="#f44336", fg="white").pack(side=tk.LEFT, padx=10)
        
        confirm_dialog.deiconify()
        confirm_dialog.focus_force()
        confirm_dialog.wait_window()  
        
        if result['confirmed']:
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor()
                deleted_id = self.selected_id
                
                cursor.execute("DELETE FROM assets WHERE asset_id = %s", (deleted_id,))
                conn.commit()
                
                cursor.execute("SELECT MAX(asset_id) FROM assets")
                max_id = cursor.fetchone()[0]
                
                if max_id is None:
                    cursor.execute("ALTER TABLE assets AUTO_INCREMENT = 1")
                elif deleted_id > max_id:
                    cursor.execute(f"ALTER TABLE assets AUTO_INCREMENT = {max_id + 1}")
                
                conn.commit()
                cursor.close()
                conn.close()
                
                success_dialog = tk.Toplevel()
                success_dialog.withdraw()
                success_dialog.title("Success")
                success_dialog.geometry("300x100")
                success_dialog.resizable(False, False)
                success_dialog.transient()
                success_dialog.update_idletasks()
                x = (success_dialog.winfo_screenwidth() // 2) - (150)
                y = (success_dialog.winfo_screenheight() // 2) - (50)
                success_dialog.geometry(f"300x100+{x}+{y}")
                tk.Label(success_dialog, text="Asset deleted successfully!", font=("Arial", 11)).pack(pady=20)
                tk.Button(success_dialog, text="OK", command=success_dialog.destroy, width=10).pack()
                success_dialog.deiconify()
                success_dialog.focus_force()
                
                self.clear_fields()
                self.load_assets()
                
                if self.dashboard:
                    self.dashboard.update_summary()
    
    def search_asset(self):
        search_term = self.search_entry.get().strip()
        
        if not search_term:
            messagebox.showwarning("Input Error", "Please enter a search term")
            return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM assets 
                WHERE asset_name LIKE %s OR serial_number LIKE %s
            """, (f"%{search_term}%", f"%{search_term}%"))
            rows = cursor.fetchall()
            
            for row in rows:
                self.tree.insert("", tk.END, values=row)
            
            cursor.close()
            conn.close()
            
            if not rows:
                messagebox.showinfo("No Results", "No assets found matching your search")
    
    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            self.selected_id = values[0]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[1])
            self.serial_entry.delete(0, tk.END)
            self.serial_entry.insert(0, values[2])
            self.purchase_entry.delete(0, tk.END)
            self.purchase_entry.insert(0, values[3])
            self.location_entry.delete(0, tk.END)
            self.location_entry.insert(0, values[4])
            self.condition_var.set(values[5])
            self.maintenance_entry.delete(0, tk.END)
            self.maintenance_entry.insert(0, values[6])
    
    def clear_fields(self):
        self.name_entry.delete(0, tk.END)
        self.serial_entry.delete(0, tk.END)
        self.purchase_entry.delete(0, tk.END)
        self.location_entry.delete(0, tk.END)
        self.maintenance_entry.delete(0, tk.END)
        self.condition_combo.current(0)
        self.selected_id = None

# Maintenance Records
class MaintenanceRecordsWindow:
    def __init__(self, window, dashboard=None):
        self.window = window
        self.dashboard = dashboard
        self.window.title("Maintenance Records")
        self.window.geometry("900x550")
        # Title
        title = tk.Label(window, text="Maintenance Records", font=("Arial", 16, "bold"), bg="#FF9800", fg="white")
        title.pack(fill=tk.X)
        # Input frame
        input_frame = tk.LabelFrame(window, text="Add Maintenance Record", font=("Arial", 11, "bold"), padx=10, pady=10)
        input_frame.pack(padx=10, pady=10, fill=tk.X)
        # Form fields
        tk.Label(input_frame, text="Select Asset:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.asset_var = tk.StringVar()
        self.asset_combo = ttk.Combobox(input_frame, textvariable=self.asset_var, 
                                       font=("Arial", 10), width=35, state="readonly")
        self.asset_combo.grid(row=0, column=1, padx=5, pady=5)
        self.load_assets_dropdown()
        
        tk.Label(input_frame, text="Service Date (YYYY-MM-DD):", font=("Arial", 10)).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.service_date_entry = tk.Entry(input_frame, font=("Arial", 10), width=37)
        self.service_date_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Work Description:", font=("Arial", 10)).grid(row=2, column=0, padx=5, pady=5, sticky="ne")
        self.description_text = tk.Text(input_frame, font=("Arial", 10), width=37, height=3)
        self.description_text.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Maintenance Cost:", font=("Arial", 10)).grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.cost_entry = tk.Entry(input_frame, font=("Arial", 10), width=37)
        self.cost_entry.grid(row=3, column=1, padx=5, pady=5)
        # Buttons
        btn_frame = tk.Frame(window)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Add Record", font=("Arial", 10, "bold"), bg="#4CAF50", fg="white", 
                 width=15, command=self.add_record).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Clear Fields", font=("Arial", 10), bg="#9E9E9E", fg="white", 
                 width=15, command=self.clear_fields).grid(row=0, column=1, padx=5)
        # Treeview for displaying records
        tree_frame = tk.Frame(window)
        tree_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Asset", "Service Date", "Description", "Cost"), 
                                show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)
        # Column headings
        self.tree.heading("ID", text="Record ID", anchor = 'w')
        self.tree.heading("Asset", text="Asset Name", anchor = 'w')
        self.tree.heading("Service Date", text="Service Date", anchor = 'w')
        self.tree.heading("Description", text="Work Description", anchor = 'w')
        self.tree.heading("Cost", text="Cost (₹)", anchor = 'w')
        # Column widths
        self.tree.column("ID", width=80)
        self.tree.column("Asset", width=200)
        self.tree.column("Service Date", width=120)
        self.tree.column("Description", width=300)
        self.tree.column("Cost", width=100)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.load_records()
    
    def load_assets_dropdown(self):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT asset_id, asset_name FROM assets ORDER BY asset_name")
            assets = cursor.fetchall()
            cursor.close()
            conn.close()
            
            self.asset_dict = {f"{a[0]} - {a[1]}": a[0] for a in assets}
            self.asset_combo['values'] = list(self.asset_dict.keys())
    
    def load_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT mr.record_id, a.asset_name, mr.service_date, 
                       mr.work_description, mr.maintenance_cost
                FROM maintenance_records mr
                JOIN assets a ON mr.asset_id = a.asset_id
                ORDER BY mr.service_date DESC
            """)
            rows = cursor.fetchall()
            
            for row in rows:
                self.tree.insert("", tk.END, values=row)
            
            cursor.close()
            conn.close()
    
    def add_record(self):
        if not self.asset_var.get():
            messagebox.showwarning("Input Error", "Please select an asset")
            return
        
        if not all([self.service_date_entry.get(), self.description_text.get("1.0", tk.END).strip(), 
                   self.cost_entry.get()]):
            messagebox.showwarning("Input Error", "All fields are required!")
            return
        
        try:
            datetime.strptime(self.service_date_entry.get(), "%Y-%m-%d")
            float(self.cost_entry.get())
        except ValueError:
            messagebox.showerror("Input Error", "Invalid date format or cost value!")
            return
        
        asset_id = self.asset_dict[self.asset_var.get()]
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO maintenance_records (asset_id, service_date, work_description, maintenance_cost)
                    VALUES (%s, %s, %s, %s)
                """, (asset_id, self.service_date_entry.get(), 
                     self.description_text.get("1.0", tk.END).strip(), self.cost_entry.get()))
                
                conn.commit()
                cursor.close()
                conn.close()
                
                success_dialog = tk.Toplevel()
                success_dialog.withdraw()
                success_dialog.title("Success")
                success_dialog.geometry("350x100")
                success_dialog.resizable(False, False)
                success_dialog.update_idletasks()
                x = (success_dialog.winfo_screenwidth() // 2) - (350 // 2)
                y = (success_dialog.winfo_screenheight() // 2) - (100 // 2)
                success_dialog.geometry(f"350x100+{x}+{y}")
                tk.Label(success_dialog, text="Maintenance record added successfully!", font=("Arial", 11)).pack(pady=20)
                tk.Button(success_dialog, text="OK", command=success_dialog.destroy, width=10).pack()
                success_dialog.deiconify()
                success_dialog.focus_force()
                
                self.clear_fields()
                self.load_records()
                
            except Error as e:
                messagebox.showerror("Database Error", f"Error adding record: {e}")
    
    def clear_fields(self):
        self.asset_combo.set("")
        self.service_date_entry.delete(0, tk.END)
        self.description_text.delete("1.0", tk.END)
        self.cost_entry.delete(0, tk.END)

# Reports
class ReportsWindow:
    def __init__(self, window):
        self.window = window
        self.window.title("Reports & Analytics")
        self.window.geometry("1000x650")
        # Title
        title = tk.Label(window, text="Reports & Analytics", font=("Arial", 16, "bold"), bg="#2196F3", fg="white")
        title.pack(fill=tk.X)
        # Filter frame
        filter_frame = tk.LabelFrame(window, text="Filters", font=("Arial", 11, "bold"), padx=10, pady=10)
        filter_frame.pack(padx=10, pady=10, fill=tk.X)
        
        tk.Label(filter_frame, text="Filter by Location:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        self.location_var = tk.StringVar()
        self.location_combo = ttk.Combobox(filter_frame, textvariable=self.location_var, 
                                          font=("Arial", 10), width=25, state="readonly")
        self.location_combo.grid(row=0, column=1, padx=5, pady=5)
        self.load_locations()
        
        tk.Label(filter_frame, text="Filter by Condition:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=5)
        self.condition_var = tk.StringVar()
        self.condition_combo = ttk.Combobox(filter_frame, textvariable=self.condition_var, 
                                           values=["All", "Good", "Needs Repair", "Critical"], 
                                           font=("Arial", 10), width=25, state="readonly")
        self.condition_combo.grid(row=0, column=3, padx=5, pady=5)
        self.condition_combo.current(0)
        # Buttons
        btn_frame = tk.Frame(window)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Show Overdue Assets", font=("Arial", 10, "bold"), bg="#f44336", fg="white", 
                 width=18, command=self.show_overdue).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Apply Filters", font=("Arial", 10, "bold"), bg="#2196F3", fg="white", 
                 width=18, command=self.apply_filters).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Show All Assets", font=("Arial", 10, "bold"), bg="#4CAF50", fg="white", 
                 width=18, command=self.show_all).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Export to CSV", font=("Arial", 10, "bold"), bg="#FF9800", fg="white", 
                 width=18, command=self.export_csv).grid(row=0, column=3, padx=5)
        # Treeview for displaying results
        tree_frame = tk.Frame(window)
        tree_frame.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Serial", "Location", "Condition", "Next Maintenance", "Status"), 
                                show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)
        # Column headings
        self.tree.heading("ID", text="Asset ID", anchor = 'w')
        self.tree.heading("Name", text="Asset Name", anchor = 'w')
        self.tree.heading("Serial", text="Serial Number", anchor = 'w')
        self.tree.heading("Location", text="Location", anchor = 'w')
        self.tree.heading("Condition", text="Condition", anchor = 'w')
        self.tree.heading("Next Maintenance", text="Next Maintenance", anchor = 'w')
        self.tree.heading("Status", text="Status", anchor = 'w')
        # Column widths
        self.tree.column("ID", width=60)
        self.tree.column("Name", width=150)
        self.tree.column("Serial", width=120)
        self.tree.column("Location", width=120)
        self.tree.column("Condition", width=100)
        self.tree.column("Next Maintenance", width=120)
        self.tree.column("Status", width=100)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        tk.Button(window, text="Show Asset Condition Chart", font=("Arial", 11, "bold"), 
                 bg="#9C27B0", fg="white", command=self.show_chart).pack(pady=10)
        
        self.show_all()
    
    def load_locations(self):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT location FROM assets ORDER BY location")
            locations = cursor.fetchall()
            cursor.close()
            conn.close()
            
            location_list = ["All"] + [loc[0] for loc in locations]
            self.location_combo['values'] = location_list
            self.location_combo.current(0)
    
    def show_all(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT asset_id, asset_name, serial_number, location, condition_status, next_maintenance_date FROM assets")
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            
            today = datetime.now().date()
            for row in rows:
                status = "Overdue" if datetime.strptime(str(row[5]), "%Y-%m-%d").date() <= today else "Upcoming"
                self.tree.insert("", tk.END, values=row + (status,), tags=(status,))
            
            self.tree.tag_configure("Overdue", foreground="red")
    
    def show_overdue(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            today = datetime.now().date()
            cursor.execute("""
                SELECT asset_id, asset_name, serial_number, location, condition_status, next_maintenance_date 
                FROM assets 
                WHERE next_maintenance_date <= %s
            """, (today,))
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            
            for row in rows:
                self.tree.insert("", tk.END, values=row + ("Overdue",), tags=("Overdue",))
            
            self.tree.tag_configure("Overdue", foreground="red")
            
            if not rows:
                messagebox.showinfo("No Results", "No overdue assets found!")
    
    def apply_filters(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        location = self.location_var.get()
        condition = self.condition_var.get()
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            
            query = "SELECT asset_id, asset_name, serial_number, location, condition_status, next_maintenance_date FROM assets WHERE 1=1"
            params = []
            
            if location != "All":
                query += " AND location = %s"
                params.append(location)
            
            if condition != "All":
                query += " AND condition_status = %s"
                params.append(condition)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            
            today = datetime.now().date()
            for row in rows:
                status = "Overdue" if datetime.strptime(str(row[5]), "%Y-%m-%d").date() <= today else "Upcoming"
                self.tree.insert("", tk.END, values=row + (status,), tags=(status,))
            
            self.tree.tag_configure("Overdue", foreground="red")
            
            if not rows:
                messagebox.showinfo("No Results", "No assets found matching the filters!")
    
    def export_csv(self):
        if not self.tree.get_children():
            messagebox.showwarning("No Data", "No data to export!")
            return
        
        try:
            from tkinter import filedialog
            default_filename = f"asset_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=default_filename,
                title="Save Asset Report As"
            )
            
            if not filepath:
                return
            
            with open(filepath, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Asset ID", "Asset Name", "Serial Number", "Location", 
                               "Condition", "Next Maintenance", "Status"])
                
                for item in self.tree.get_children():
                    values = self.tree.item(item)['values']
                    writer.writerow(values)
            
            messagebox.showinfo("Success", f"Data exported successfully!\n\nFile saved at:\n{filepath}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Error exporting data: {e}")
    
    def show_chart(self):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT condition_status, COUNT(*) FROM assets GROUP BY condition_status")
            data = cursor.fetchall()
            cursor.close()
            conn.close()
            
            if not data:
                messagebox.showinfo("No Data", "No asset data available for chart!")
                return
            
            chart_window = tk.Toplevel(self.window)
            chart_window.title("Asset Condition Distribution")
            chart_window.geometry("700x500")

            fig, ax = plt.subplots(figsize=(8, 5))
            
            conditions = [row[0] for row in data]
            counts = [row[1] for row in data]
            colors = ['#4CAF50', '#FF9800', '#f44336'][:len(conditions)]
            
            bars = ax.bar(conditions, counts, color=colors, edgecolor='black', linewidth=1.5)
            
            ax.set_xlabel('Condition', fontsize=12, fontweight='bold')
            ax.set_ylabel('Number of Assets', fontsize=12, fontweight='bold')
            ax.set_title('Asset Distribution by Condition', fontsize=14, fontweight='bold')
            ax.grid(axis='y', alpha=0.3)
            
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=10, fontweight='bold')
            
            canvas = FigureCanvasTkAgg(fig, master=chart_window)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Main Application
def main():
    initialize_database()
    
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()