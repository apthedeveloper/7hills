
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
from controller.scanning_handler import start_scan
from utils.input_csv_handler.filter_csv import filter_csv
from utils.input_csv_handler.file_reader import read_csv

selected_assets = []  # Store selected node types
def upload_file():
    """Handles file upload."""
    file_path = filedialog.askopenfilename(filetypes=[("Excel and CSV files", "*.xlsx;*.xls;*.csv")])
    if file_path:
        file_entry.delete(0, tk.END)
        file_entry.insert(0, file_path)

def toggle_asset(asset):
    """Toggle selected node types."""
    if asset in selected_assets:
        selected_assets.remove(asset)
    else:
        selected_assets.append(asset)

def scan_now():
    """Starts scanning and generates reports."""
    file_path = file_entry.get().strip()
    if not file_path:
        messagebox.showwarning("Incomplete Form", "Please upload a file.")
        return
    
    if not selected_assets:
        messagebox.showwarning("No node Selected", "Please select at least one node type.")
        return

    try:
        # Read data and filter based on selected nodes
        df = read_csv(file_path)
        if df.empty:
            messagebox.showinfo("No Data", "Nothing is present inside csv/excel file.")
            return
        
        
        filtered_data = filter_csv(df, selected_assets)
        if not filtered_data:
            messagebox.showinfo("No Data", "Nothing matched with selected nodes")
            return
        
        print('staring scanning')
        start_scan(filtered_data)
        messagebox.showinfo("Success", "Scanning and report generation completed!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# GUI Setup
root = tk.Tk()
root.title("Nessus-Style Vulnerability Scanner")
root.geometry("600x500")
root.configure(bg="#f0f0f0")

file_label = tk.Label(root, text="Upload File (Excel/CSV):", font=("Arial", 12), bg="#f0f0f0")
file_label.pack(pady=5, anchor="w", padx=20)

file_frame = tk.Frame(root, bg="#f0f0f0")
file_frame.pack(pady=5, padx=20, fill="x")

file_entry = tk.Entry(file_frame, font=("Arial", 12), width=40)
file_entry.pack(side="left", fill="x", expand=True)
file_button = tk.Button(file_frame, text="Browse", font=("Arial", 10), command=upload_file)
file_button.pack(side="right")

asset_label = tk.Label(root, text="Select node Types:", font=("Arial", 12), bg="#f0f0f0")
asset_label.pack(pady=10, anchor="w", padx=20)

# Checkboxes for node types
assets = ["switch", "router", "laptop", "desktop", "AD", "firewall"]
checkbox_frame = tk.Frame(root, bg="#f0f0f0")
checkbox_frame.pack(pady=5, padx=20, anchor="w")

for asset in assets:
    cb = tk.Checkbutton(checkbox_frame, text=asset.capitalize(), font=("Arial", 11), bg="#f0f0f0", 
                        command=lambda a=asset: toggle_asset(a))
    cb.pack(anchor="w")

submit_button = tk.Button(root, text="Scan Now", font=("Arial", 14), bg="#4CAF50", fg="white", command=scan_now)
submit_button.pack(pady=20)

root.mainloop()
