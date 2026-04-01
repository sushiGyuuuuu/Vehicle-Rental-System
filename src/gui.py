# gui.py - Enhanced with Complete Customer Management
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import tkinter.font as tkFont
from datetime import datetime, timedelta
from database import Database
import re

class ModernButton(ttk.Button):
    """Custom styled button"""
    def __init__(self, parent, **kwargs):
        style = ttk.Style()
        style.configure('Modern.TButton', 
                       padding=10, 
                       font=('Helvetica', 10, 'bold'))
        kwargs['style'] = 'Modern.TButton'
        super().__init__(parent, **kwargs)

class SportsCarRentalGUI:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.current_user = None
        self.cars_data = []
        self.current_view = None
        self.tooltip = None
        
        # Configure main window
        self.root.title("Sports Car Rental System")
        self.root.geometry("1400x800")
        self.root.configure(bg='#1a1a1a')
        
        # Set theme
        self.setup_styles()
        
        # Create main container
        self.create_main_layout()
        
        # Load data
        self.refresh_data()
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_styles(self):
        """Configure custom styles"""
        style = ttk.Style()
        
        # Configure colors
        bg_color = '#1a1a1a'
        fg_color = '#ffffff'
        accent_color = '#ff4d00'
        secondary_color = '#2d2d2d'
        
        style.theme_use('clam')
        
        # Frame styles
        style.configure('Dark.TFrame', background=bg_color)
        style.configure('Secondary.TFrame', background=secondary_color)
        style.configure('Hover.TFrame', background='#3d3d3d')
        
        # Label styles
        style.configure('Title.TLabel', 
                       background=bg_color,
                       foreground=accent_color,
                       font=('Helvetica', 24, 'bold'))
        style.configure('Header.TLabel',
                       background=secondary_color,
                       foreground=fg_color,
                       font=('Helvetica', 12, 'bold'),
                       padding=10)
        style.configure('Normal.TLabel',
                       background=bg_color,
                       foreground=fg_color,
                       font=('Helvetica', 10))
        
        # Button styles
        style.configure('Accent.TButton',
                       background=accent_color,
                       foreground=fg_color,
                       borderwidth=0,
                       focusthickness=3,
                       focuscolor='none',
                       font=('Helvetica', 10, 'bold'),
                       padding=10)
        style.map('Accent.TButton',
                 background=[('active', '#ff6a33')])
        
        # Entry styles
        style.configure('Custom.TEntry',
                       fieldbackground=secondary_color,
                       foreground=fg_color,
                       borderwidth=2,
                       relief='solid')
        
        # Treeview styles
        style.configure('Custom.Treeview',
                       background=secondary_color,
                       foreground=fg_color,
                       fieldbackground=secondary_color,
                       rowheight=30,
                       font=('Helvetica', 10))
        style.configure('Custom.Treeview.Heading',
                       background='#3d3d3d',
                       foreground=fg_color,
                       font=('Helvetica', 11, 'bold'))
        style.map('Custom.Treeview',
                 background=[('selected', accent_color)])
    
    def create_main_layout(self):
        """Create main application layout"""
        # Header
        header_frame = ttk.Frame(self.root, style='Secondary.TFrame', height=80)
        header_frame.pack(side='top', fill='x')
        header_frame.pack_propagate(False)
        
        # Title
        title_label = ttk.Label(header_frame, 
                               text="⚡ SPORTS CAR RENTAL", 
                               style='Title.TLabel')
        title_label.pack(side='left', padx=20)
        
        # Stats bar
        stats_frame = ttk.Frame(header_frame, style='Secondary.TFrame')
        stats_frame.pack(side='right', padx=20)
        
        self.stats_labels = {}
        stats = ['Available: 0', 'Rented: 0', 'Customers: 0']
        for i, stat in enumerate(stats):
            lbl = ttk.Label(stats_frame, 
                           text=stat, 
                           style='Normal.TLabel',
                           font=('Helvetica', 10, 'bold'))
            lbl.pack(side='left', padx=10)
            self.stats_labels[stat.split(':')[0]] = lbl
        
        # Main content area
        main_container = ttk.Frame(self.root, style='Dark.TFrame')
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left panel - Navigation
        left_panel = ttk.Frame(main_container, width=200, style='Secondary.TFrame')
        left_panel.pack(side='left', fill='y')
        left_panel.pack_propagate(False)
        
        # Navigation buttons
        nav_buttons = [
            ("🚗 Available Cars", self.show_available_cars),
            ("📋 All Vehicles", self.show_all_cars),
            ("👤 Customers", self.show_customers),
            ("📊 Active Rentals", self.show_active_rentals),
            ("💳 Rent a Car", self.show_rent_car),
            ("📈 Statistics", self.show_statistics),
            ("➕ Add Car", self.show_add_car),
            ("🔄 Refresh", self.refresh_data),
            ("❌ Exit", self.on_closing)
        ]
        
        for text, command in nav_buttons:
            btn = ttk.Button(left_panel, 
                           text=text,
                           command=command,
                           style='Accent.TButton')
            btn.pack(fill='x', padx=10, pady=5, ipady=8)
        
        # Right panel - Content
        self.content_frame = ttk.Frame(main_container, style='Dark.TFrame')
        self.content_frame.pack(side='right', fill='both', expand=True, padx=(20, 0))
        
        # Initialize with available cars
        self.show_available_cars()
    
    def clear_content_frame(self):
        """Clear content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def create_table(self, columns, data, row_height=40, height=15):
        """Create a styled table"""
        container = ttk.Frame(self.content_frame, style='Dark.TFrame')
        container.pack(fill='both', expand=True)
        
        # Create treeview with scrollbar
        tree_frame = ttk.Frame(container, style='Dark.TFrame')
        tree_frame.pack(fill='both', expand=True)
        
        tree_scroll = ttk.Scrollbar(tree_frame)
        tree_scroll.pack(side='right', fill='y')
        
        tree = ttk.Treeview(tree_frame,
                          columns=columns,
                          show='headings',
                          height=height,
                          style='Custom.Treeview',
                          yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=tree.yview)
        tree.pack(fill='both', expand=True)
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center', minwidth=50)
        
        # Add data
        for row in data:
            tree.insert('', 'end', values=row)
        
        return tree, container
    
    def refresh_data(self):
        """Refresh all data"""
        # Update stats
        stats = self.db.get_rental_stats()
        if stats:
            self.stats_labels['Available'].config(
                text=f"Available: {stats['available_cars']}"
            )
            self.stats_labels['Rented'].config(
                text=f"Rented: {stats['active_rentals']}"
            )
            self.stats_labels['Customers'].config(
                text=f"Customers: {stats['total_customers']}"
            )
        
        # Refresh current view
        if self.current_view:
            self.current_view()
    
    def show_available_cars(self):
        """Show available cars with scrolling and enhanced features"""
        self.clear_content_frame()
        self.current_view = self.show_available_cars
        
        # Header with search
        header_frame = ttk.Frame(self.content_frame, style='Dark.TFrame')
        header_frame.pack(fill='x', pady=(0, 20))
        
        title = ttk.Label(header_frame,
                          text="🏎️ AVAILABLE SPORTS CARS",
                          style='Title.TLabel')
        title.pack(side='left')
        
        # Search frame
        search_frame = ttk.Frame(header_frame, style='Dark.TFrame')
        search_frame.pack(side='right')
        
        # Search entry
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame,
                                 textvariable=search_var,
                                 font=('Helvetica', 11),
                                 width=30)
        search_entry.pack(side='left', padx=(0, 10))
        search_entry.insert(0, "Search by make, model, or color...")
        
        def on_search_entry_click(event):
            if search_entry.get() == "Search by make, model, or color...":
                search_entry.delete(0, tk.END)
                search_entry.config(foreground='white')
        
        def on_search_focusout(event):
            if search_entry.get() == "":
                search_entry.insert(0, "Search by make, model, or color...")
                search_entry.config(foreground='grey')
        
        search_entry.bind('<FocusIn>', on_search_entry_click)
        search_entry.bind('<FocusOut>', on_search_focusout)
        search_entry.config(foreground='grey')
        
        # Filter button
        filter_btn = ttk.Button(search_frame,
                                text="🔍 Search",
                                command=lambda: self.filter_cars(search_var.get()),
                                style='Accent.TButton')
        filter_btn.pack(side='left')
        
        # Sort dropdown
        sort_var = tk.StringVar(value="Price: High to Low")
        sort_options = ["Price: High to Low", "Price: Low to High", 
                        "Year: New to Old", "Year: Old to New",
                        "Horsepower: High to Low", "Acceleration: Fast to Slow"]
        
        sort_combo = ttk.Combobox(search_frame,
                                  textvariable=sort_var,
                                  values=sort_options,
                                  state='readonly',
                                  width=20,
                                  font=('Helvetica', 10))
        sort_combo.pack(side='left', padx=(10, 0))
        
        def on_sort_change(*args):
            self.sort_cars(sort_var.get())
        
        sort_var.trace('w', on_sort_change)
        
        # Main container with scrollbar
        main_container = ttk.Frame(self.content_frame, style='Dark.TFrame')
        main_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, bg='#1a1a1a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        
        # Scrollable frame inside canvas
        self.scrollable_frame = ttk.Frame(canvas, style='Dark.TFrame')
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Create window in canvas
        canvas_window = canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # Configure canvas
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack everything
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.root.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Get available cars
        self.cars_data = self.db.get_available_cars()
        
        if not self.cars_data:
            no_cars = ttk.Label(self.scrollable_frame,
                                text="No cars available at the moment\nCheck back later!",
                                style='Normal.TLabel',
                                font=('Helvetica', 14))
            no_cars.pack(pady=100)
            return
        
        # Configure grid for car cards
        self.scrollable_frame.columnconfigure(0, weight=1)
        self.scrollable_frame.columnconfigure(1, weight=1)
        self.scrollable_frame.columnconfigure(2, weight=1)
        
        # Display cars in cards
        self.display_car_cards(self.cars_data)
        
        # Update canvas width when window resizes
        def configure_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        canvas.bind("<Configure>", configure_canvas)
    
    def display_car_cards(self, cars):
        """Display car cards in a grid"""
        # Clear existing cards
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Display cars in cards
        for idx, car in enumerate(cars):
            row = idx // 3
            col = idx % 3
            
            card = self.create_enhanced_car_card(car)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
    
    def create_enhanced_car_card(self, car):
        """Create an enhanced car display card"""
        card = ttk.Frame(self.scrollable_frame, style='Secondary.TFrame')
        card.configure(width=380, height=350)
        
        # Car image placeholder with brand logo
        image_frame = ttk.Frame(card, style='Secondary.TFrame', height=150)
        image_frame.pack(fill='x', pady=(10, 5))
        image_frame.pack_propagate(False)
        
        # Car brand logo
        brand_color = self.get_brand_color(car['make'])
        brand_label = ttk.Label(image_frame,
                              text=car['make'][0],
                              font=('Helvetica', 48, 'bold'),
                              foreground=brand_color,
                              background='#2d2d2d')
        brand_label.pack(expand=True)
        
        # Car name with tooltip
        name = f"{car['make']} {car['model']}"
        name_label = ttk.Label(card, 
                              text=name,
                              style='Header.TLabel',
                              font=('Helvetica', 16, 'bold'),
                              cursor='hand2')
        name_label.pack(fill='x', pady=(5, 2))
        
        # Add tooltip for full name
        self.create_tooltip(name_label, name)
        
        # Year and status badge
        info_frame = ttk.Frame(card, style='Secondary.TFrame')
        info_frame.pack(fill='x', padx=20, pady=5)
        
        year_label = ttk.Label(info_frame,
                              text=f"📅 {car['year']}",
                              style='Normal.TLabel')
        year_label.pack(side='left')
        
        # Status badge
        status_color = '#4CAF50' if car['status'] == 'Available' else '#FF5722'
        status_badge = tk.Frame(info_frame, bg=status_color, height=20, width=10)
        status_badge.pack(side='right', padx=(10, 0))
        status_badge.pack_propagate(False)
        
        status_label = ttk.Label(status_badge,
                               text=car['status'],
                               background=status_color,
                               foreground='white',
                               font=('Helvetica', 9, 'bold'),
                               padding=(5, 2))
        status_label.pack()
        
        # Performance specs
        specs_frame = ttk.Frame(card, style='Secondary.TFrame')
        specs_frame.pack(fill='x', padx=20, pady=10)
        
        specs = [
            (f"⚡ {car['horsepower']} HP", '#FF5722'),
            (f"🚀 {car['acceleration']}s 0-60", '#2196F3'),
            (f"🏁 {car['top_speed']} mph", '#4CAF50')
        ]
        
        for spec_text, color in specs:
            spec_label = ttk.Label(specs_frame,
                                 text=spec_text,
                                 style='Normal.TLabel',
                                 font=('Helvetica', 10, 'bold'),
                                 foreground=color)
            spec_label.pack(side='left', padx=(0, 15))
        
        # Color chip
        color_frame = ttk.Frame(card, style='Secondary.TFrame')
        color_frame.pack(fill='x', padx=20, pady=5)
        
        color_chip = tk.Frame(color_frame, 
                             bg=self.get_color_hex(car['color']),
                             height=15,
                             width=15)
        color_chip.pack(side='left')
        
        color_label = ttk.Label(color_frame,
                              text=car['color'],
                              style='Normal.TLabel')
        color_label.pack(side='left', padx=(10, 0))
        
        # Daily rate and action button
        action_frame = ttk.Frame(card, style='Secondary.TFrame')
        action_frame.pack(fill='x', padx=20, pady=(15, 10))
        
        # Price
        price_label = ttk.Label(action_frame,
                              text=f"₱{car['daily_rate']}/day",
                              style='Header.TLabel',
                              foreground='#4CAF50',
                              font=('Helvetica', 18, 'bold'))
        price_label.pack(side='left')
        
        # Quick rent button
        rent_btn = ttk.Button(action_frame,
                             text="RENT NOW",
                             command=lambda c=car: self.quick_rent(c),
                             style='Accent.TButton')
        rent_btn.pack(side='right')
        
        # Hover effects
        def on_enter(e):
            card.configure(style='Hover.TFrame')
        
        def on_leave(e):
            card.configure(style='Secondary.TFrame')
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        
        return card
    
    def get_brand_color(self, brand):
        """Get brand-specific color"""
        colors = {
            'Ferrari': '#FF2800',
            'Lamborghini': '#FFD700',
            'Porsche': '#CC0000',
            'McLaren': '#FF8700',
            'Aston Martin': '#005C5C',
            'Chevrolet': '#E60000',
            'Nissan': '#C30000',
            'Audi': '#BB0A30',
            'BMW': '#0066B1',
            'Mercedes': '#00A0A0'
        }
        return colors.get(brand, '#FFFFFF')
    
    def get_color_hex(self, color_name):
        """Convert color name to hex code"""
        colors = {
            'Red': '#FF0000',
            'Blue': '#0000FF',
            'Green': '#00FF00',
            'Black': '#000000',
            'White': '#FFFFFF',
            'Yellow': '#FFFF00',
            'Orange': '#FFA500',
            'Silver': '#C0C0C0',
            'Gray': '#808080',
            'Purple': '#800080',
            'Pink': '#FFC0CB',
            'Brown': '#A52A2A',
            'Rosso Corsa': '#D40000',
            'Arancio Borealis': '#FF4500',
            'Guards Red': '#CC0000',
            'Papaya Orange': '#FF7F50',
            'Quantum Silver': '#C0C0C0',
            'Torch Red': '#FF0800',
            'Pearl White': '#F8F8FF',
            'Daytona Gray': '#696969'
        }
        return colors.get(color_name, '#808080')
    
    def create_tooltip(self, widget, text):
        """Create a tooltip for a widget"""
        def show_tooltip(event):
            x = event.x_root + 25
            y = event.y_root + 25
            
            # Create toplevel window
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{x}+{y}")
            
            label = ttk.Label(self.tooltip, text=text, 
                             style='Normal.TLabel',
                             background='#333333',
                             foreground='white',
                             relief='solid',
                             borderwidth=1,
                             padding=5)
            label.pack()
        
        def hide_tooltip(event):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", hide_tooltip)
    
    def filter_cars(self, search_term):
        """Filter cars based on search term"""
        if not self.cars_data:
            return
        
        if search_term == "Search by make, model, or color..." or not search_term.strip():
            filtered_cars = self.cars_data
        else:
            search_term = search_term.lower()
            filtered_cars = [
                car for car in self.cars_data
                if (search_term in car['make'].lower() or 
                    search_term in car['model'].lower() or 
                    search_term in car['color'].lower())
            ]
        
        self.display_car_cards(filtered_cars)
    
    def sort_cars(self, sort_option):
        """Sort cars based on selected option"""
        if not self.cars_data:
            return
        
        sorted_cars = self.cars_data.copy()
        
        if sort_option == "Price: High to Low":
            sorted_cars.sort(key=lambda x: x['daily_rate'], reverse=True)
        elif sort_option == "Price: Low to High":
            sorted_cars.sort(key=lambda x: x['daily_rate'])
        elif sort_option == "Year: New to Old":
            sorted_cars.sort(key=lambda x: x['year'], reverse=True)
        elif sort_option == "Year: Old to New":
            sorted_cars.sort(key=lambda x: x['year'])
        elif sort_option == "Horsepower: High to Low":
            sorted_cars.sort(key=lambda x: x['horsepower'], reverse=True)
        elif sort_option == "Acceleration: Fast to Slow":
            sorted_cars.sort(key=lambda x: x['acceleration'])
        
        self.display_car_cards(sorted_cars)
    
    def quick_rent(self, car):
        """Quick rent functionality from car card"""
        self.create_quick_rent_popup(car)
    
    def create_quick_rent_popup(self, car):
        """Create a quick rental popup window"""
        popup = tk.Toplevel(self.root)
        popup.title(f"Rent {car['make']} {car['model']}")
        popup.geometry("500x500")
        popup.configure(bg='#1a1a1a')
        popup.resizable(False, False)
        
        # Center the popup
        popup.transient(self.root)
        popup.grab_set()
        
        # Header
        header = ttk.Label(popup,
                          text=f"🚗 {car['make']} {car['model']}",
                          style='Title.TLabel',
                          font=('Helvetica', 20))
        header.pack(pady=20)
        
        # Car details
        details_frame = ttk.Frame(popup, style='Dark.TFrame', padding=20)
        details_frame.pack(fill='x', padx=30)
        
        details = [
            f"Color: {car['color']}",
            f"Year: {car['year']}",
            f"Daily Rate: ₱{car['daily_rate']}",
            f"Horsepower: {car['horsepower']} HP",
            f"Acceleration: {car['acceleration']}s 0-60"
        ]
        
        for detail in details:
            detail_label = ttk.Label(details_frame,
                                   text=detail,
                                   style='Normal.TLabel',
                                   font=('Helvetica', 12))
            detail_label.pack(anchor='w', pady=5)
        
        # Rental form
        form_frame = ttk.Frame(popup, style='Dark.TFrame', padding=20)
        form_frame.pack(fill='x', padx=30)
        
        # Customer selection
        ttk.Label(form_frame,
                 text="Select Customer:",
                 style='Normal.TLabel').pack(anchor='w', pady=(10, 5))
        
        # Get all customers
        customers = self.db.get_all_customers()
        
        # Customer dropdown
        customer_var = tk.StringVar()
        if customers:
            customer_names = [f"{c['customer_id']}: {c['name']} ({c['membership_level']})" for c in customers]
            customer_var.set(customer_names[0] if customer_names else "")
        else:
            customer_names = ["No customers available"]
            customer_var.set(customer_names[0])
        
        customer_combo = ttk.Combobox(form_frame,
                                     textvariable=customer_var,
                                     values=customer_names,
                                     state='readonly',
                                     font=('Helvetica', 11),
                                     width=40)
        customer_combo.pack(fill='x', pady=(0, 15))
        
        # Add new customer button
        def add_new_customer_from_popup():
            self.create_customer_popup()
            popup.destroy()
        
        ttk.Button(form_frame,
                  text="➕ Add New Customer",
                  command=add_new_customer_from_popup,
                  style='Accent.TButton').pack(pady=(0, 15))
        
        # Rental days
        days_frame = ttk.Frame(form_frame, style='Dark.TFrame')
        days_frame.pack(anchor='w', pady=(0, 20))
        
        ttk.Label(days_frame,
                 text="Rental Days:",
                 style='Normal.TLabel').pack(side='left', padx=(0, 10))
        
        days_var = tk.IntVar(value=1)
        days_spin = ttk.Spinbox(days_frame,
                               from_=1,
                               to=30,
                               textvariable=days_var,
                               font=('Helvetica', 12),
                               width=5)
        days_spin.pack(side='left')
        
        # Calculate and display total
        def calculate_total():
            days = days_var.get()
            total = car['daily_rate'] * days
            
            # Get selected customer
            selected_customer = customer_var.get()
            if selected_customer and ":" in selected_customer:
                customer_id = int(selected_customer.split(":")[0])
                customer = self.db.get_customer_by_id(customer_id)
                if customer:
                    # Apply membership discount
                    if customer['membership_level'] == 'Premium':
                        total *= 0.9
                        discount_msg = " (10% Premium discount)"
                    elif customer['membership_level'] == 'VIP':
                        total *= 0.85
                        discount_msg = " (15% VIP discount)"
                    else:
                        discount_msg = ""
                    
                    total_label.config(text=f"Total: ₱{total:.2f}{discount_msg}")
                    return total, customer
        
            total_label.config(text=f"Total: ₱{total:.2f}")
            return total, None
        
        total_label = ttk.Label(form_frame,
                               text=f"Total: ₱{car['daily_rate']:.2f}",
                               style='Header.TLabel',
                               font=('Helvetica', 16, 'bold'),
                               foreground='#4CAF50')
        total_label.pack(anchor='w', pady=10)
        
        # Update total when days change
        days_var.trace('w', lambda *args: calculate_total())
        
        # Buttons
        button_frame = ttk.Frame(popup, style='Dark.TFrame', padding=20)
        button_frame.pack(fill='x', padx=30)
        
        def confirm_rental():
            # Get selected customer
            selected_customer = customer_var.get()
            if not selected_customer or ":" not in selected_customer:
                messagebox.showerror("Error", "Please select a customer")
                return
            
            try:
                customer_id = int(selected_customer.split(":")[0])
            except ValueError:
                messagebox.showerror("Error", "Invalid customer selection")
                return
            
            customer = self.db.get_customer_by_id(customer_id)
            if not customer:
                messagebox.showerror("Error", f"Customer ID {customer_id} not found")
                return
            
            # Double-check car availability
            current_car = self.db.get_car_by_id(car['car_id'])
            if not current_car or current_car['status'] != 'Available':
                messagebox.showerror("Error", "Sorry, this car is no longer available")
                popup.destroy()
                self.refresh_data()
                return
            
            days = days_var.get()
            total, _ = calculate_total()
            
            confirm_msg = (
                f"Confirm Rental:\n\n"
                f"Customer: {customer['name']}\n"
                f"Membership: {customer['membership_level']}\n"
                f"Car: {car['make']} {car['model']}\n"
                f"Days: {days}\n"
                f"Total: ₱{total:.2f}\n\n"
                f"Proceed?"
            )
            
            if messagebox.askyesno("Confirm Rental", confirm_msg):
                rental_id = self.db.create_rental(car['car_id'], customer_id, days, total)
                if rental_id > 0:
                    messagebox.showinfo("Success", f"Rental confirmed!\nRental ID: {rental_id}")
                    popup.destroy()
                    self.refresh_data()
                else:
                    messagebox.showerror("Error", "Failed to create rental. Please try again.")
        
        confirm_btn = ttk.Button(button_frame,
                               text="Confirm Rental",
                               command=confirm_rental,
                               style='Accent.TButton')
        confirm_btn.pack(side='left', padx=(0, 10))
        
        cancel_btn = ttk.Button(button_frame,
                              text="Cancel",
                              command=popup.destroy)
        cancel_btn.pack(side='left')
    
    def show_all_cars(self):
        """Show all cars in a table"""
        self.clear_content_frame()
        self.current_view = self.show_all_cars
        
        # Header
        header = ttk.Label(self.content_frame,
                          text="📋 ALL VEHICLES",
                          style='Title.TLabel')
        header.pack(pady=(0, 20))
        
        # Get all cars
        cars = self.db.get_all_cars()
        
        if not cars:
            no_cars = ttk.Label(self.content_frame,
                              text="No cars in database",
                              style='Normal.TLabel')
            no_cars.pack(pady=50)
            return
        
        # Prepare table data
        columns = ['ID', 'Make', 'Model', 'Year', 'Color', 'Daily Rate', 'Status']
        data = []
        for car in cars:
            status_color = "🟢" if car['status'] == 'Available' else "🔴" if car['status'] == 'Rented' else "🟡"
            data.append([
                car['car_id'],
                car['make'],
                car['model'],
                car['year'],
                car['color'],
                f"₱{car['daily_rate']}",
                f"{status_color} {car['status']}"
            ])
        
        self.create_table(columns, data)
    
    def show_customers(self):
        """Show all customers with management options"""
        self.clear_content_frame()
        self.current_view = self.show_customers
        
        # Header
        header_frame = ttk.Frame(self.content_frame, style='Dark.TFrame')
        header_frame.pack(fill='x', pady=(0, 20))
        
        title = ttk.Label(header_frame,
                          text="👥 CUSTOMER MANAGEMENT",
                          style='Title.TLabel')
        title.pack(side='left')
        
        # Search and filter frame
        search_frame = ttk.Frame(header_frame, style='Dark.TFrame')
        search_frame.pack(side='right')
        
        # Search entry
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame,
                                 textvariable=search_var,
                                 font=('Helvetica', 11),
                                 width=30)
        search_entry.pack(side='left', padx=(0, 10))
        search_entry.insert(0, "Search by name or email...")
        
        def on_search_entry_click(event):
            if search_entry.get() == "Search by name or email...":
                search_entry.delete(0, tk.END)
                search_entry.config(foreground='white')
        
        def on_search_focusout(event):
            if search_entry.get() == "":
                search_entry.insert(0, "Search by name or email...")
                search_entry.config(foreground='grey')
        
        search_entry.bind('<FocusIn>', on_search_entry_click)
        search_entry.bind('<FocusOut>', on_search_focusout)
        search_entry.config(foreground='grey')
        
        # Search button
        search_btn = ttk.Button(search_frame,
                                text="🔍 Search",
                                command=lambda: self.filter_customers(search_var.get()),
                                style='Accent.TButton')
        search_btn.pack(side='left')
        
        # Get all customers
        self.customers_data = self.db.get_all_customers()
        
        if not self.customers_data:
            # No customers message
            no_customers_frame = ttk.Frame(self.content_frame, style='Dark.TFrame')
            no_customers_frame.pack(pady=100)
            
            ttk.Label(no_customers_frame,
                     text="No customers found",
                     style='Normal.TLabel',
                     font=('Helvetica', 16)).pack(pady=20)
            
            ttk.Label(no_customers_frame,
                     text="Add your first customer to get started",
                     style='Normal.TLabel').pack(pady=10)
            
            ttk.Button(no_customers_frame,
                      text="➕ Add First Customer",
                      command=self.create_customer_popup,
                      style='Accent.TButton').pack(pady=20)
            return
        
        # Action buttons frame
        action_frame = ttk.Frame(self.content_frame, style='Dark.TFrame')
        action_frame.pack(fill='x', pady=(0, 20))
        
        # Add customer button
        ttk.Button(action_frame,
                  text="➕ Add New Customer",
                  command=self.create_customer_popup,
                  style='Accent.TButton').pack(side='left', padx=(0, 10))
        
        # Refresh button
        ttk.Button(action_frame,
                  text="🔄 Refresh",
                  command=self.refresh_data,
                  style='Accent.TButton').pack(side='left')
        
        # Prepare table data
        columns = ['ID', 'Name', 'Email', 'Phone', 'License', 'Membership', 'Join Date']
        self.prepare_customer_table(columns, self.customers_data)
    
    def prepare_customer_table(self, columns, customers):
        """Prepare and display customer table"""
        data = []
        for customer in customers:
            # Format membership with emoji
            membership = customer['membership_level']
            if membership == 'VIP':
                membership_emoji = "👑 VIP"
            elif membership == 'Premium':
                membership_emoji = "⭐ Premium"
            else:
                membership_emoji = "📋 Standard"
            
            # Format join date
            join_date = customer.get('created_at', 'N/A')
            if isinstance(join_date, str):
                join_date = join_date.split()[0]  # Take date part only
            
            data.append([
                customer['customer_id'],
                customer['name'],
                customer['email'],
                customer['phone'],
                customer['license_number'],
                membership_emoji,
                join_date
            ])
        
        # Create table
        tree, container = self.create_table(columns, data, height=20)
        
        # Add context menu for customer actions
        self.add_customer_context_menu(tree)
    
    def add_customer_context_menu(self, tree):
        """Add right-click context menu for customer actions"""
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.configure(bg='#2d2d2d', fg='white')
        
        context_menu.add_command(label="View Details", 
                                command=lambda: self.view_customer_details(tree))
        context_menu.add_command(label="Edit Customer", 
                                command=lambda: self.edit_customer(tree))
        context_menu.add_command(label="View Rental History", 
                                command=lambda: self.view_customer_rentals(tree))
        context_menu.add_command(label="Delete Customer", 
                                command=lambda: self.delete_customer(tree))
        
        def show_context_menu(event):
            # Select row under mouse
            row_id = tree.identify_row(event.y)
            if row_id:
                tree.selection_set(row_id)
                context_menu.post(event.x_root, event.y_root)
        
        tree.bind("<Button-3>", show_context_menu)
    
    def filter_customers(self, search_term):
        """Filter customers based on search term"""
        if not hasattr(self, 'customers_data'):
            return
        
        if search_term == "Search by name or email..." or not search_term.strip():
            filtered_customers = self.customers_data
        else:
            search_term = search_term.lower()
            filtered_customers = [
                customer for customer in self.customers_data
                if (search_term in customer['name'].lower() or 
                    search_term in customer['email'].lower() or 
                    search_term in customer['phone'].lower())
            ]
        
        # Recreate table with filtered data
        for widget in self.content_frame.winfo_children():
            if widget.winfo_class() == 'Frame':
                widget.destroy()
        
        if not filtered_customers:
            ttk.Label(self.content_frame,
                     text="No customers found matching your search",
                     style='Normal.TLabel',
                     font=('Helvetica', 14)).pack(pady=100)
            return
        
        columns = ['ID', 'Name', 'Email', 'Phone', 'License', 'Membership', 'Join Date']
        self.prepare_customer_table(columns, filtered_customers)
    
    def create_customer_popup(self, customer=None):
        """Create popup for adding/editing customers"""
        is_edit = customer is not None
        popup = tk.Toplevel(self.root)
        popup.title("Edit Customer" if is_edit else "Add New Customer")
        popup.geometry("500x550" if is_edit else "500x450")
        popup.configure(bg='#1a1a1a')
        popup.resizable(False, False)
        
        # Center the popup
        popup.transient(self.root)
        popup.grab_set()
        
        # Header
        header = ttk.Label(popup,
                          text="👤 EDIT CUSTOMER" if is_edit else "👤 ADD NEW CUSTOMER",
                          style='Title.TLabel',
                          font=('Helvetica', 18))
        header.pack(pady=20)
        
        # Form container
        form_frame = ttk.Frame(popup, style='Dark.TFrame', padding=20)
        form_frame.pack(fill='both', expand=True)
        
        # Form fields
        fields = [
            ("Name:", "name"),
            ("Email:", "email"),
            ("Phone:", "phone"),
            ("License Number:", "license")
        ]
        
        entries = {}
        
        for label_text, field_name in fields:
            row = ttk.Frame(form_frame, style='Dark.TFrame')
            row.pack(fill='x', pady=8)
            
            label = ttk.Label(row, 
                            text=label_text,
                            width=15,
                            style='Normal.TLabel',
                            font=('Helvetica', 11))
            label.pack(side='left', padx=(0, 15))
            
            entry = ttk.Entry(row, 
                            font=('Helvetica', 11),
                            width=30)
            entry.pack(side='left')
            entries[field_name] = entry
            
            # Pre-fill for edit
            if is_edit:
                if field_name == 'name':
                    entry.insert(0, customer['name'])
                elif field_name == 'email':
                    entry.insert(0, customer['email'])
                elif field_name == 'phone':
                    entry.insert(0, customer['phone'])
                elif field_name == 'license':
                    entry.insert(0, customer['license_number'])
        
        # Membership level
        row = ttk.Frame(form_frame, style='Dark.TFrame')
        row.pack(fill='x', pady=8)
        
        label = ttk.Label(row,
                         text="Membership:",
                         width=15,
                         style='Normal.TLabel',
                         font=('Helvetica', 11))
        label.pack(side='left', padx=(0, 15))
        
        membership_var = tk.StringVar(value=customer['membership_level'] if is_edit else 'Standard')
        membership_combo = ttk.Combobox(row,
                                      textvariable=membership_var,
                                      values=['Standard', 'Premium', 'VIP'],
                                      state='readonly',
                                      width=27,
                                      font=('Helvetica', 11))
        membership_combo.pack(side='left')
        entries['membership'] = membership_var
        
        # Additional info for edit mode
        if is_edit:
            # Customer ID display
            row = ttk.Frame(form_frame, style='Dark.TFrame')
            row.pack(fill='x', pady=8)
            
            ttk.Label(row,
                     text=f"Customer ID: {customer['customer_id']}",
                     style='Normal.TLabel',
                     font=('Helvetica', 11, 'bold'),
                     foreground='#ff4d00').pack()
            
            # Rental stats
            rental_history = self.db.get_rental_history(customer['customer_id'])
            total_rentals = len(rental_history)
            total_spent = sum(r['total_cost'] for r in rental_history if r['total_cost'])
            
            row = ttk.Frame(form_frame, style='Dark.TFrame')
            row.pack(fill='x', pady=8)
            
            ttk.Label(row,
                     text=f"Total Rentals: {total_rentals} | Total Spent: ₱{total_spent:.2f}",
                     style='Normal.TLabel',
                     font=('Helvetica', 11)).pack()
        
        # Submit button
        def submit_customer():
            name = entries['name'].get()
            email = entries['email'].get()
            phone = entries['phone'].get()
            license_num = entries['license'].get()
            membership = entries['membership'].get()
            
            # Validation
            if not all([name, email, phone, license_num]):
                messagebox.showerror("Error", "Please fill all fields", parent=popup)
                return
            
            # Validate email format
            email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,10}$'
            if not re.match(email_regex, email):
                messagebox.showerror("Error", "Please enter a valid email address", parent=popup)
                return
            
            if is_edit:
                # Update existing customer
                # Note: You would need to implement update_customer method in Database
                messagebox.showinfo("Info", "Update functionality would be implemented here", parent=popup)
                popup.destroy()
                self.refresh_data()
            else:
                # Check if email already exists
                existing = self.db.get_customer_by_email(email)
                if existing:
                    messagebox.showerror("Error", "Email already registered", parent=popup)
                    return
                
                # Add new customer
                customer_id = self.db.add_customer(name, email, phone, license_num, membership)
                
                if customer_id > 0:
                    messagebox.showinfo("Success", 
                                      f"Customer registered successfully!\nCustomer ID: {customer_id}",
                                      parent=popup)
                    popup.destroy()
                    self.refresh_data()
                else:
                    messagebox.showerror("Error", "Failed to register customer. Email or license may already exist.", parent=popup)
        
        submit_btn = ttk.Button(form_frame,
                              text="Update Customer" if is_edit else "Register Customer",
                              command=submit_customer,
                              style='Accent.TButton')
        submit_btn.pack(pady=20, ipadx=20)
        
        # Cancel button
        ttk.Button(form_frame,
                  text="Cancel",
                  command=popup.destroy).pack(pady=10)
    
    def view_customer_details(self, tree):
        """View detailed customer information"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a customer")
            return
        
        item = tree.item(selected[0])
        customer_id = item['values'][0]
        
        customer = self.db.get_customer_by_id(customer_id)
        if not customer:
            messagebox.showerror("Error", "Customer not found")
            return
        
        # Create details popup
        popup = tk.Toplevel(self.root)
        popup.title(f"Customer Details - {customer['name']}")
        popup.geometry("500x600")
        popup.configure(bg='#1a1a1a')
        popup.resizable(False, False)
        
        # Center the popup
        popup.transient(self.root)
        popup.grab_set()
        
        # Header
        header = ttk.Label(popup,
                          text=f"👤 {customer['name']}",
                          style='Title.TLabel',
                          font=('Helvetica', 20))
        header.pack(pady=20)
        
        # Details container
        details_frame = ttk.Frame(popup, style='Dark.TFrame', padding=20)
        details_frame.pack(fill='both', expand=True)
        
        # Customer info
        info_items = [
            ("Customer ID:", str(customer['customer_id'])),
            ("Email:", customer['email']),
            ("Phone:", customer['phone']),
            ("License:", customer['license_number']),
            ("Membership:", customer['membership_level']),
            ("Join Date:", customer.get('created_at', 'N/A'))
        ]
        
        for label, value in info_items:
            row = ttk.Frame(details_frame, style='Dark.TFrame')
            row.pack(fill='x', pady=8)
            
            ttk.Label(row,
                     text=label,
                     style='Normal.TLabel',
                     font=('Helvetica', 11, 'bold'),
                     width=15).pack(side='left', padx=(0, 10))
            
            ttk.Label(row,
                     text=value,
                     style='Normal.TLabel',
                     font=('Helvetica', 11)).pack(side='left')
        
        # Separator
        ttk.Separator(details_frame, orient='horizontal').pack(fill='x', pady=20)
        
        # Rental history
        ttk.Label(details_frame,
                 text="📊 Rental History",
                 style='Header.TLabel',
                 font=('Helvetica', 14)).pack(anchor='w', pady=(0, 10))
        
        rentals = self.db.get_rental_history(customer_id)
        
        if not rentals:
            ttk.Label(details_frame,
                     text="No rental history",
                     style='Normal.TLabel',
                     font=('Helvetica', 11)).pack(pady=10)
        else:
            # Create a text widget for rental history
            history_text = tk.Text(details_frame,
                                 bg='#2d2d2d',
                                 fg='white',
                                 font=('Helvetica', 10),
                                 height=8,
                                 wrap=tk.WORD,
                                 relief='flat')
            history_text.pack(fill='both', expand=True, pady=10)
            
            # Add rental history
            for rental in rentals[:10]:  # Show last 10 rentals
                car_name = f"{rental.get('make', '')} {rental.get('model', '')}"
                rental_date = rental.get('rental_date', 'N/A')
                if isinstance(rental_date, str):
                    rental_date = rental_date.split()[0]
                
                history_text.insert(tk.END, 
                                   f"• {car_name} - ₱{rental.get('total_cost', 0):.2f} - {rental_date}\n")
            
            history_text.config(state='disabled')
            
            # Show total stats
            total_rentals = len(rentals)
            total_spent = sum(r.get('total_cost', 0) for r in rentals)
            
            stats_frame = ttk.Frame(details_frame, style='Dark.TFrame')
            stats_frame.pack(fill='x', pady=10)
            
            ttk.Label(stats_frame,
                     text=f"Total Rentals: {total_rentals}",
                     style='Normal.TLabel',
                     font=('Helvetica', 11, 'bold')).pack(side='left', padx=(0, 20))
            
            ttk.Label(stats_frame,
                     text=f"Total Spent: ₱{total_spent:.2f}",
                     style='Normal.TLabel',
                     font=('Helvetica', 11, 'bold'),
                     foreground='#4CAF50').pack(side='left')
        
        # Close button
        ttk.Button(popup,
                  text="Close",
                  command=popup.destroy,
                  style='Accent.TButton').pack(pady=20)
    
    def edit_customer(self, tree):
        """Edit selected customer"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a customer")
            return
        
        item = tree.item(selected[0])
        customer_id = item['values'][0]
        
        customer = self.db.get_customer_by_id(customer_id)
        if not customer:
            messagebox.showerror("Error", "Customer not found")
            return
        
        self.create_customer_popup(customer)
    
    def view_customer_rentals(self, tree):
        """View rental history for selected customer"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a customer")
            return
        
        item = tree.item(selected[0])
        customer_id = item['values'][0]
        customer_name = item['values'][1]
        
        self.show_customer_rentals(customer_id, customer_name)
    
    def show_customer_rentals(self, customer_id, customer_name):
        """Show rental history for a specific customer"""
        self.clear_content_frame()
        self.current_view = lambda: self.show_customer_rentals(customer_id, customer_name)
        
        # Header
        header_frame = ttk.Frame(self.content_frame, style='Dark.TFrame')
        header_frame.pack(fill='x', pady=(0, 20))
        
        title = ttk.Label(header_frame,
                          text=f"📊 RENTAL HISTORY - {customer_name}",
                          style='Title.TLabel')
        title.pack(side='left')
        
        # Back button
        ttk.Button(header_frame,
                  text="← Back to Customers",
                  command=self.show_customers,
                  style='Accent.TButton').pack(side='right')
        
        # Get rental history
        rentals = self.db.get_rental_history(customer_id)
        
        if not rentals:
            ttk.Label(self.content_frame,
                     text=f"No rental history found for {customer_name}",
                     style='Normal.TLabel',
                     font=('Helvetica', 14)).pack(pady=100)
            return
        
        # Prepare table data
        columns = ['Rental ID', 'Car', 'Rental Date', 'Return Date', 'Status', 'Total Cost']
        data = []
        
        for rental in rentals:
            car_name = f"{rental.get('make', 'N/A')} {rental.get('model', 'N/A')}"
            rental_date = rental.get('rental_date', 'N/A')
            return_date = rental.get('return_date', 'N/A')
            status = rental.get('status', 'N/A')
            total_cost = rental.get('total_cost', 0)
            
            # Format dates
            if isinstance(rental_date, str):
                rental_date = rental_date.split()[0]
            if isinstance(return_date, str):
                return_date = return_date.split()[0]
            
            # Status emoji
            status_emoji = "🟢 Active" if status == 'Active' else "✅ Completed" if status == 'Completed' else f"❓ {status}"
            
            data.append([
                rental.get('rental_id', 'N/A'),
                car_name,
                rental_date,
                return_date,
                status_emoji,
                f"₱{total_cost:.2f}"
            ])
        
        # Create table
        tree, container = self.create_table(columns, data, height=15)
        
        # Summary frame
        summary_frame = ttk.Frame(self.content_frame, style='Secondary.TFrame', padding=20)
        summary_frame.pack(fill='x', pady=20)
        
        total_rentals = len(rentals)
        active_rentals = len([r for r in rentals if r.get('status') == 'Active'])
        total_spent = sum(r.get('total_cost', 0) for r in rentals)
        
        ttk.Label(summary_frame,
                 text=f"📈 Summary: {total_rentals} total rentals | {active_rentals} active | ₱{total_spent:.2f} total spent",
                 style='Normal.TLabel',
                 font=('Helvetica', 12, 'bold')).pack()
    
    def delete_customer(self, tree):
        """Delete selected customer"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a customer")
            return
        
        item = tree.item(selected[0])
        customer_id = item['values'][0]
        customer_name = item['values'][1]
        
        # Check if customer has active rentals
        rentals = self.db.get_rental_history(customer_id)
        active_rentals = [r for r in rentals if r.get('status') == 'Active']
        
        if active_rentals:
            messagebox.showerror("Error", 
                               f"Cannot delete customer {customer_name}.\n"
                               f"They have {len(active_rentals)} active rental(s).\n"
                               "Please return all rented cars first.")
            return
        
        # Confirm deletion
        if messagebox.askyesno("Confirm Deletion",
                              f"Are you sure you want to delete customer:\n\n"
                              f"Name: {customer_name}\n"
                              f"ID: {customer_id}\n\n"
                              f"This action cannot be undone."):
            # Note: You would need to implement delete_customer method in Database
            messagebox.showinfo("Info", "Delete functionality would be implemented here")
            # After deletion, refresh the customer list
            self.refresh_data()
    
    def show_rent_car(self):
        """Show rent car form"""
        self.clear_content_frame()
        self.current_view = self.show_rent_car
        
        # Header
        header = ttk.Label(self.content_frame,
                          text="💳 RENT A SPORTS CAR",
                          style='Title.TLabel')
        header.pack(pady=(0, 20))
        
        # Main container with two columns
        main_container = ttk.Frame(self.content_frame, style='Dark.TFrame')
        main_container.pack(fill='both', expand=True)
        
        # Left column - Available cars
        left_frame = ttk.LabelFrame(main_container,
                                   text="Available Cars",
                                   style='Secondary.TFrame',
                                   padding=20)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Get available cars
        cars = self.db.get_available_cars()
        
        # Car selection
        self.selected_car = tk.StringVar()
        
        if not cars:
            ttk.Label(left_frame,
                     text="No cars available for rent",
                     style='Normal.TLabel').pack(pady=50)
        else:
            for car in cars:
                car_text = f"{car['make']} {car['model']} ({car['year']}) - ₱{car['daily_rate']}/day"
                rb = ttk.Radiobutton(left_frame,
                                    text=car_text,
                                    variable=self.selected_car,
                                    value=car['car_id'],
                                    style='Normal.TLabel')
                rb.pack(anchor='w', pady=5)
        
        # Right column - Rental form
        right_frame = ttk.LabelFrame(main_container,
                                    text="Rental Details",
                                    style='Secondary.TFrame',
                                    padding=20)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # Customer selection
        ttk.Label(right_frame,
                 text="Select Customer:",
                 style='Normal.TLabel').pack(anchor='w', pady=(0, 5))
        
        # Get all customers
        customers = self.db.get_all_customers()
        
        # Customer dropdown
        self.customer_var = tk.StringVar()
        if customers:
            customer_names = [f"{c['customer_id']}: {c['name']} ({c['membership_level']})" for c in customers]
            self.customer_var.set(customer_names[0] if customer_names else "")
        else:
            customer_names = ["No customers available"]
            self.customer_var.set(customer_names[0])
        
        customer_combo = ttk.Combobox(right_frame,
                                     textvariable=self.customer_var,
                                     values=customer_names,
                                     state='readonly',
                                     font=('Helvetica', 11),
                                     width=40)
        customer_combo.pack(fill='x', pady=(0, 10))
        
        # Add new customer button
        ttk.Button(right_frame,
                  text="➕ Add New Customer",
                  command=self.create_customer_popup,
                  style='Accent.TButton').pack(pady=(0, 15))
        
        # Rental days
        ttk.Label(right_frame,
                 text="Rental Days:",
                 style='Normal.TLabel').pack(anchor='w', pady=(0, 5))
        
        self.days_var = tk.IntVar(value=1)
        days_spin = ttk.Spinbox(right_frame,
                               from_=1,
                               to=30,
                               textvariable=self.days_var,
                               font=('Helvetica', 11),
                               width=10)
        days_spin.pack(anchor='w', pady=(0, 15))
        
        # Calculate button
        ttk.Button(right_frame,
                  text="Calculate Total",
                  command=self.calculate_total,
                  style='Accent.TButton').pack(pady=(10, 20))
        
        # Total display
        self.total_label = ttk.Label(right_frame,
                                    text="Total: ₱0.00",
                                    style='Header.TLabel',
                                    font=('Helvetica', 18, 'bold'),
                                    foreground='#4CAF50')
        self.total_label.pack(pady=10)
        
        # Rent button
        self.rent_btn = ttk.Button(right_frame,
                                  text="Confirm Rental",
                                  command=self.confirm_rental,
                                  style='Accent.TButton',
                                  state='disabled')
        self.rent_btn.pack(pady=30, ipadx=20)
    
    def calculate_total(self):
        """Calculate rental total"""
        if not self.selected_car.get():
            messagebox.showwarning("Warning", "Please select a car")
            return
        
        # Get selected customer
        selected_customer = self.customer_var.get()
        if not selected_customer or ":" not in selected_customer:
            messagebox.showerror("Error", "Please select a customer")
            return
        
        try:
            customer_id = int(selected_customer.split(":")[0])
        except ValueError:
            messagebox.showerror("Error", "Invalid customer selection")
            return
        
        # Check if customer exists
        customer = self.db.get_customer_by_id(customer_id)
        if not customer:
            messagebox.showerror("Error", "Customer ID not found")
            return
        
        # Get car details
        car = self.db.get_car_by_id(int(self.selected_car.get()))
        if not car:
            messagebox.showerror("Error", "Car not found")
            return
        
        # Calculate total
        days = self.days_var.get()
        total = car['daily_rate'] * days
        
        # Apply membership discount
        if customer['membership_level'] == 'Premium':
            total *= 0.9
            discount_msg = " (10% Premium discount)"
        elif customer['membership_level'] == 'VIP':
            total *= 0.85
            discount_msg = " (15% VIP discount)"
        else:
            discount_msg = ""
        
        self.total_label.config(text=f"Total: ₱{total:.2f}{discount_msg}")
        self.rent_btn.config(state='normal')
        
        # Store calculation data
        self.rental_data = {
            'car_id': car['car_id'],
            'customer_id': customer_id,
            'days': days,
            'total': total,
            'customer_name': customer['name'],
            'car_name': f"{car['make']} {car['model']}",
            'membership': customer['membership_level']
        }
    
    def confirm_rental(self):
        """Confirm and create rental"""
        if not hasattr(self, 'rental_data'):
            return
        
        # Double-check car availability
        car = self.db.get_car_by_id(self.rental_data['car_id'])
        if not car or car['status'] != 'Available':
            messagebox.showerror("Error", "Sorry, this car is no longer available")
            self.refresh_data()
            return
        
        # Ask for confirmation
        discount_msg = ""
        if self.rental_data['membership'] == 'Premium':
            discount_msg = " (10% Premium discount applied)"
        elif self.rental_data['membership'] == 'VIP':
            discount_msg = " (15% VIP discount applied)"
        
        confirm_msg = (
            f"Confirm Rental:\n\n"
            f"Customer: {self.rental_data['customer_name']}\n"
            f"Membership: {self.rental_data['membership']}\n"
            f"Car: {self.rental_data['car_name']}\n"
            f"Days: {self.rental_data['days']}\n"
            f"Total: ₱{self.rental_data['total']:.2f}{discount_msg}\n\n"
            f"Proceed?"
        )
        
        if messagebox.askyesno("Confirm Rental", confirm_msg):
            # Create rental
            rental_id = self.db.create_rental(
                self.rental_data['car_id'],
                self.rental_data['customer_id'],
                self.rental_data['days'],
                self.rental_data['total']
            )
            
            if rental_id > 0:
                messagebox.showinfo("Success", 
                                  f"Rental confirmed!\nRental ID: {rental_id}")
                # Reset form
                self.selected_car.set('')
                self.customer_var.set('')
                self.days_var.set(1)
                self.total_label.config(text="Total: ₱0.00")
                self.rent_btn.config(state='disabled')
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to create rental")
    
    def show_active_rentals(self):
        """Show active rentals"""
        self.clear_content_frame()
        self.current_view = self.show_active_rentals
        
        # Header
        header = ttk.Label(self.content_frame,
                          text="📊 ACTIVE RENTALS",
                          style='Title.TLabel')
        header.pack(pady=(0, 20))
        
        # Get active rentals
        rentals = self.db.get_active_rentals()
        
        if not rentals:
            no_rentals = ttk.Label(self.content_frame,
                                  text="No active rentals",
                                  style='Normal.TLabel')
            no_rentals.pack(pady=50)
            return
        
        # Prepare table data
        columns = ['Rental ID', 'Customer', 'Car', 'Rental Date', 'Return Date', 'Total']
        data = []
        
        for rental in rentals:
            data.append([
                rental['rental_id'],
                rental['customer_name'],
                f"{rental['make']} {rental['model']}",
                rental['rental_date'].split()[0] if isinstance(rental['rental_date'], str) else rental['rental_date'].strftime('%Y-%m-%d'),
                rental['return_date'].split()[0] if isinstance(rental['return_date'], str) else rental['return_date'].strftime('%Y-%m-%d'),
                f"₱{rental['total_cost']:.2f}"
            ])
        
        tree, container = self.create_table(columns, data)
        
        # Add return button frame
        button_frame = ttk.Frame(container, style='Dark.TFrame')
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame,
                  text="Return Selected Car",
                  command=lambda: self.return_car(tree),
                  style='Accent.TButton').pack()
    
    def return_car(self, tree):
        """Return selected car"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a rental")
            return
        
        item = tree.item(selected[0])
        rental_id = item['values'][0]
        
        if messagebox.askyesno("Confirm Return", "Mark this rental as completed?"):
            if self.db.complete_rental(rental_id):
                messagebox.showinfo("Success", "Car returned successfully")
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to return car")
    
    def show_statistics(self):
        """Show statistics dashboard"""
        self.clear_content_frame()
        self.current_view = self.show_statistics
        
        # Header
        header = ttk.Label(self.content_frame,
                          text="📈 RENTAL STATISTICS",
                          style='Title.TLabel')
        header.pack(pady=(0, 30))
        
        # Get statistics
        stats = self.db.get_rental_stats()
        
        if not stats:
            return
        
        # Create stats grid
        grid_frame = ttk.Frame(self.content_frame, style='Dark.TFrame')
        grid_frame.pack()
        
        # Stat cards
        stat_cards = [
            ("Total Cars", stats['total_cars'], "🚗", "#2196F3"),
            ("Available", stats['available_cars'], "✅", "#4CAF50"),
            ("Rented", stats['active_rentals'], "📊", "#FF9800"),
            ("Customers", stats['total_customers'], "👥", "#9C27B0")
        ]
        
        for i, (title, value, icon, color) in enumerate(stat_cards):
            card = ttk.Frame(grid_frame, style='Secondary.TFrame')
            card.grid(row=i//2, column=i%2, padx=20, pady=20, ipadx=40, ipady=30)
            
            # Icon
            icon_label = ttk.Label(card,
                                  text=icon,
                                  style='Normal.TLabel',
                                  font=('Helvetica', 24))
            icon_label.pack()
            
            # Value
            value_label = ttk.Label(card,
                                   text=str(value),
                                   style='Normal.TLabel',
                                   font=('Helvetica', 36, 'bold'),
                                   foreground=color)
            value_label.pack()
            
            # Title
            title_label = ttk.Label(card,
                                   text=title,
                                   style='Normal.TLabel',
                                   font=('Helvetica', 12))
            title_label.pack()
        
        # Additional stats
        stats_frame = ttk.Frame(self.content_frame, style='Dark.TFrame', padding=20)
        stats_frame.pack(pady=30)
        
        # Revenue
        revenue_label = ttk.Label(stats_frame,
                                 text=f"Total Revenue: ₱{stats.get('total_revenue', 0):,.2f}",
                                 style='Header.TLabel',
                                 font=('Helvetica', 16),
                                 foreground='#4CAF50')
        revenue_label.pack(pady=10)
        
        # Most popular car
        if 'most_popular' in stats:
            popular_label = ttk.Label(stats_frame,
                                     text=f"Most Popular: {stats['most_popular']} ({stats['most_popular_count']} rentals)",
                                     style='Normal.TLabel',
                                     font=('Helvetica', 14))
            popular_label.pack(pady=5)
    
    def show_add_car(self):
        """Show add car form"""
        self.clear_content_frame()
        self.current_view = self.show_add_car
        
        # Header
        header = ttk.Label(self.content_frame,
                          text="➕ ADD NEW CAR",
                          style='Title.TLabel')
        header.pack(pady=(0, 30))
        
        # Form container
        form_frame = ttk.Frame(self.content_frame, style='Dark.TFrame', padding=30)
        form_frame.pack()
        
        # Form fields with labels and entries
        fields = [
            ("Make:", "entry_make"),
            ("Model:", "entry_model"),
            ("Year:", "entry_year"),
            ("Color:", "entry_color"),
            ("Daily Rate:", "entry_rate"),
            ("Horsepower:", "entry_hp"),
            ("Acceleration:", "entry_accel"),
            ("Top Speed:", "entry_speed")
        ]
        
        self.car_form_entries = {}
        
        for label_text, entry_name in fields:
            row = ttk.Frame(form_frame, style='Dark.TFrame')
            row.pack(fill='x', pady=8)
            
            label = ttk.Label(row, 
                            text=label_text,
                            width=15,
                            style='Normal.TLabel',
                            font=('Helvetica', 11))
            label.pack(side='left', padx=(0, 15))
            
            entry = ttk.Entry(row, 
                            font=('Helvetica', 11),
                            width=30)
            entry.pack(side='left')
            
            self.car_form_entries[entry_name] = entry
        
        # Status
        row = ttk.Frame(form_frame, style='Dark.TFrame')
        row.pack(fill='x', pady=8)
        
        label = ttk.Label(row,
                         text="Status:",
                         width=15,
                         style='Normal.TLabel',
                         font=('Helvetica', 11))
        label.pack(side='left', padx=(0, 15))
        
        status_var = tk.StringVar(value='Available')
        status_combo = ttk.Combobox(row,
                                   textvariable=status_var,
                                   values=['Available', 'Maintenance', 'Rented'],
                                   state='readonly',
                                   width=27,
                                   font=('Helvetica', 11))
        status_combo.pack(side='left')
        self.car_form_entries['combo_status'] = status_var
        
        # Submit button
        submit_btn = ttk.Button(form_frame,
                              text="Add Car to Inventory",
                              command=self.add_new_car,
                              style='Accent.TButton')
        submit_btn.pack(pady=30, ipadx=20)
    
    def add_new_car(self):
        """Add new car to database"""
        try:
            # Get form data
            make = self.car_form_entries['entry_make'].get()
            model = self.car_form_entries['entry_model'].get()
            year = int(self.car_form_entries['entry_year'].get())
            color = self.car_form_entries['entry_color'].get()
            daily_rate = float(self.car_form_entries['entry_rate'].get())
            horsepower = int(self.car_form_entries['entry_hp'].get())
            acceleration = float(self.car_form_entries['entry_accel'].get())
            top_speed = int(self.car_form_entries['entry_speed'].get())
            status = self.car_form_entries['combo_status'].get()
            
            # Validate
            if not all([make, model, color]):
                messagebox.showerror("Error", "Please fill all required fields")
                return
            
            if year < 1900 or year > datetime.now().year + 1:
                messagebox.showerror("Error", "Please enter a valid year")
                return
            
            if daily_rate <= 0:
                messagebox.showerror("Error", "Daily rate must be positive")
                return
            
            # Add car
            car_id = self.db.add_car(make, model, year, color, daily_rate, 
                                    horsepower, acceleration, top_speed, status)
            
            if car_id > 0:
                messagebox.showinfo("Success", f"Car added successfully!\nCar ID: {car_id}")
                # Clear form
                for entry in self.car_form_entries.values():
                    if isinstance(entry, tk.Entry):
                        entry.delete(0, tk.END)
                self.car_form_entries['combo_status'].set('Available')
                self.refresh_data()
            else:
                messagebox.showerror("Error", "Failed to add car")
                
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def on_closing(self):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.db.close()
            self.root.destroy()

# Main entry point
def main():
    """Main function to run the application"""
    root = tk.Tk()
    
    # Create database instance
    db = Database()
    
    # Create GUI
    app = SportsCarRentalGUI(root, db)
    
    # Start the application
    root.mainloop()

if __name__ == "__main__":
    main()