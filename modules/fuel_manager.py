#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت سوخت - نسخه کامل با پشتیبانی تاریخ شمسی (بدون notes)
"""


import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
from utils.jalali_date import JalaliDate
from utils.jalali_date_picker import JalaliDatePicker



class FuelManager:
    """مدیریت سوخت"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.fuel_data = []
        self.current_fuel_id = None
        
    def create_date_picker_field(self, parent, label_text, date_var, row):
        """ایجاد فیلد انتخابگر تاریخ"""
        ttk.Label(parent, text=label_text).grid(row=row, column=1, sticky='e', padx=5, pady=5)
        
        date_picker = JalaliDatePicker(parent)
        date_frame = date_picker.create_date_entry(parent, date_var)
        date_frame.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        
        return date_frame
    
    def convert_jalali_to_gregorian(self, jalali_date_str):
        """تبدیل تاریخ شمسی به میلادی"""
        if not jalali_date_str:
            return None
            
        try:
            # اگر تاریخ از انتخابگر شمسی آمده (فرمت: 1404/06/03)
            if '/' in jalali_date_str:
                # استفاده از JalaliDate برای تبدیل
                return JalaliDate.jalali_to_gregorian(jalali_date_str)
            
            # اگر تاریخ از قبل میلادی است
            return jalali_date_str
            
        except Exception as e:
            print(f"خطا در تبدیل تاریخ: {e}")
            # اگر تبدیل موفق نبود، سعی کن تاریخ امروز را برگردان
            return datetime.now().strftime('%Y-%m-%d')
    
    def convert_gregorian_to_jalali_display(self, gregorian_date_str):
        """تبدیل تاریخ میلادی به شمسی برای نمایش"""
        if not gregorian_date_str:
            return '-'
        try:
            return JalaliDate.datetime_to_jalali(gregorian_date_str)
        except:
            return gregorian_date_str
            
    def create_fuel_management(self, parent):
        """ایجاد رابط مدیریت سوخت"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت سوخت",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات
        add_btn = ttk.Button(buttons_frame, text="➕ ثبت سوخت جدید",
                            command=self.show_add_fuel_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_fuel,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_fuel,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه گزارش
        report_btn = ttk.Button(buttons_frame, text="📊 گزارش",
                               command=self.show_fuel_report,
                               style="Info.TButton")
        report_btn.pack(side=tk.RIGHT, padx=5)
        
        # فریم جستجو و فیلتر
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        # جستجو
        ttk.Label(search_frame, text="جستجو:").pack(side=tk.RIGHT, padx=(10, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.RIGHT, padx=5)
        search_entry.bind('<KeyRelease>', self.filter_fuel)
        
        # فیلتر ماه
        ttk.Label(search_frame, text="ماه:").pack(side=tk.RIGHT, padx=(10, 5))
        self.month_filter = tk.StringVar(value="همه")
        month_combo = ttk.Combobox(search_frame, textvariable=self.month_filter,
                                  values=["همه", "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
                                         "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"],
                                  state="readonly", width=15)
        month_combo.pack(side=tk.RIGHT, padx=5)
        month_combo.bind('<<ComboboxSelected>>', self.filter_fuel)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول تراکنش‌های سوخت
        columns = ('خودرو', 'تاریخ', 'نوع سوخت', 'جایگاه', 'مقدار (لیتر)', 'قیمت هر لیتر', 'هزینه کل')
        self.fuel_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        column_widths = {
            'خودرو': 180,
            'تاریخ': 100,
            'نوع سوخت': 100,
            'جایگاه': 150,
            'مقدار (لیتر)': 100,
            'قیمت هر لیتر': 120,
            'هزینه کل': 120
        }
        
        for col in columns:
            self.fuel_tree.heading(col, text=col)
            self.fuel_tree.column(col, width=column_widths.get(col, 120), anchor='center')
            
        # نوار اسکرول
        scrollbar_v = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.fuel_tree.yview)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.fuel_tree.configure(yscrollcommand=scrollbar_v.set)
        
        scrollbar_h = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.fuel_tree.xview)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.fuel_tree.configure(xscrollcommand=scrollbar_h.set)
        
        self.fuel_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.fuel_tree.bind('<<TreeviewSelect>>', self.on_fuel_select)
        
        # بارگذاری داده‌ها
        self.load_fuel()
        
    def load_fuel(self):
        """بارگذاری لیست سوخت"""
        # پاک کردن جدول
        for item in self.fuel_tree.get_children():
            self.fuel_tree.delete(item)
            
        try:
            # دریافت داده‌ها
            query = """
                SELECT f.*, v.plate_number, v.brand, v.model
                FROM fuel_transactions f
                JOIN vehicles v ON f.vehicle_id = v.id
                ORDER BY f.transaction_date DESC
            """
            self.fuel_data = self.db_manager.execute_query(query)
            
            # اضافه کردن به جدول
            for fuel in self.fuel_data:
                # تبدیل تاریخ برای نمایش
                transaction_date_display = self.convert_gregorian_to_jalali_display(fuel['transaction_date'])
                
                self.fuel_tree.insert('', 'end', values=(
                    f"{fuel['plate_number']} ({fuel['brand']} {fuel['model']})",
                    transaction_date_display,
                    fuel['fuel_type'],
                    fuel['station_name'],
                    f"{fuel['liters']:,}",
                    f"{fuel['cost_per_liter']:,} تومان",
                    f"{fuel['total_cost']:,} تومان"
                ))
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری سوخت: {e}")
            
    def filter_fuel(self, event=None):
        """فیلتر کردن سوخت"""
        search_term = self.search_var.get().lower()
        month_filter = self.month_filter.get()
        
        # پاک کردن جدول
        for item in self.fuel_tree.get_children():
            self.fuel_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for fuel in self.fuel_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{fuel['plate_number']} {fuel['brand']} {fuel['model']} {fuel['station_name']}".lower()
                if search_term not in searchable_text:
                    continue
                    
            # فیلتر ماه (بر اساس تاریخ شمسی)
            if month_filter != "همه":
                try:
                    # تبدیل تاریخ میلادی به شمسی برای مقایسه ماه
                    jalali_date = self.convert_gregorian_to_jalali_display(fuel['transaction_date'])
                    if '/' in jalali_date:
                        jalali_month = int(jalali_date.split('/')[1])
                        persian_month = self.get_persian_month_by_number(jalali_month)
                        if persian_month != month_filter:
                            continue
                except:
                    continue
                
            # تبدیل تاریخ برای نمایش
            transaction_date_display = self.convert_gregorian_to_jalali_display(fuel['transaction_date'])
            
            # اضافه کردن به جدول
            self.fuel_tree.insert('', 'end', values=(
                f"{fuel['plate_number']} ({fuel['brand']} {fuel['model']})",
                transaction_date_display,
                fuel['fuel_type'],
                fuel['station_name'],
                f"{fuel['liters']:,}",
                f"{fuel['cost_per_liter']:,} تومان",
                f"{fuel['total_cost']:,} تومان"
            ))
            
    def get_persian_month(self, month):
        """تبدیل ماه میلادی به فارسی"""
        persian_months = {
            1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر", 5: "مرداد", 6: "شهریور",
            7: "مهر", 8: "آبان", 9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
        }
        return persian_months.get(month, "")
    
    def get_persian_month_by_number(self, month_number):
        """تبدیل شماره ماه شمسی به نام فارسی"""
        persian_months = {
            1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر", 5: "مرداد", 6: "شهریور",
            7: "مهر", 8: "آبان", 9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
        }
        return persian_months.get(month_number, "")
            
    def on_fuel_select(self, event):
        """انتخاب سوخت"""
        selection = self.fuel_tree.selection()
        if selection:
            item = self.fuel_tree.item(selection[0])
            plate_info = item['values'][0]
            plate_number = plate_info.split(' ')[0]
            transaction_date_display = item['values'][1]
            
            # پیدا کردن ID سوخت
            for fuel in self.fuel_data:
                fuel_date_jalali = self.convert_gregorian_to_jalali_display(fuel['transaction_date'])
                if fuel['plate_number'] == plate_number and fuel_date_jalali == transaction_date_display:
                    self.current_fuel_id = fuel['id']
                    break
                    
    def show_add_fuel_dialog(self):
        """نمایش پنجره ثبت سوخت جدید"""
        dialog = tk.Toplevel()
        dialog.title("ثبت سوخت جدید")
        dialog.geometry("600x700")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="اطلاعات سوخت جدید",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar()
        transaction_date_var = tk.StringVar()
        fuel_type_var = tk.StringVar()
        station_name_var = tk.StringVar()
        liters_var = tk.StringVar()
        cost_per_liter_var = tk.StringVar()
        
        row = 0
        
        # خودرو
        ttk.Label(form_frame, text="خودرو *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_combo = ttk.Combobox(form_frame, textvariable=vehicle_var,
                                   values=self.get_vehicles_list(), state="readonly", width=35)
        vehicle_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ تراکنش - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ *", transaction_date_var, row)
        row += 1
        
        # نوع سوخت
        ttk.Label(form_frame, text="نوع سوخت *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        fuel_type_combo = ttk.Combobox(form_frame, textvariable=fuel_type_var,
                                     values=["بنزین معمولی", "بنزین سوپر", "گازوئیل", "CNG"],
                                     width=35)
        fuel_type_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نام جایگاه
        ttk.Label(form_frame, text="نام جایگاه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=station_name_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # مقدار (لیتر)
        ttk.Label(form_frame, text="مقدار (لیتر) *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=liters_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # قیمت هر لیتر
        ttk.Label(form_frame, text="قیمت هر لیتر (تومان) *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=cost_per_liter_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره",
                             command=lambda: self.save_fuel(dialog, {
                                 'vehicle_plate': vehicle_var.get(),
                                 'transaction_date': transaction_date_var.get(),
                                 'fuel_type': fuel_type_var.get(),
                                 'station_name': station_name_var.get(),
                                 'liters': liters_var.get(),
                                 'cost_per_liter': cost_per_liter_var.get()
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
        # فوکوس روی اولین فیلد
        vehicle_combo.focus()
        
    def get_vehicles_list(self):
        """دریافت لیست خودروها"""
        try:
            query = "SELECT plate_number, brand, model FROM vehicles WHERE status = 'فعال' ORDER BY plate_number"
            result = self.db_manager.execute_query(query)
            return [f"{row['plate_number']} ({row['brand']} {row['model']})" for row in result]
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت لیست خودروها: {e}")
            return []
        
    def save_fuel(self, dialog, fuel_data):
        """ذخیره سوخت جدید"""
        # اعتبارسنجی
        if not fuel_data['vehicle_plate']:
            messagebox.showerror("خطا", "انتخاب خودرو الزامی است")
            return
            
        if not fuel_data['transaction_date']:
            messagebox.showerror("خطا", "تاریخ الزامی است")
            return
            
        if not fuel_data['fuel_type']:
            messagebox.showerror("خطا", "نوع سوخت الزامی است")
            return
            
        if not fuel_data['station_name']:
            messagebox.showerror("خطا", "نام جایگاه الزامی است")
            return
            
        if not fuel_data['liters']:
            messagebox.showerror("خطا", "مقدار سوخت الزامی است")
            return
            
        if not fuel_data['cost_per_liter']:
            messagebox.showerror("خطا", "قیمت هر لیتر الزامی است")
            return
            
        try:
            # استخراج شماره پلاک
            plate_number = fuel_data['vehicle_plate'].split(' ')[0]
            
            # پیدا کردن ID خودرو
            vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
            vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
            
            if not vehicle_result:
                messagebox.showerror("خطا", "خودرو یافت نشد")
                return
                
            vehicle_id = vehicle_result[0]['id']
            
            # تبدیل مقادیر به عدد
            liters = float(fuel_data['liters'])
            cost_per_liter = float(fuel_data['cost_per_liter'])
            total_cost = liters * cost_per_liter
            
            # تبدیل تاریخ شمسی به میلادی
            gregorian_transaction_date = self.convert_jalali_to_gregorian(fuel_data['transaction_date'])
            
            # درج در پایگاه داده (بدون notes)
            query = """
                INSERT INTO fuel_transactions (
                    vehicle_id, transaction_date, fuel_type, station_name,
                    liters, cost_per_liter, total_cost
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            
            self.db_manager.execute_insert(query, (
                vehicle_id,
                gregorian_transaction_date,  # تاریخ میلادی ذخیره می‌شود
                fuel_data['fuel_type'],
                fuel_data['station_name'],
                liters,
                cost_per_liter,
                total_cost
            ))
            
            messagebox.showinfo("موفق", "سوخت با موفقیت ثبت شد")
            dialog.destroy()
            self.load_fuel()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت سوخت: {e}")
            
    def edit_selected_fuel(self):
        """ویرایش سوخت انتخاب شده"""
        if not self.current_fuel_id:
            messagebox.showwarning("هشدار", "لطفاً یک رکورد سوخت انتخاب کنید")
            return
            
        # دریافت اطلاعات سوخت
        query = """
            SELECT f.*, v.plate_number, v.brand, v.model
            FROM fuel_transactions f
            JOIN vehicles v ON f.vehicle_id = v.id
            WHERE f.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_fuel_id,))
        
        if not result:
            messagebox.showerror("خطا", "رکورد سوخت یافت نشد")
            return
            
        fuel = result[0]
        self.show_edit_fuel_dialog(fuel)
        
    def show_edit_fuel_dialog(self, fuel):
        """نمایش پنجره ویرایش سوخت"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش سوخت")
        dialog.geometry("600x700")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text=f"ویرایش سوخت {fuel['plate_number']}",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar(value=f"{fuel['plate_number']} ({fuel['brand']} {fuel['model']})")
        
        # تبدیل تاریخ میلادی به شمسی برای نمایش در فرم
        transaction_date_jalali = self.convert_gregorian_to_jalali_display(fuel['transaction_date'])
        transaction_date_var = tk.StringVar(value=transaction_date_jalali)
        
        fuel_type_var = tk.StringVar(value=fuel['fuel_type'])
        station_name_var = tk.StringVar(value=fuel['station_name'])
        liters_var = tk.StringVar(value=str(fuel['liters']))
        cost_per_liter_var = tk.StringVar(value=str(fuel['cost_per_liter']))
        
        row = 0
        
        # خودرو (غیرقابل ویرایش)
        ttk.Label(form_frame, text="خودرو").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_entry = ttk.Entry(form_frame, textvariable=vehicle_var, width=38, state='readonly')
        vehicle_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ تراکنش - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ *", transaction_date_var, row)
        row += 1
        
        # نوع سوخت
        ttk.Label(form_frame, text="نوع سوخت *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        fuel_type_combo = ttk.Combobox(form_frame, textvariable=fuel_type_var,
                                     values=["بنزین معمولی", "بنزین سوپر", "گازوئیل", "CNG"],
                                     width=35)
        fuel_type_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نام جایگاه
        ttk.Label(form_frame, text="نام جایگاه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=station_name_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # مقدار (لیتر)
        ttk.Label(form_frame, text="مقدار (لیتر) *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=liters_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # قیمت هر لیتر
        ttk.Label(form_frame, text="قیمت هر لیتر (تومان) *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=cost_per_liter_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره تغییرات",
                             command=lambda: self.update_fuel(dialog, {
                                 'transaction_date': transaction_date_var.get(),
                                 'fuel_type': fuel_type_var.get(),
                                 'station_name': station_name_var.get(),
                                 'liters': liters_var.get(),
                                 'cost_per_liter': cost_per_liter_var.get()
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
    def update_fuel(self, dialog, fuel_data):
        """به‌روزرسانی سوخت"""
        # اعتبارسنجی
        if not fuel_data['transaction_date']:
            messagebox.showerror("خطا", "تاریخ الزامی است")
            return
            
        if not fuel_data['fuel_type']:
            messagebox.showerror("خطا", "نوع سوخت الزامی است")
            return
            
        if not fuel_data['station_name']:
            messagebox.showerror("خطا", "نام جایگاه الزامی است")
            return
            
        if not fuel_data['liters']:
            messagebox.showerror("خطا", "مقدار سوخت الزامی است")
            return
            
        if not fuel_data['cost_per_liter']:
            messagebox.showerror("خطا", "قیمت هر لیتر الزامی است")
            return
            
        try:
            # تبدیل مقادیر به عدد
            liters = float(fuel_data['liters'])
            cost_per_liter = float(fuel_data['cost_per_liter'])
            total_cost = liters * cost_per_liter
            
            # تبدیل تاریخ شمسی به میلادی
            gregorian_transaction_date = self.convert_jalali_to_gregorian(fuel_data['transaction_date'])
            
            # به‌روزرسانی در پایگاه داده (بدون notes)
            query = """
                UPDATE fuel_transactions SET
                    transaction_date = ?, fuel_type = ?, station_name = ?,
                    liters = ?, cost_per_liter = ?, total_cost = ?
                WHERE id = ?
            """
            
            self.db_manager.execute_update(query, (
                gregorian_transaction_date,  # تاریخ میلادی ذخیره می‌شود
                fuel_data['fuel_type'],
                fuel_data['station_name'],
                liters,
                cost_per_liter,
                total_cost,
                self.current_fuel_id
            ))
            
            messagebox.showinfo("موفق", "سوخت با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_fuel()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی سوخت: {e}")
            
    def delete_selected_fuel(self):
        """حذف سوخت انتخاب شده"""
        if not self.current_fuel_id:
            messagebox.showwarning("هشدار", "لطفاً یک رکورد سوخت انتخاب کنید")
            return
            
        # تأیید حذف
        if not messagebox.askyesno("تأیید حذف", "آیا از حذف این رکورد سوخت اطمینان دارید؟"):
            return
            
        try:
            # حذف از پایگاه داده
            query = "DELETE FROM fuel_transactions WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_fuel_id,))
            
            messagebox.showinfo("موفق", "رکورد سوخت با موفقیت حذف شد")
            self.current_fuel_id = None
            self.load_fuel()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف رکورد سوخت: {e}")
    
    def show_fuel_report(self):
        """نمایش گزارش سوخت"""
        dialog = tk.Toplevel()
        dialog.title("گزارش مصرف سوخت")
        dialog.geometry("900x700")
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="گزارش جامع مصرف سوخت",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # آمار کلی
        stats = self.get_fuel_statistics()
        
        stats_frame = ttk.LabelFrame(main_frame, text="آمار کلی", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        stats_info = f"""
کل تراکنش‌ها: {stats.get('total_transactions', 0)}
کل سوخت مصرفی: {stats.get('total_fuel', 0):,} لیتر
هزینه کل: {stats.get('total_cost', 0):,} تومان
میانگین قیمت هر لیتر: {stats.get('avg_price_per_liter', 0):,.0f} تومان
        """
        
        ttk.Label(stats_frame, text=stats_info.strip(), font=('Tahoma', 10)).pack(anchor='w')
        
        # آمار خودروها
        vehicles_frame = ttk.LabelFrame(main_frame, text="مصرف سوخت خودروها", padding="10")
        vehicles_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # جدول آمار خودروها
        columns = ['خودرو', 'تعداد تراکنش', 'کل سوخت', 'هزینه کل', 'میانگین مصرف']
        vehicles_tree = ttk.Treeview(vehicles_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            vehicles_tree.heading(col, text=col)
            vehicles_tree.column(col, width=150, anchor='center')
            
        scrollbar = ttk.Scrollbar(vehicles_frame, orient=tk.VERTICAL, command=vehicles_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        vehicles_tree.configure(yscrollcommand=scrollbar.set)
        vehicles_tree.pack(fill=tk.BOTH, expand=True)
        
        # بارگذاری آمار خودروها
        consumption_stats = self.get_fuel_consumption_analysis()
        for vehicle in consumption_stats:
            vehicles_tree.insert('', 'end', values=(
                f"{vehicle['plate_number']} ({vehicle['brand']} {vehicle['model']})",
                vehicle.get('transactions_count', 0),
                f"{vehicle.get('total_fuel', 0):,} لیتر" if vehicle.get('total_fuel') else '0 لیتر',
                f"{vehicle.get('total_cost', 0):,} تومان" if vehicle.get('total_cost') else '0 تومان',
                f"{vehicle.get('avg_fuel_per_transaction', 0):,.1f} لیتر" if vehicle.get('avg_fuel_per_transaction') else '0 لیتر'
            ))
        
        # دکمه‌های عمل
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        export_btn = ttk.Button(button_frame, text="📊 صدور گزارش Excel",
                               command=lambda: self.export_fuel_report())
        export_btn.pack(side=tk.LEFT)
        
        close_btn = ttk.Button(button_frame, text="بستن",
                              command=dialog.destroy)
        close_btn.pack(side=tk.RIGHT)
    
    def export_fuel_report(self):
        """صدور گزارش Excel"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="ذخیره گزارش سوخت"
            )
            
            if filename:
                # دریافت تمام اطلاعات تراکنش‌های سوخت (بدون notes)
                query = """
                    SELECT 
                        v.plate_number as 'شماره پلاک',
                        v.brand || ' ' || v.model as 'خودرو',
                        f.transaction_date as 'تاریخ تراکنش',
                        f.fuel_type as 'نوع سوخت',
                        f.station_name as 'نام جایگاه',
                        f.liters as 'مقدار (لیتر)',
                        f.cost_per_liter as 'قیمت هر لیتر',
                        f.total_cost as 'هزینه کل'
                    FROM fuel_transactions f
                    JOIN vehicles v ON f.vehicle_id = v.id
                    ORDER BY f.transaction_date DESC
                """
                
                result = self.db_manager.execute_query(query)
                
                # ایجاد DataFrame
                import pandas as pd
                df = pd.DataFrame(result)
                
                # ذخیره در فایل Excel
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='گزارش سوخت', index=False)
                    
                    # آمار کلی
                    stats = self.get_fuel_statistics()
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='آمار کلی', index=False)
                    
                    # آمار مصرف خودروها
                    consumption_stats = self.get_fuel_consumption_analysis()
                    consumption_df = pd.DataFrame(consumption_stats)
                    consumption_df.to_excel(writer, sheet_name='آمار مصرف خودروها', index=False)
                
                messagebox.showinfo("موفق", "گزارش با موفقیت صادر شد")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
    
    def get_fuel_statistics(self):
        """دریافت آمار کلی سوخت"""
        try:
            query = """
                SELECT 
                    COUNT(*) as total_transactions,
                    COALESCE(SUM(liters), 0) as total_fuel,
                    COALESCE(SUM(total_cost), 0) as total_cost,
                    COALESCE(AVG(cost_per_liter), 0) as avg_price_per_liter
                FROM fuel_transactions
            """
            result = self.db_manager.execute_query(query)
            return result[0] if result else {}
        except Exception as e:
            return {}
            
    def get_fuel_consumption_analysis(self, vehicle_id=None):
        """تحلیل مصرف سوخت"""
        try:
            if vehicle_id:
                query = """
                    SELECT 
                        v.plate_number,
                        v.brand,
                        v.model,
                        COUNT(f.id) as transactions_count,
                        SUM(f.liters) as total_fuel,
                        SUM(f.total_cost) as total_cost,
                        AVG(f.liters) as avg_fuel_per_transaction,
                        AVG(f.cost_per_liter) as avg_price_per_liter
                    FROM vehicles v
                    LEFT JOIN fuel_transactions f ON v.id = f.vehicle_id
                    WHERE v.id = ?
                    GROUP BY v.id, v.plate_number, v.brand, v.model
                """
                result = self.db_manager.execute_query(query, (vehicle_id,))
            else:
                query = """
                    SELECT 
                        v.plate_number,
                        v.brand,
                        v.model,
                        COUNT(f.id) as transactions_count,
                        SUM(f.liters) as total_fuel,
                        SUM(f.total_cost) as total_cost,
                        AVG(f.liters) as avg_fuel_per_transaction,
                        AVG(f.cost_per_liter) as avg_price_per_liter
                    FROM vehicles v
                    LEFT JOIN fuel_transactions f ON v.id = f.vehicle_id
                    GROUP BY v.id, v.plate_number, v.brand, v.model
                    HAVING COUNT(f.id) > 0
                    ORDER BY total_fuel DESC
                """
                result = self.db_manager.execute_query(query)
                
            return result
        except Exception as e:
            return []
        
    def get_abnormal_consumption_alerts(self):
        """هشدارهای مصرف غیرعادی"""
        try:
            query = """
                SELECT 
                    v.plate_number,
                    v.brand,
                    v.model,
                    AVG(f.liters) as avg_consumption,
                    COUNT(f.id) as transactions_count
                FROM vehicles v
                JOIN fuel_transactions f ON v.id = f.vehicle_id
                WHERE f.transaction_date >= date('now', '-3 months')
                GROUP BY v.id, v.plate_number, v.brand, v.model
                HAVING avg_consumption > 50  # مصرف متوسط بیش از 50 لیتر
                ORDER BY avg_consumption DESC
            """
            return self.db_manager.execute_query(query)
        except Exception as e:
            return []
        
    def get_monthly_fuel_statistics(self):
        """آمار ماهانه سوخت"""
        try:
            query = """
                SELECT 
                    strftime('%Y-%m', transaction_date) as month,
                    COUNT(*) as transactions_count,
                    SUM(liters) as total_fuel,
                    SUM(total_cost) as total_cost,
                    AVG(cost_per_liter) as avg_price_per_liter
                FROM fuel_transactions
                WHERE transaction_date >= date('now', '-12 months')
                GROUP BY strftime('%Y-%m', transaction_date)
                ORDER BY month DESC
            """
            return self.db_manager.execute_query(query)
        except Exception as e:
            return []
    
    def get_persian_month(self, month):
        """تبدیل ماه میلادی به فارسی"""
        persian_months = {
            1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر", 5: "مرداد", 6: "شهریور",
            7: "مهر", 8: "آبان", 9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
        }
        return persian_months.get(month, "")
    
    def get_persian_month_by_number(self, month_number):
        """تبدیل شماره ماه شمسی به نام فارسی"""
        persian_months = {
            1: "فروردین", 2: "اردیبهشت", 3: "خرداد", 4: "تیر", 5: "مرداد", 6: "شهریور",
            7: "مهر", 8: "آبان", 9: "آذر", 10: "دی", 11: "بهمن", 12: "اسفند"
        }
        return persian_months.get(month_number, "")
            
    def on_fuel_select(self, event):
        """انتخاب سوخت"""
        selection = self.fuel_tree.selection()
        if selection:
            item = self.fuel_tree.item(selection[0])
            plate_info = item['values'][0]
            plate_number = plate_info.split(' ')[0]
            transaction_date_display = item['values'][1]
            
            # پیدا کردن ID سوخت
            for fuel in self.fuel_data:
                fuel_date_jalali = self.convert_gregorian_to_jalali_display(fuel['transaction_date'])
                if fuel['plate_number'] == plate_number and fuel_date_jalali == transaction_date_display:
                    self.current_fuel_id = fuel['id']
                    break
