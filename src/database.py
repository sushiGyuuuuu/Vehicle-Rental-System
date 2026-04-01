# database.py
import sqlite3
from datetime import datetime, timedelta
from typing import Optional, Dict, List

class Database:
    def __init__(self, db_name = 'car_rental.db'):
        """Initialize database connection and create tables"""
        self.db_name = db_name
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_sample_data()
    
    def create_tables(self):
        """Create all necessary tables if they don't exist"""
        # Cars table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cars (
                car_id INTEGER PRIMARY KEY AUTOINCREMENT,
                make TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER NOT NULL,
                color TEXT NOT NULL,
                daily_rate REAL NOT NULL,
                horsepower INTEGER NOT NULL,
                acceleration REAL NOT NULL,
                top_speed INTEGER NOT NULL,
                status TEXT DEFAULT 'Available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Customers table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                license_number TEXT UNIQUE NOT NULL,
                membership_level TEXT DEFAULT 'Standard',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Rentals table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS rentals (
                rental_id INTEGER PRIMARY KEY AUTOINCREMENT,
                car_id INTEGER NOT NULL,
                customer_id INTEGER NOT NULL,
                rental_date TIMESTAMP NOT NULL,
                return_date TIMESTAMP NOT NULL,
                actual_return_date TIMESTAMP,
                total_cost REAL NOT NULL,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (car_id) REFERENCES cars (car_id),
                FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
            )
        ''')
        
        self.conn.commit()
    
    def insert_sample_data(self):
        """Insert sample data for testing"""
        # Check if we already have data
        self.cursor.execute("SELECT COUNT(*) FROM cars")
        car_count = self.cursor.fetchone()[0]
        
        if car_count == 0:
            # Sample cars
            cars = [
                ('Ferrari', '488 GTB', 2022, 'Rosso Corsa', 54000.00, 661, 3.0, 205, 'Available'),
                ('Lamborghini', 'Huracan EVO', 2023, 'Arancio Borealis', 59000.00, 631, 2.9, 202, 'Available'),
                ('Porsche', '911 Turbo S', 2023, 'Guards Red', 45000.00, 640, 2.7, 205, 'Available'),
                ('McLaren', '720S', 2022, 'Papaya Orange', 64900.00, 710, 2.9, 212, 'Available'),
                ('Aston Martin', 'DBS Superleggera', 2023, 'Quantum Silver', 47400.00, 715, 3.4, 211, 'Available'),
                ('Chevrolet', 'Corvette Stingray', 2023, 'Torch Red', 17700.00, 495, 2.9, 194, 'Available'),
                ('Nissan', 'GT-R Nismo', 2022, 'Pearl White', 23700.00, 600, 2.7, 196, 'Available'),
                ('Audi', 'R8 V10', 2023, 'Daytona Gray', 35500.00, 562, 3.1, 205, 'Available'),
                ('BMW', 'M8 Competition', 2023, 'Black Sapphire', 29600.00, 617, 3.2, 190, 'Available'),
                ('Mercedes', 'AMG GT R', 2022, 'Green Hell', 32600.00, 577, 3.6, 198, 'Available'),
                ('Ferrari', 'F8 Tributo', 2023, 'Yellow', 56000.00, 710, 2.9, 212, 'Available'),
                ('Lamborghini', 'Aventador', 2022, 'Black', 71100.00, 770, 2.9, 217, 'Available'),
                ('Porsche', 'Taycan Turbo S', 2023, 'White', 35500.00, 750, 2.6, 161, 'Available')
            ]
            
            self.cursor.executemany('''
                INSERT INTO cars (make, model, year, color, daily_rate, horsepower, acceleration, top_speed, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', cars)
        
        # Check for sample customers
        self.cursor.execute("SELECT COUNT(*) FROM customers")
        customer_count = self.cursor.fetchone()[0]

        if customer_count == 0:
            customers = []
            self.cursor.executemany('''
                INSERT INTO customers (name, email, phone, license_number, membership_level)
                VALUES (?, ?, ?, ?, ?)
            ''', customers)
        
        # Check for sample rentals
        self.cursor.execute("SELECT COUNT(*) FROM rentals")
        rental_count = self.cursor.fetchone()[0]

        if rental_count == 0:
            rentals = []
            self.cursor.executemany('''
                INSERT INTO rentals (car_id, customer_id, rental_date, return_date, actual_return_date, total_cost, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', rentals)
        
        self.conn.commit()
    
    # ===== CAR METHODS =====
    def get_all_cars(self) -> List[Dict]:
        """Get all cars"""
        self.cursor.execute("SELECT * FROM cars ORDER BY make, model")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_available_cars(self) -> List[Dict]:
        """Get available cars for rent"""
        self.cursor.execute("SELECT * FROM cars WHERE status = 'Available' ORDER BY daily_rate DESC")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_car_by_id(self, car_id: int) -> Optional[Dict]:
        """Get car by ID"""
        self.cursor.execute("SELECT * FROM cars WHERE car_id = ?", (car_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def update_car_status(self, car_id: int, status: str) -> bool:
        """Update car status"""
        try:
            self.cursor.execute("UPDATE cars SET status = ? WHERE car_id = ?", (status, car_id))
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    def add_car(self, make: str, model: str, year: int, color: str, daily_rate: float,
                horsepower: int, acceleration: float, top_speed: int, status: str = 'Available') -> int:
        """Add new car to database"""
        try:
            self.cursor.execute('''
                INSERT INTO cars (make, model, year, color, daily_rate, horsepower, acceleration, top_speed, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (make, model, year, color, daily_rate, horsepower, acceleration, top_speed, status))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error:
            return -1
    
    # ===== CUSTOMER METHODS =====
    def add_customer(self, name: str, email: str, phone: str, license_number: str, 
                     membership_level: str = 'Standard') -> int:
        """Add new customer"""
        try:
            self.cursor.execute('''
                INSERT INTO customers (name, email, phone, license_number, membership_level)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, email, phone, license_number, membership_level))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return -1
    
    def get_customer_by_id(self, customer_id: int) -> Optional[Dict]:
        """Get customer by ID"""
        self.cursor.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_customer_by_email(self, email: str) -> Optional[Dict]:
        """Get customer by email"""
        self.cursor.execute("SELECT * FROM customers WHERE email = ?", (email,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_all_customers(self) -> List[Dict]:
        """Get all customers"""
        self.cursor.execute("SELECT * FROM customers ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ===== RENTAL METHODS =====
    def create_rental(self, car_id: int, customer_id: int, days: int, total_cost: float) -> int:
        """Create new rental"""
        try:
            rental_date = datetime.now()
            return_date = rental_date + timedelta(days=days)
            
            self.cursor.execute('''
                INSERT INTO rentals (car_id, customer_id, rental_date, return_date, total_cost, status)
                VALUES (?, ?, ?, ?, ?, 'Active')
            ''', (car_id, customer_id, rental_date, return_date, total_cost))
            
            # Update car status to Rented
            self.cursor.execute("UPDATE cars SET status = 'Rented' WHERE car_id = ?", (car_id,))
            
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Database error creating rental: {e}")
            self.conn.rollback()
            return -1
    
    def get_active_rentals(self) -> List[Dict]:
        """Get all active rentals"""
        self.cursor.execute('''
            SELECT r.*, c.name as customer_name, ca.make, ca.model
            FROM rentals r
            JOIN customers c ON r.customer_id = c.customer_id
            JOIN cars ca ON r.car_id = ca.car_id
            WHERE r.status = 'Active'
            ORDER BY r.return_date
        ''')
        return [dict(row) for row in self.cursor.fetchall()]
    
    def complete_rental(self, rental_id: int) -> bool:
        """Mark rental as completed"""
        try:
            # Get car_id from rental
            self.cursor.execute("SELECT car_id FROM rentals WHERE rental_id = ?", (rental_id,))
            result = self.cursor.fetchone()
            if not result:
                return False
            
            car_id = result[0]
            
            # Update rental
            self.cursor.execute('''
                UPDATE rentals 
                SET status = 'Completed', actual_return_date = CURRENT_TIMESTAMP 
                WHERE rental_id = ?
            ''', (rental_id,))
            
            # Update car status back to Available
            self.cursor.execute("UPDATE cars SET status = 'Available' WHERE car_id = ?", (car_id,))
            
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Database error completing rental: {e}")
            self.conn.rollback()
            return False
    
    def get_rental_history(self, customer_id: Optional[int] = None) -> List[Dict]:
        """Get rental history, optionally filtered by customer"""
        if customer_id:
            self.cursor.execute('''
                SELECT r.*, c.name as customer_name, ca.make, ca.model
                FROM rentals r
                JOIN customers c ON r.customer_id = c.customer_id
                JOIN cars ca ON r.car_id = ca.car_id
                WHERE r.customer_id = ?
                ORDER BY r.rental_date DESC
            ''', (customer_id,))
        else:
            self.cursor.execute('''
                SELECT r.*, c.name as customer_name, ca.make, ca.model
                FROM rentals r
                JOIN customers c ON r.customer_id = c.customer_id
                JOIN cars ca ON r.car_id = ca.car_id
                ORDER BY r.rental_date DESC
                LIMIT 50
            ''')
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ===== STATISTICS METHODS =====
    def get_rental_stats(self) -> Dict[str, int]:
        """Get rental statistics"""
        stats = {}
        
        # Total cars
        self.cursor.execute("SELECT COUNT(*) FROM cars")
        stats['total_cars'] = self.cursor.fetchone()[0]
        
        # Available cars
        self.cursor.execute("SELECT COUNT(*) FROM cars WHERE status = 'Available'")
        stats['available_cars'] = self.cursor.fetchone()[0]
        
        # Active rentals
        self.cursor.execute("SELECT COUNT(*) FROM rentals WHERE status = 'Active'")
        stats['active_rentals'] = self.cursor.fetchone()[0]
        
        # Total customers
        self.cursor.execute("SELECT COUNT(*) FROM customers")
        stats['total_customers'] = self.cursor.fetchone()[0]
        
        # Total revenue
        self.cursor.execute("SELECT SUM(total_cost) FROM rentals")
        total_revenue = self.cursor.fetchone()[0]
        stats['total_revenue'] = total_revenue if total_revenue else 0
        
        # Most popular car
        self.cursor.execute('''
            SELECT ca.make, ca.model, COUNT(r.rental_id) as rental_count
            FROM rentals r
            JOIN cars ca ON r.car_id = ca.car_id
            GROUP BY ca.make, ca.model
            ORDER BY rental_count DESC
            LIMIT 1
        ''')
        popular = self.cursor.fetchone()
        if popular:
            stats['most_popular'] = f"{popular[0]} {popular[1]}"
            stats['most_popular_count'] = popular[2]
        
        return stats
    
    # ===== ADMIN METHODS =====
    def get_revenue_report(self, start_date: str = None, end_date: str = None) -> Dict:
        """Get revenue report for a period"""
        query = "SELECT SUM(total_cost) as revenue, COUNT(*) as rentals FROM rentals WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND rental_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND rental_date <= ?"
            params.append(end_date)
        
        self.cursor.execute(query, params)
        result = self.cursor.fetchone()
        
        return {
            'revenue': result[0] if result[0] else 0,
            'rentals': result[1] if result[1] else 0
        }
    
    def get_customer_activity(self, top_n: int = 10) -> List[Dict]:
        """Get most active customers"""
        self.cursor.execute('''
            SELECT c.customer_id, c.name, c.membership_level, 
                   COUNT(r.rental_id) as rental_count, 
                   SUM(r.total_cost) as total_spent
            FROM customers c
            LEFT JOIN rentals r ON c.customer_id = r.customer_id
            GROUP BY c.customer_id
            ORDER BY total_spent DESC
            LIMIT ?
        ''', (top_n,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def close(self):
        """Close database connection"""
        self.conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

# Helper function to get database instance
def get_database():
    """Factory function to get database instance"""
    return Database()