# main.py - Entry point for the Sports Car Rental System
import tkinter as tk
from tkinter import messagebox
from database import Database
from gui import SportsCarRentalGUI

def main():
    """Main entry point for the application"""
    try:
        # Initialize database
        print("Initializing database...")
        db = Database('car_rental.db')
        print("Database initialized successfully!")
        
        # Create main window
        root = tk.Tk()
        
        # Set window icon (optional)
        try:
            root.iconbitmap('car_icon.ico')  # If you have an icon file
        except:
            pass
        
        # Create and run the application
        app = SportsCarRentalGUI(root, db)
        
        # Center the window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Start the application
        print("Starting Sports Car Rental System...")
        root.mainloop()
        
    except Exception as e:
        print(f"Error starting application: {e}")
        messagebox.showerror("Startup Error", 
                           f"Failed to start application:\n{str(e)}\n\n"
                           "Please check if all required files are present.")

if __name__ == "__main__":
    main()