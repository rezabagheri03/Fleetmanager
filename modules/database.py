#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت پایگاه داده
"""

import sqlite3
import os
import shutil
from datetime import datetime
from typing import List, Dict, Any, Optional

class DatabaseManager:
    """مدیر پایگاه داده SQLite"""
    
    def __init__(self, db_path: str = "fleet_management.db"):
        self.db_path = db_path
        self.connection = None
        
    def get_connection(self):
        """دریافت اتصال به پایگاه داده"""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
        return self.connection
        
    def initialize_database(self):
        """ایجاد جداول پایگاه داده"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # جدول خودروها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plate_number TEXT UNIQUE NOT NULL,
                chassis_number TEXT,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                year INTEGER,
                fuel_type TEXT CHECK(fuel_type IN ('بنزین', 'دیزل', 'هیبرید', 'الکتریکی')),
                engine_capacity REAL,
                vehicle_type TEXT CHECK(vehicle_type IN ('سواری', 'وانت', 'اتوبوس', 'موتورسیکلت')),
                organizational_unit TEXT,
                status TEXT DEFAULT 'فعال' CHECK(status IN ('فعال', 'غیرفعال', 'نیاز به تعمیر', 'در حال سرویس')),
                assigned_driver_id INTEGER,
                current_kilometer INTEGER DEFAULT 0,
                insurance_expiry_date DATE,
                technical_inspection_expiry DATE,
                health_card_expiry DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assigned_driver_id) REFERENCES drivers (id)
            )
        ''')
        
        # جدول رانندگان
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS drivers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                personnel_code TEXT UNIQUE,
                license_number TEXT UNIQUE NOT NULL,
                license_expiry_date DATE NOT NULL,
                license_type TEXT CHECK(license_type IN ('پایه 3', 'پایه 2', 'پایه 1', 'موتورسیکلت')),
                phone TEXT,
                email TEXT,
                address TEXT,
                assigned_vehicle_id INTEGER,
                status TEXT DEFAULT 'فعال' CHECK(status IN ('فعال', 'غیرفعال')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assigned_vehicle_id) REFERENCES vehicles (id)
            )
        ''')
        
        # جدول سرویس‌ها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                service_date DATE NOT NULL,
                kilometer INTEGER NOT NULL,
                service_type TEXT NOT NULL,
                description TEXT,
                cost REAL,
                workshop_name TEXT,
                next_service_kilometer INTEGER,
                next_service_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id)
            )
        ''')
        
        # جدول تعمیرات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS repairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                reporting_driver_id INTEGER,
                breakdown_date TIMESTAMP NOT NULL,
                breakdown_location TEXT,
                problem_type TEXT NOT NULL,
                problem_description TEXT NOT NULL,
                priority TEXT DEFAULT 'عادی' CHECK(priority IN ('فوری', 'عادی', 'غیرضروری')),
                workshop_name TEXT,
                entry_date DATE,
                exit_date DATE,
                total_cost REAL,
                labor_cost REAL,
                parts_cost REAL,
                mechanic_name TEXT,
                warranty_months INTEGER,
                status TEXT DEFAULT 'ثبت شده' CHECK(status IN ('ثبت شده', 'در حال تعمیر', 'تکمیل شده')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
                FOREIGN KEY (reporting_driver_id) REFERENCES drivers (id)
            )
        ''')
        
        # جدول قطعات تعویض‌شده
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS repair_parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repair_id INTEGER NOT NULL,
                part_name TEXT NOT NULL,
                part_number TEXT,
                quantity INTEGER DEFAULT 1,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (repair_id) REFERENCES repairs (id)
            )
        ''')
        
        # جدول تعمیرگاه‌ها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS workshops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                phone TEXT,
                contact_person TEXT,
                rating REAL DEFAULT 0,
                specialization TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول تراکنش‌های سوخت
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fuel_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                transaction_date DATE NOT NULL,
                fuel_type TEXT NOT NULL,
                liters REAL NOT NULL,
                cost_per_liter REAL NOT NULL,
                total_cost REAL NOT NULL,
                station_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id)
            )
        ''')
        
        # جدول بیمه و مجوزها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS insurance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                insurance_type TEXT NOT NULL,
                company_name TEXT NOT NULL,
                policy_number TEXT UNIQUE NOT NULL,
                start_date DATE NOT NULL,
                expiry_date DATE NOT NULL,
                premium_amount REAL NOT NULL,
                coverage_details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id)
            )
        ''')
        
        # جدول مأموریت‌ها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS missions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                driver_id INTEGER NOT NULL,
                mission_date DATE NOT NULL,
                completion_date DATE,
                destination TEXT NOT NULL,
                purpose TEXT,
                start_kilometer INTEGER NOT NULL,
                end_kilometer INTEGER,
                distance_covered INTEGER,
                fuel_cost REAL,
                toll_cost REAL,
                parking_cost REAL,
                other_costs REAL,
                total_cost REAL,
                status TEXT DEFAULT 'در حال انجام' CHECK(status IN ('در حال انجام', 'تکمیل شده', 'لغو شده')),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
                FOREIGN KEY (driver_id) REFERENCES drivers (id)
            )
        ''')
        
        # اضافه کردن ستون completion_date اگر وجود ندارد
        try:
            cursor.execute('ALTER TABLE missions ADD COLUMN completion_date DATE')
        except:
            pass  # ستون قبلاً وجود دارد
        
        # جدول اسناد و تصاویر
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER,
                driver_id INTEGER,
                document_type TEXT CHECK(document_type IN ('بیمه‌نامه', 'کارت خودرو', 'سند مالکیت', 'تصویر خودرو', 'فاکتور تعمیر', 'سایر')),
                file_path TEXT NOT NULL,
                file_name TEXT NOT NULL,
                file_size INTEGER,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                description TEXT,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
                FOREIGN KEY (driver_id) REFERENCES drivers (id)
            )
        ''')
        
        # جدول تاریخچه انتقال خودرو
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicle_transfers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                from_driver_id INTEGER,
                to_driver_id INTEGER,
                from_unit TEXT,
                to_unit TEXT,
                transfer_date DATE NOT NULL,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
                FOREIGN KEY (from_driver_id) REFERENCES drivers (id),
                FOREIGN KEY (to_driver_id) REFERENCES drivers (id)
            )
        ''')
        
        # جدول تخلفات رانندگان
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS driver_violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id INTEGER NOT NULL,
                violation_date DATE NOT NULL,
                violation_type TEXT NOT NULL CHECK(violation_type IN ('سرعت غیرمجاز', 'تجاوز از چراغ قرمز', 'عدم استفاده از کمربند', 'استفاده از تلفن', 'سایر')),
                fine_amount REAL,
                penalty_points INTEGER,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (driver_id) REFERENCES drivers (id)
            )
        ''')
        
        # ایجاد ایندکس‌ها برای بهبود عملکرد
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_vehicles_plate ON vehicles(plate_number)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_vehicles_status ON vehicles(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_drivers_license ON drivers(license_number)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_services_vehicle ON services(vehicle_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_repairs_vehicle ON repairs(vehicle_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_fuel_vehicle ON fuel_transactions(vehicle_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_insurance_vehicle ON insurance(vehicle_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_missions_vehicle ON missions(vehicle_id)')
        
        conn.commit()
        
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """اجرای کوئری SELECT"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def check_missions_columns(self):
        """بررسی ستون‌های موجود در جدول missions"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("PRAGMA table_info(missions)")
            columns = cursor.fetchall()
            print("ستون‌های موجود در جدول missions:")
            for col in columns:
                print(f"- {col[1]} ({col[2]})")
            return [col[1] for col in columns]
        except Exception as e:
            print(f"خطا در بررسی ستون‌ها: {e}")
            return []

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """اجرای کوئری INSERT, UPDATE, DELETE"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.rowcount
        
    def execute_insert(self, query: str, params: tuple = ()) -> int:
        """اجرای کوئری INSERT و بازگشت ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.lastrowid
        
    def backup_database(self, backup_path: str):
        """پشتیبان‌گیری از پایگاه داده"""
        if self.connection:
            self.connection.close()
            self.connection = None
            
        shutil.copy2(self.db_path, backup_path)
        
    def restore_database(self, backup_path: str):
        """بازیابی پایگاه داده"""
        if self.connection:
            self.connection.close()
            self.connection = None
            
        shutil.copy2(backup_path, self.db_path)
        
    def get_table_count(self, table_name: str) -> int:
        """دریافت تعداد رکوردهای یک جدول"""
        query = f"SELECT COUNT(*) as count FROM {table_name}"
        result = self.execute_query(query)
        return result[0]['count'] if result else 0
        
    def get_database_stats(self) -> Dict[str, int]:
        """دریافت آمار پایگاه داده"""
        tables = [
            'vehicles', 'drivers', 'services', 'repairs', 
            'fuel_transactions', 'insurance', 'missions'
        ]
        
        stats = {}
        for table in tables:
            stats[table] = self.get_table_count(table)
            
        return stats
        
    def close_connection(self):
        """بستن اتصال پایگاه داده"""
        if self.connection:
            self.connection.close()
            self.connection = None
            
    def __del__(self):
        """تخریب کلاس"""
        self.close_connection() 