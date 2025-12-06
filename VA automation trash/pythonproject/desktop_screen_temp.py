import tkinter as tk
from tkinter import messagebox

# Function to handle voice commands
def handle_voice_command():
    messagebox.showinfo("Voice Command", "Voice Command feature is under development!")

# Function to handle task automation
def handle_task_automation():
    messagebox.showinfo("Task Automation", "Task Automation feature is under development!")

# Function to open settings
def open_settings():
    messagebox.showinfo("Settings", "Settings feature is under development!")

# Create main application window
root = tk.Tk()
root.title("VA Automation Desktop Application")
root.geometry("600x400")
root.configure(bg="#f0f0f0")

# Create header
header_frame = tk.Frame(root, bg="#4CAF50", height=80)
header_frame.pack(fill="x")

header_label = tk.Label(header_frame, text="VA Automation Desktop Application", font=("Arial", 18, "bold"), bg="#4CAF50", fg="white")
header_label.pack(pady=20)

# Create welcome message
welcome_label = tk.Label(root, text="Welcome to your Virtual Assistant!", font=("Arial", 14), bg="#f0f0f0")
welcome_label.pack(pady=20)

# Create button frame
button_frame = tk.Frame(root, bg="#f0f0f0")
button_frame.pack(pady=20)

# Create buttons for functionalities
voice_command_button = tk.Button(button_frame, text="Voice Commands", font=("Arial", 12), command=handle_voice_command, width=20, bg="#2196F3", fg="white")
voice_command_button.grid(row=0, column=0, padx=10, pady=10)

task_automation_button = tk.Button(button_frame, text="Task Automation", font=("Arial", 12), command=handle_task_automation, width=20, bg="#FF9800", fg="white")
task_automation_button.grid(row=0, column=1, padx=10, pady=10)

settings_button = tk.Button(button_frame, text="Settings", font=("Arial", 12), command=open_settings, width=20, bg="#9C27B0", fg="white")
settings_button.grid(row=1, column=0, columnspan=2, pady=10)

# Footer
footer_label = tk.Label(root, text="© 2025 VA Automation Inc.", font=("Arial", 10), bg="#f0f0f0", fg="gray")
footer_label.pack(side="bottom", pady=10)

# Run the application
root.mainloop()
