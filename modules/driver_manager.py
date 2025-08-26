#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت رانندگان - با ویجت تاریخ شمسی JalaliDatePicker
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
import jdatetime
from utils.jalali_date import JalaliDate
from utils.file_manager import FileManager, DocumentViewer
from utils.jalali_date_picker import JalaliDatePicker  # ویجت تاریخ شمسی


class DriverManager:
    """مدیریت رانندگان"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.drivers_data = []
        self.current_driver_id = None
        self.file_manager = FileManager(db_manager)
        self.document_viewer = DocumentViewer(self.file_manager)
        
    def jalali_to_gregorian(self, jalali_date_str):
        """تبدیل تاریخ شمسی به میلادی"""
        try:
            if not jalali_date_str:
                return None
            
            # تجزیه رشته تاریخ شمسی
            parts = jalali_date_str.split('/')
            if len(parts) != 3:
                return None
                
            year, month, day = map(int, parts)
            
            # تبدیل به تاریخ میلادی
            jalali_date = jdatetime.date(year, month, day)
            gregorian_date = jalali_date.togregorian()
            
            return gregorian_date.strftime('%Y-%m-%d')
        except:
            return None
    
    def gregorian_to_jalali(self, gregorian_date_str):
        """تبدیل تاریخ میلادی به شمسی"""
        try:
            if not gregorian_date_str:
                return ""
            
            gregorian_date = datetime.strptime(gregorian_date_str, '%Y-%m-%d').date()
            jalali_date = jdatetime.date.fromgregorian(date=gregorian_date)
            
            return jalali_date.strftime('%Y/%m/%d')
        except:
            return ""
        
    def create_driver_management(self, parent):
        """ایجاد رابط مدیریت رانندگان"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت رانندگان",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات
        add_btn = ttk.Button(buttons_frame, text="➕ افزودن راننده جدید",
                            command=self.show_add_driver_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_driver,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_driver,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه مدیریت اسناد
        documents_btn = ttk.Button(buttons_frame, text="📁 اسناد",
                                  command=self.show_driver_documents,
                                  style="Info.TButton")
        documents_btn.pack(side=tk.RIGHT, padx=5)
        
        # فریم جستجو و فیلتر
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        # جستجو
        ttk.Label(search_frame, text="جستجو:").pack(side=tk.RIGHT, padx=(10, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.RIGHT, padx=5)
        search_entry.bind('<KeyRelease>', self.filter_drivers)
        
        # فیلتر وضعیت
        ttk.Label(search_frame, text="وضعیت:").pack(side=tk.RIGHT, padx=(10, 5))
        self.status_filter = tk.StringVar(value="همه")
        status_combo = ttk.Combobox(search_frame, textvariable=self.status_filter,
                                   values=["همه", "فعال", "غیرفعال"],
                                   state="readonly", width=15)
        status_combo.pack(side=tk.RIGHT, padx=5)
        status_combo.bind('<<ComboboxSelected>>', self.filter_drivers)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول رانندگان
        columns = ('نام', 'کد پرسنلی', 'شماره گواهینامه', 'نوع گواهینامه', 'انقضای گواهینامه', 'وضعیت', 'خودرو تخصیص یافته')
        self.drivers_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        for col in columns:
            self.drivers_tree.heading(col, text=col)
            self.drivers_tree.column(col, width=120, anchor='center')
            
        # نوار اسکرول
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.drivers_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.drivers_tree.configure(yscrollcommand=scrollbar.set)
        self.drivers_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.drivers_tree.bind('<<TreeviewSelect>>', self.on_driver_select)
        
        # بارگذاری داده‌ها
        self.load_drivers()
        
    def load_drivers(self):
        """بارگذاری لیست رانندگان"""
        # پاک کردن جدول
        for item in self.drivers_tree.get_children():
            self.drivers_tree.delete(item)
            
        # دریافت داده‌ها
        query = """
            SELECT d.*, v.plate_number, v.brand, v.model
            FROM drivers d
            LEFT JOIN vehicles v ON d.assigned_vehicle_id = v.id
            ORDER BY d.first_name, d.last_name
        """
        self.drivers_data = self.db_manager.execute_query(query)
        
        # اضافه کردن به جدول
        for driver in self.drivers_data:
            # بررسی انقضای گواهینامه
            license_status = "معتبر"
            if driver['license_expiry_date']:
                try:
                    # تبدیل تاریخ میلادی ذخیره شده به شمسی برای نمایش
                    jalali_date = self.gregorian_to_jalali(driver['license_expiry_date'])
                    
                    # محاسبه روزهای باقیمانده
                    expiry_date_gregorian = datetime.strptime(driver['license_expiry_date'], '%Y-%m-%d').date()
                    days_until_expiry = (expiry_date_gregorian - datetime.now().date()).days
                    
                    if days_until_expiry < 0:
                        license_status = "منقضی شده"
                    elif days_until_expiry <= 30:
                        license_status = f"تا {days_until_expiry} روز دیگر"
                    else:
                        license_status = jalali_date
                except:
                    license_status = driver['license_expiry_date']
            
            self.drivers_tree.insert('', 'end', values=(
                f"{driver['first_name']} {driver['last_name']}",
                driver['personnel_code'],
                driver['license_number'],
                driver['license_type'],
                license_status,
                driver['status'],
                f"{driver['plate_number']} ({driver['brand']} {driver['model']})" if driver['plate_number'] else '-'
            ))
            
    def filter_drivers(self, event=None):
        """فیلتر کردن رانندگان"""
        search_term = self.search_var.get().lower()
        status_filter = self.status_filter.get()
        
        # پاک کردن جدول
        for item in self.drivers_tree.get_children():
            self.drivers_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for driver in self.drivers_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{driver['first_name']} {driver['last_name']} {driver['personnel_code']} {driver['license_number']}".lower()
                if search_term not in searchable_text:
                    continue
                    
            # فیلتر وضعیت
            if status_filter != "همه" and driver['status'] != status_filter:
                continue
                
            # بررسی انقضای گواهینامه
            license_status = "معتبر"
            if driver['license_expiry_date']:
                try:
                    jalali_date = self.gregorian_to_jalali(driver['license_expiry_date'])
                    expiry_date_gregorian = datetime.strptime(driver['license_expiry_date'], '%Y-%m-%d').date()
                    days_until_expiry = (expiry_date_gregorian - datetime.now().date()).days
                    
                    if days_until_expiry < 0:
                        license_status = "منقضی شده"
                    elif days_until_expiry <= 30:
                        license_status = f"تا {days_until_expiry} روز دیگر"
                    else:
                        license_status = jalali_date
                except:
                    license_status = driver['license_expiry_date']
            
            # اضافه کردن به جدول
            self.drivers_tree.insert('', 'end', values=(
                f"{driver['first_name']} {driver['last_name']}",
                driver['personnel_code'],
                driver['license_number'],
                driver['license_type'],
                license_status,
                driver['status'],
                f"{driver['plate_number']} ({driver['brand']} {driver['model']})" if driver['plate_number'] else '-'
            ))
            
    def on_driver_select(self, event):
        """انتخاب راننده"""
        selection = self.drivers_tree.selection()
        if selection:
            item = self.drivers_tree.item(selection[0])
            personnel_code = item['values'][1]
            
            # پیدا کردن ID راننده
            for driver in self.drivers_data:
                if driver['personnel_code'] == personnel_code:
                    self.current_driver_id = driver['id']
                    break
                    
    def show_add_driver_dialog(self):
        """نمایش پنجره افزودن راننده جدید"""
        dialog = tk.Toplevel()
        dialog.title("افزودن راننده جدید")
        dialog.geometry("500x750")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="اطلاعات راننده جدید",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        first_name_var = tk.StringVar()
        last_name_var = tk.StringVar()
        personnel_code_var = tk.StringVar()
        license_number_var = tk.StringVar()
        license_type_var = tk.StringVar()
        license_expiry_var = tk.StringVar()  # برای نگهداری تاریخ شمسی
        phone_var = tk.StringVar()
        email_var = tk.StringVar()
        status_var = tk.StringVar(value="فعال")
        assigned_vehicle_var = tk.StringVar()
        
        # ایجاد ویجت انتخابگر تاریخ
        date_picker = JalaliDatePicker(form_frame)
        
        row = 0
        
        # نام
        ttk.Label(form_frame, text="نام *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=first_name_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # نام خانوادگی
        ttk.Label(form_frame, text="نام خانوادگی *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=last_name_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # کد پرسنلی
        ttk.Label(form_frame, text="کد پرسنلی *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=personnel_code_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # شماره گواهینامه
        ttk.Label(form_frame, text="شماره گواهینامه *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=license_number_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # نوع گواهینامه
        ttk.Label(form_frame, text="نوع گواهینامه *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Combobox(form_frame, textvariable=license_type_var, 
                    values=["پایه 3", "پایه 2", "پایه 1", "موتورسیکلت"], 
                    state="readonly", width=27).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # تاریخ انقضای گواهینامه - ویجت شمسی
        ttk.Label(form_frame, text="تاریخ انقضای گواهینامه *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        date_entry_widget = date_picker.create_date_entry(form_frame, license_expiry_var)
        date_entry_widget.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # شماره تماس
        ttk.Label(form_frame, text="شماره تماس").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=phone_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # ایمیل
        ttk.Label(form_frame, text="ایمیل").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=email_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # آدرس
        ttk.Label(form_frame, text="آدرس").grid(row=row, column=1, sticky='ne', padx=5, pady=5)
        address_text = tk.Text(form_frame, height=3, width=30)
        address_text.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # وضعیت
        ttk.Label(form_frame, text="وضعیت").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Combobox(form_frame, textvariable=status_var, 
                    values=["فعال", "غیرفعال"], 
                    state="readonly", width=27).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # خودرو تخصیص یافته
        ttk.Label(form_frame, text="خودرو تخصیص یافته").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Combobox(form_frame, textvariable=assigned_vehicle_var, 
                    values=self.get_available_vehicles_list(), 
                    state="readonly", width=27).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        def save_driver_data():
            """ذخیره داده‌های راننده"""
            driver_data = {
                'first_name': first_name_var.get(),
                'last_name': last_name_var.get(),
                'personnel_code': personnel_code_var.get(),
                'license_number': license_number_var.get(),
                'license_type': license_type_var.get(),
                'license_expiry_date': self.jalali_to_gregorian(license_expiry_var.get()),  # تبدیل به میلادی
                'phone': phone_var.get(),
                'email': email_var.get(),
                'address': address_text.get("1.0", tk.END).strip(),
                'status': status_var.get(),
                'assigned_vehicle': assigned_vehicle_var.get()
            }
            self.save_driver(dialog, driver_data)
        
        save_btn = ttk.Button(button_frame, text="ذخیره", command=save_driver_data)
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="انصراف", command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
    def show_edit_driver_dialog(self, driver):
        """نمایش پنجره ویرایش راننده"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش راننده")
        dialog.geometry("500x750")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text=f"ویرایش راننده {driver['first_name']} {driver['last_name']}",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم با مقادیر موجود
        first_name_var = tk.StringVar(value=driver['first_name'])
        last_name_var = tk.StringVar(value=driver['last_name'])
        personnel_code_var = tk.StringVar(value=driver['personnel_code'])
        license_number_var = tk.StringVar(value=driver['license_number'])
        license_type_var = tk.StringVar(value=driver['license_type'])
        license_expiry_var = tk.StringVar(value=self.gregorian_to_jalali(driver['license_expiry_date']))  # تبدیل به شمسی
        phone_var = tk.StringVar(value=driver['phone'] or '')
        email_var = tk.StringVar(value=driver['email'] or '')
        status_var = tk.StringVar(value=driver['status'])
        assigned_vehicle_var = tk.StringVar(value=f"{driver['plate_number']} ({driver['brand']} {driver['model']})" if driver['plate_number'] else "بدون تخصیص")
        
        # ایجاد ویجت انتخابگر تاریخ
        date_picker = JalaliDatePicker(form_frame)
        
        row = 0
        
        # فیلدهای فرم (مشابه افزودن)
        ttk.Label(form_frame, text="نام *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=first_name_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="نام خانوادگی *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=last_name_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="کد پرسنلی *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=personnel_code_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="شماره گواهینامه *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=license_number_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="نوع گواهینامه *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Combobox(form_frame, textvariable=license_type_var, 
                    values=["پایه 3", "پایه 2", "پایه 1", "موتورسیکلت"], 
                    state="readonly", width=27).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # تاریخ انقضای گواهینامه - ویجت شمسی
        ttk.Label(form_frame, text="تاریخ انقضای گواهینامه *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        date_entry_widget = date_picker.create_date_entry(form_frame, license_expiry_var)
        date_entry_widget.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="شماره تماس").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=phone_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="ایمیل").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=email_var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="آدرس").grid(row=row, column=1, sticky='ne', padx=5, pady=5)
        address_text = tk.Text(form_frame, height=3, width=30)
        if driver['address']:
            address_text.insert("1.0", driver['address'])
        address_text.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="وضعیت").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Combobox(form_frame, textvariable=status_var, 
                    values=["فعال", "غیرفعال"], 
                    state="readonly", width=27).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        ttk.Label(form_frame, text="خودرو تخصیص یافته").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Combobox(form_frame, textvariable=assigned_vehicle_var, 
                    values=self.get_all_vehicles_list(), 
                    state="readonly", width=27).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        def update_driver_data():
            """به‌روزرسانی داده‌های راننده"""
            driver_data = {
                'first_name': first_name_var.get(),
                'last_name': last_name_var.get(),
                'personnel_code': personnel_code_var.get(),
                'license_number': license_number_var.get(),
                'license_type': license_type_var.get(),
                'license_expiry_date': self.jalali_to_gregorian(license_expiry_var.get()),  # تبدیل به میلادی
                'phone': phone_var.get(),
                'email': email_var.get(),
                'address': address_text.get("1.0", tk.END).strip(),
                'status': status_var.get(),
                'assigned_vehicle': assigned_vehicle_var.get()
            }
            self.update_driver(dialog, driver_data)
        
        save_btn = ttk.Button(button_frame, text="ذخیره تغییرات", command=update_driver_data)
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="انصراف", command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
    
    # باقی متدهای کلاس (بدون تغییر)
    def get_available_vehicles_list(self):
        """دریافت لیست خودروهای در دسترس"""
        query = "SELECT plate_number, brand, model FROM vehicles WHERE status = 'فعال' AND assigned_driver_id IS NULL ORDER BY plate_number"
        result = self.db_manager.execute_query(query)
        vehicles_list = [f"{row['plate_number']} ({row['brand']} {row['model']})" for row in result]
        vehicles_list.insert(0, "بدون تخصیص")
        return vehicles_list
        
    def get_all_vehicles_list(self):
        """دریافت لیست تمام خودروها"""
        query = "SELECT plate_number, brand, model FROM vehicles WHERE status = 'فعال' ORDER BY plate_number"
        result = self.db_manager.execute_query(query)
        vehicles_list = [f"{row['plate_number']} ({row['brand']} {row['model']})" for row in result]
        vehicles_list.insert(0, "بدون تخصیص")
        return vehicles_list
        
    def save_driver(self, dialog, driver_data):
        """ذخیره راننده جدید"""
        # اعتبارسنجی
        required_fields = [
            ('first_name', 'نام'),
            ('last_name', 'نام خانوادگی'),
            ('personnel_code', 'کد پرسنلی'),
            ('license_number', 'شماره گواهینامه'),
            ('license_expiry_date', 'تاریخ انقضای گواهینامه')
        ]
        
        for field, field_name in required_fields:
            if not driver_data[field]:
                messagebox.showerror("خطا", f"{field_name} الزامی است")
                return
            
        try:
            # پیدا کردن ID خودرو تخصیص یافته
            assigned_vehicle_id = None
            if driver_data['assigned_vehicle'] and driver_data['assigned_vehicle'] != "بدون تخصیص":
                plate_number = driver_data['assigned_vehicle'].split(' ')[0]
                vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
                vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
                if vehicle_result:
                    assigned_vehicle_id = vehicle_result[0]['id']
            
            # درج در پایگاه داده
            query = """
                INSERT INTO drivers (
                    first_name, last_name, personnel_code, license_number, license_type,
                    license_expiry_date, phone, email, address, status, assigned_vehicle_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            self.db_manager.execute_insert(query, (
                driver_data['first_name'],
                driver_data['last_name'],
                driver_data['personnel_code'],
                driver_data['license_number'],
                driver_data['license_type'],
                driver_data['license_expiry_date'],  # تاریخ میلادی
                driver_data['phone'],
                driver_data['email'],
                driver_data['address'],
                driver_data['status'],
                assigned_vehicle_id
            ))
            
            # به‌روزرسانی خودرو تخصیص یافته
            if assigned_vehicle_id:
                update_vehicle_query = "UPDATE vehicles SET assigned_driver_id = ? WHERE id = ?"
                self.db_manager.execute_update(update_vehicle_query, (assigned_vehicle_id, assigned_vehicle_id))
            
            messagebox.showinfo("موفق", "راننده با موفقیت اضافه شد")
            dialog.destroy()
            self.load_drivers()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره راننده: {e}")
    
    def update_driver(self, dialog, driver_data):
        """به‌روزرسانی راننده"""
        # اعتبارسنجی (مشابه save_driver)
        required_fields = [
            ('first_name', 'نام'),
            ('last_name', 'نام خانوادگی'),
            ('personnel_code', 'کد پرسنلی'),
            ('license_number', 'شماره گواهینامه'),
            ('license_expiry_date', 'تاریخ انقضای گواهینامه')
        ]
        
        for field, field_name in required_fields:
            if not driver_data[field]:
                messagebox.showerror("خطا", f"{field_name} الزامی است")
                return
            
        try:
            # پیدا کردن ID خودرو تخصیص یافته
            assigned_vehicle_id = None
            if driver_data['assigned_vehicle'] and driver_data['assigned_vehicle'] != "بدون تخصیص":
                plate_number = driver_data['assigned_vehicle'].split(' ')[0]
                vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
                vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
                if vehicle_result:
                    assigned_vehicle_id = vehicle_result[0]['id']
            
            # به‌روزرسانی در پایگاه داده
            query = """
                UPDATE drivers SET
                    first_name = ?, last_name = ?, personnel_code = ?, license_number = ?,
                    license_type = ?, license_expiry_date = ?, phone = ?, email = ?, address = ?,
                    status = ?, assigned_vehicle_id = ?
                WHERE id = ?
            """
            
            self.db_manager.execute_update(query, (
                driver_data['first_name'],
                driver_data['last_name'],
                driver_data['personnel_code'],
                driver_data['license_number'],
                driver_data['license_type'],
                driver_data['license_expiry_date'],  # تاریخ میلادی
                driver_data['phone'],
                driver_data['email'],
                driver_data['address'],
                driver_data['status'],
                assigned_vehicle_id,
                self.current_driver_id
            ))
            
            # به‌روزرسانی خودرو تخصیص یافته
            if assigned_vehicle_id:
                update_vehicle_query = "UPDATE vehicles SET assigned_driver_id = ? WHERE id = ?"
                self.db_manager.execute_update(update_vehicle_query, (self.current_driver_id, assigned_vehicle_id))
            
            messagebox.showinfo("موفق", "راننده با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_drivers()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی راننده: {e}")
    
    def edit_selected_driver(self):
        """ویرایش راننده انتخاب شده"""
        if not self.current_driver_id:
            messagebox.showwarning("هشدار", "لطفاً یک راننده انتخاب کنید")
            return
            
        # دریافت اطلاعات راننده
        query = """
            SELECT d.*, v.plate_number, v.brand, v.model
            FROM drivers d
            LEFT JOIN vehicles v ON d.assigned_vehicle_id = v.id
            WHERE d.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_driver_id,))
        
        if not result:
            messagebox.showerror("خطا", "راننده یافت نشد")
            return
            
        driver = result[0]
        self.show_edit_driver_dialog(driver)
            
    def delete_selected_driver(self):
        """حذف راننده انتخاب شده"""
        if not self.current_driver_id:
            messagebox.showwarning("هشدار", "لطفاً یک راننده انتخاب کنید")
            return
            
        # تأیید حذف
        if not messagebox.askyesno("تأیید حذف", "آیا از حذف این راننده اطمینان دارید؟"):
            return
            
        try:
            # حذف از پایگاه داده
            query = "DELETE FROM drivers WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_driver_id,))
            
            messagebox.showinfo("موفق", "راننده با موفقیت حذف شد")
            self.current_driver_id = None
            self.load_drivers()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف راننده: {e}")
            
    def get_license_expiry_reminders(self):
        """دریافت یادآوری‌های انقضای گواهینامه"""
        query = """
            SELECT d.*, 
                   (julianday(d.license_expiry_date) - julianday('now')) as days_until_expiry
            FROM drivers d
            WHERE d.license_expiry_date IS NOT NULL
            AND d.status = 'فعال'
            AND julianday(d.license_expiry_date) - julianday('now') <= 30
            ORDER BY d.license_expiry_date
        """
        
        result = self.db_manager.execute_query(query)
        
        # تبدیل تاریخ‌ها به شمسی
        for driver in result:
            if driver['license_expiry_date']:
                driver['license_expiry_date_jalali'] = self.gregorian_to_jalali(driver['license_expiry_date'])
        
        return result
        
    def get_expiring_licenses(self):
        """دریافت گواهینامه‌های در حال انقضا"""
        query = """
            SELECT 
                d.first_name || ' ' || d.last_name as driver_name,
                d.license_number,
                d.license_expiry_date,
                (julianday(d.license_expiry_date) - julianday('now')) as days_until_expiry
            FROM drivers d
            WHERE d.license_expiry_date IS NOT NULL
            AND d.status = 'فعال'
            AND julianday(d.license_expiry_date) - julianday('now') <= 30
            ORDER BY d.license_expiry_date
        """
        
        result = self.db_manager.execute_query(query)
        
        # تبدیل تاریخ‌ها به شمسی
        for item in result:
            if item['license_expiry_date']:
                item['license_expiry_date_jalali'] = self.gregorian_to_jalali(item['license_expiry_date'])
        
        return result
        
    def get_driver_statistics(self):
        """دریافت آمار رانندگان"""
        query = """
            SELECT 
                COUNT(*) as total_drivers,
                COUNT(CASE WHEN status = 'فعال' THEN 1 END) as active_drivers,
                COUNT(CASE WHEN status = 'غیرفعال' THEN 1 END) as inactive_drivers,
                COUNT(CASE WHEN assigned_vehicle_id IS NOT NULL THEN 1 END) as assigned_drivers,
                COUNT(CASE WHEN assigned_vehicle_id IS NULL THEN 1 END) as unassigned_drivers
            FROM drivers
        """
        result = self.db_manager.execute_query(query)
        return result[0] if result else {}
        
    def show_driver_documents(self):
        """نمایش پنجره مدیریت اسناد راننده"""
        if not self.current_driver_id:
            messagebox.showwarning("هشدار", "لطفاً یک راننده انتخاب کنید")
            return
            
        # دریافت اطلاعات راننده
        query = "SELECT first_name, last_name, personnel_code FROM drivers WHERE id = ?"
        result = self.db_manager.execute_query(query, (self.current_driver_id,))
        
        if not result:
            messagebox.showerror("خطا", "راننده یافت نشد")
            return
            
        driver = result[0]
        driver_name = f"{driver['first_name']} {driver['last_name']} ({driver['personnel_code']})"
        
        # نمایش پنجره مدیریت اسناد
        self.document_viewer.show_documents_window(
            None, 'driver', self.current_driver_id, driver_name
        )
