import tkinter as tk
from tkinter import filedialog, messagebox
from utils import read_csv
from scanner import scan_assets
from report_generator import generate_report

# Function to handle file upload
def upload_file():
    file_path = filedialog.askopenfilename(filetypes=[("Excel and CSV files", "*.xlsx;*.xls;*.csv")])
    if file_path:
        file_entry.delete(0, tk.END)
        file_entry.insert(0, file_path)

# Function to handle form submission
def scan_now():
    company_name = company_name_entry.get().strip()
    file_path = file_entry.get().strip()
    selected_assets = [asset for asset, var in asset_vars.items() if var.get() == 1]
    username = username_entry.get().strip()

    if not company_name:
        messagebox.showwarning("Incomplete Form", "Company Name is required.")
        return
    if not username:
        messagebox.showwarning("Incomplete Form", "Username is required.")
        return
    if not file_path:
        messagebox.showwarning("Incomplete Form", "Please upload a file.")
        return
    if not selected_assets:
        messagebox.showwarning("Incomplete Form", "Please select at least one asset.")
        return

    try:
        devices = read_csv(file_path, selected_assets)
        scan_results = scan_assets(devices)
        generate_report(scan_results, company_name)
        messagebox.showinfo("Success", "Scanning and report generation completed!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# Create main application window
root = tk.Tk()
root.title("Form Page")
root.geometry("600x500")
root.configure(bg="#f0f0f0")

# Username input
username_label = tk.Label(root, text="Username:", font=("Arial", 12), bg="#f0f0f0")
username_label.pack(pady=5, anchor="w", padx=20)
username_entry = tk.Entry(root, font=("Arial", 12))
username_entry.pack(pady=5, padx=20, fill="x")

# Company Name input
company_name_label = tk.Label(root, text="Company Name:", font=("Arial", 12), bg="#f0f0f0")
company_name_label.pack(pady=5, anchor="w", padx=20)
company_name_entry = tk.Entry(root, font=("Arial", 12))
company_name_entry.pack(pady=5, padx=20, fill="x")

# File upload field
file_label = tk.Label(root, text="Upload File (Excel/CSV):", font=("Arial", 12), bg="#f0f0f0")
file_label.pack(pady=5, anchor="w", padx=20)
file_frame = tk.Frame(root, bg="#f0f0f0")
file_frame.pack(pady=5, padx=20, fill="x")

file_entry = tk.Entry(file_frame, font=("Arial", 12), width=40)
file_entry.pack(side="left", fill="x", expand=True)
file_button = tk.Button(file_frame, text="Browse", font=("Arial", 10), command=upload_file)
file_button.pack(side="right")

# Checkboxes for assets
asset_label = tk.Label(root, text="Select Assets to Scan:", font=("Arial", 12), bg="#f0f0f0")
asset_label.pack(pady=10, anchor="w", padx=20)

assets = ["router", "server", "firewall", "l3 switches", "desktop", "laptop", "web app", "mobile app"]
asset_vars = {}
checkbox_frame = tk.Frame(root, bg="#f0f0f0")
checkbox_frame.pack(pady=5, padx=20, fill="x")

for asset in assets:
    var = tk.IntVar()
    asset_vars[asset] = var
    checkbox = tk.Checkbutton(checkbox_frame, text=asset, variable=var, font=("Arial", 12), bg="#f0f0f0")
    checkbox.pack(anchor="w")

# Submit button
submit_button = tk.Button(root, text="Submit", font=("Arial", 14), bg="#4CAF50", fg="white", command=scan_now)
submit_button.pack(pady=20)

# Run the application
root.mainloop()
