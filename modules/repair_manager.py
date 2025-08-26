#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت تعمیرات و خرابی‌ها - نسخه کامل و نهایی (اصلاح شده)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
from utils.jalali_date import JalaliDate
from utils.jalali_date_picker import JalaliDatePicker
from utils.file_manager import FileManager, DocumentViewer


class RepairManager:
    """مدیریت تعمیرات و خرابی‌ها"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.repairs_data = []
        self.current_repair_id = None
        self.file_manager = FileManager(db_manager)
        self.document_viewer = DocumentViewer(self.file_manager)
        self.available_columns = self.check_table_columns()
        
    def check_table_columns(self):
        """بررسی ستون‌های موجود در جدول repairs"""
        try:
            # دریافت ساختار جدول
            result = self.db_manager.execute_query("PRAGMA table_info(repairs)")
            available_columns = [row['name'] for row in result]
            print(f"Available columns in repairs table: {available_columns}")
            return available_columns
        except:
            # در صورت عدم دسترسی، ستون‌های حداقلی را برمی‌گرداند
            return ['id', 'vehicle_id', 'breakdown_date', 'problem_type', 'priority', 'status']
        
    def create_date_picker_field(self, parent, label_text, date_var, row):
        """ایجاد فیلد انتخابگر تاریخ"""
        ttk.Label(parent, text=label_text).grid(row=row, column=1, sticky='e', padx=5, pady=5)
        
        date_picker = JalaliDatePicker(parent)
        date_frame = date_picker.create_date_entry(parent, date_var)
        date_frame.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        
        return date_frame
        
    def create_repair_management(self, parent):
        """ایجاد رابط مدیریت تعمیرات"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت تعمیرات و خرابی‌ها",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات
        add_btn = ttk.Button(buttons_frame, text="➕ ثبت خرابی جدید",
                            command=self.show_add_repair_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_repair,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_repair,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه مدیریت اسناد
        documents_btn = ttk.Button(buttons_frame, text="📁 اسناد",
                                  command=self.show_repair_documents,
                                  style="Info.TButton")
        documents_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه گزارش
        report_btn = ttk.Button(buttons_frame, text="📊 گزارش",
                               command=self.show_repair_report,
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
        search_entry.bind('<KeyRelease>', self.filter_repairs)
        
        # فیلتر وضعیت
        ttk.Label(search_frame, text="وضعیت:").pack(side=tk.RIGHT, padx=(10, 5))
        self.status_filter = tk.StringVar(value="همه")
        status_combo = ttk.Combobox(search_frame, textvariable=self.status_filter,
                                   values=["همه", "در انتظار", "در حال تعمیر", "تکمیل شده"],
                                   state="readonly", width=15)
        status_combo.pack(side=tk.RIGHT, padx=5)
        status_combo.bind('<<ComboboxSelected>>', self.filter_repairs)
        
        # فیلتر اولویت
        ttk.Label(search_frame, text="اولویت:").pack(side=tk.RIGHT, padx=(10, 5))
        self.priority_filter = tk.StringVar(value="همه")
        priority_combo = ttk.Combobox(search_frame, textvariable=self.priority_filter,
                                     values=["همه", "فوری", "عادی", "غیرضروری"],
                                     state="readonly", width=15)
        priority_combo.pack(side=tk.RIGHT, padx=5)
        priority_combo.bind('<<ComboboxSelected>>', self.filter_repairs)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول تعمیرات
        base_columns = ['خودرو', 'تاریخ خرابی', 'نوع مشکل', 'اولویت', 'وضعیت']
        optional_columns = []
        
        if 'total_cost' in self.available_columns:
            optional_columns.append('هزینه کل')
        if 'workshop_name' in self.available_columns:
            optional_columns.append('تعمیرگاه')
        if 'breakdown_location' in self.available_columns:
            optional_columns.append('محل خرابی')
        
        columns = base_columns + optional_columns
        self.repairs_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        column_widths = {
            'خودرو': 180,
            'تاریخ خرابی': 100,
            'نوع مشکل': 120,
            'اولویت': 80,
            'وضعیت': 100,
            'هزینه کل': 120,
            'تعمیرگاه': 130,
            'محل خرابی': 120
        }
        
        for col in columns:
            self.repairs_tree.heading(col, text=col)
            self.repairs_tree.column(col, width=column_widths.get(col, 120), anchor='center')
            
        # نوار اسکرول
        scrollbar_v = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.repairs_tree.yview)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.repairs_tree.configure(yscrollcommand=scrollbar_v.set)
        
        scrollbar_h = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.repairs_tree.xview)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.repairs_tree.configure(xscrollcommand=scrollbar_h.set)
        
        self.repairs_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.repairs_tree.bind('<<TreeviewSelect>>', self.on_repair_select)
        self.repairs_tree.bind('<Double-1>', self.edit_selected_repair)
        
        # بارگذاری داده‌ها
        self.load_repairs()
        
    def build_select_query(self):
        """ساخت query بر اساس ستون‌های موجود"""
        # ستون‌های اصلی
        base_fields = [
            'r.id', 'r.vehicle_id', 'r.breakdown_date', 'r.problem_type', 
            'r.priority', 'r.status'
        ]
        
        # ستون‌های اختیاری
        optional_fields = []
        
        if 'problem_description' in self.available_columns:
            optional_fields.append('r.problem_description')
        if 'breakdown_location' in self.available_columns:
            optional_fields.append('r.breakdown_location')
        if 'reporting_driver_id' in self.available_columns:
            optional_fields.append('r.reporting_driver_id')
        if 'workshop_name' in self.available_columns:
            optional_fields.append('r.workshop_name')
        if 'entry_date' in self.available_columns:
            optional_fields.append('r.entry_date')
        if 'exit_date' in self.available_columns:
            optional_fields.append('r.exit_date')
        if 'labor_cost' in self.available_columns:
            optional_fields.append('r.labor_cost')
        if 'parts_cost' in self.available_columns:
            optional_fields.append('r.parts_cost')
        if 'total_cost' in self.available_columns:
            optional_fields.append('r.total_cost')
        if 'mechanic_name' in self.available_columns:
            optional_fields.append('r.mechanic_name')
        if 'warranty_months' in self.available_columns:
            optional_fields.append('r.warranty_months')
        
        # ترکیب تمام فیلدها
        all_fields = base_fields + optional_fields
        
        # ساخت query
        query = f"""
            SELECT {', '.join(all_fields)}, v.plate_number, v.brand, v.model, 
                   COALESCE(d.first_name || ' ' || d.last_name, '') as driver_name
            FROM repairs r
            JOIN vehicles v ON r.vehicle_id = v.id
            LEFT JOIN drivers d ON r.reporting_driver_id = d.id
            ORDER BY r.breakdown_date DESC
        """
        
        return query
        
    def load_repairs(self):
        """بارگذاری لیست تعمیرات"""
        # پاک کردن جدول
        for item in self.repairs_tree.get_children():
            self.repairs_tree.delete(item)
            
        try:
            # دریافت داده‌ها با query ایمن
            query = self.build_select_query()
            self.repairs_data = self.db_manager.execute_query(query)
            
            # اضافه کردن به جدول
            for repair in self.repairs_data:
                # رنگ‌بندی بر اساس اولویت
                tag = ''
                if repair.get('priority') == 'فوری':
                    tag = 'urgent'
                elif repair.get('priority') == 'غیرضروری':
                    tag = 'low'
                
                # ساخت مقادیر ستون‌ها
                values = [
                    f"{repair['plate_number']} ({repair['brand']} {repair['model']})",
                    repair.get('breakdown_date', ''),
                    repair.get('problem_type', ''),
                    repair.get('priority', ''),
                    repair.get('status', '')
                ]
                
                # اضافه کردن ستون‌های اختیاری
                if 'total_cost' in self.available_columns:
                    total_cost = repair.get('total_cost', 0) or 0
                    values.append(f"{total_cost:,} تومان" if total_cost > 0 else '-')
                
                if 'workshop_name' in self.available_columns:
                    values.append(repair.get('workshop_name', '') or '-')
                    
                if 'breakdown_location' in self.available_columns:
                    values.append(repair.get('breakdown_location', '') or '-')
                
                item = self.repairs_tree.insert('', 'end', values=values, tags=(tag,) if tag else ())
            
            # تنظیم رنگ‌ها
            self.repairs_tree.tag_configure('urgent', background='#ffebee')
            self.repairs_tree.tag_configure('low', background='#f3e5f5')
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری تعمیرات: {e}")
            
    def filter_repairs(self, event=None):
        """فیلتر کردن تعمیرات"""
        search_term = self.search_var.get().lower()
        status_filter = self.status_filter.get()
        priority_filter = self.priority_filter.get()
        
        # پاک کردن جدول
        for item in self.repairs_tree.get_children():
            self.repairs_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for repair in self.repairs_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{repair.get('plate_number', '')} {repair.get('brand', '')} {repair.get('model', '')} {repair.get('problem_type', '')} {repair.get('workshop_name', '') or ''} {repair.get('breakdown_location', '') or ''}".lower()
                if search_term not in searchable_text:
                    continue
                    
            # فیلتر وضعیت
            if status_filter != "همه" and repair.get('status') != status_filter:
                continue
                
            # فیلتر اولویت
            if priority_filter != "همه" and repair.get('priority') != priority_filter:
                continue
                
            # رنگ‌بندی بر اساس اولویت
            tag = ''
            if repair.get('priority') == 'فوری':
                tag = 'urgent'
            elif repair.get('priority') == 'غیرضروری':
                tag = 'low'
            
            # ساخت مقادیر ستون‌ها
            values = [
                f"{repair['plate_number']} ({repair['brand']} {repair['model']})",
                repair.get('breakdown_date', ''),
                repair.get('problem_type', ''),
                repair.get('priority', ''),
                repair.get('status', '')
            ]
            
            # اضافه کردن ستون‌های اختیاری
            if 'total_cost' in self.available_columns:
                total_cost = repair.get('total_cost', 0) or 0
                values.append(f"{total_cost:,} تومان" if total_cost > 0 else '-')
            
            if 'workshop_name' in self.available_columns:
                values.append(repair.get('workshop_name', '') or '-')
                
            if 'breakdown_location' in self.available_columns:
                values.append(repair.get('breakdown_location', '') or '-')
                
            # اضافه کردن به جدول
            self.repairs_tree.insert('', 'end', values=values, tags=(tag,) if tag else ())
            
        # تنظیم رنگ‌ها
        self.repairs_tree.tag_configure('urgent', background='#ffebee')
        self.repairs_tree.tag_configure('low', background='#f3e5f5')
            
    def on_repair_select(self, event):
        """انتخاب تعمیر"""
        selection = self.repairs_tree.selection()
        if selection:
            item = self.repairs_tree.item(selection[0])
            plate_info = item['values'][0]
            plate_number = plate_info.split(' ')[0]
            breakdown_date = item['values'][1]
            
            # پیدا کردن ID تعمیر
            for repair in self.repairs_data:
                if (repair.get('plate_number') == plate_number and 
                    repair.get('breakdown_date') == breakdown_date):
                    self.current_repair_id = repair.get('id')
                    break
                    
    def show_add_repair_dialog(self):
        """نمایش پنجره ثبت خرابی جدید"""
        dialog = tk.Toplevel()
        dialog.title("ثبت خرابی جدید")
        dialog.geometry("700x650")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="اطلاعات خرابی جدید",
                               font=('Tahoma', 12, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar()
        breakdown_date_var = tk.StringVar()
        problem_type_var = tk.StringVar()  # فیلد دستی
        priority_var = tk.StringVar(value="عادی")
        description_var = tk.StringVar()
        location_var = tk.StringVar()
        driver_var = tk.StringVar()
        workshop_var = tk.StringVar()
        entry_date_var = tk.StringVar()
        exit_date_var = tk.StringVar()
        labor_cost_var = tk.StringVar()
        parts_cost_var = tk.StringVar()
        mechanic_var = tk.StringVar()
        warranty_var = tk.StringVar()
        
        row = 0
        
        # خودرو
        ttk.Label(form_frame, text="خودرو *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        vehicle_combo = ttk.Combobox(form_frame, textvariable=vehicle_var, 
                                   values=self.get_vehicles_list(), state="readonly", width=35)
        vehicle_combo.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # تاریخ خرابی - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ خرابی *", breakdown_date_var, row)
        row += 1
        
        # نوع مشکل - فیلد دستی
        ttk.Label(form_frame, text="نوع مشکل *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=problem_type_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        ttk.Label(form_frame, text="مثال: مشکل موتور، ترمز، گیربکس و...", font=('Tahoma', 8), foreground='gray').grid(row=row, column=0, sticky='w', padx=(5, 0), pady=(30, 0))
        row += 1
        
        # اولویت
        ttk.Label(form_frame, text="اولویت *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        priority_combo = ttk.Combobox(form_frame, textvariable=priority_var,
                                    values=["فوری", "عادی", "غیرضروری"], state="readonly", width=35)
        priority_combo.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # شرح مشکل (problem_description) - الزامی
        if 'problem_description' in self.available_columns:
            ttk.Label(form_frame, text="شرح مشکل *").grid(row=row, column=1, sticky='ne', padx=5, pady=5)
            
            desc_frame = ttk.Frame(form_frame)
            desc_frame.grid(row=row, column=0, sticky='w', padx=5, pady=5)
            
            desc_widget = tk.Text(desc_frame, height=3, width=35, wrap=tk.WORD)
            desc_scrollbar = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=desc_widget.yview)
            desc_widget.configure(yscrollcommand=desc_scrollbar.set)
            
            desc_widget.pack(side=tk.LEFT)
            desc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            desc_widget.insert("1.0", "شرح مشکل را وارد کنید")
            description_var.text_widget = desc_widget
            row += 1
        
        # محل خرابی (breakdown_location)
        if 'breakdown_location' in self.available_columns:
            ttk.Label(form_frame, text="محل خرابی").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=location_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # راننده گزارش‌دهنده
        if 'reporting_driver_id' in self.available_columns:
            ttk.Label(form_frame, text="راننده گزارش‌دهنده").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            driver_combo = ttk.Combobox(form_frame, textvariable=driver_var,
                                      values=self.get_drivers_list(), state="readonly", width=35)
            driver_combo.grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # نام تعمیرگاه
        if 'workshop_name' in self.available_columns:
            ttk.Label(form_frame, text="نام تعمیرگاه").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=workshop_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # تاریخ ورود به تعمیرگاه
        if 'entry_date' in self.available_columns:
            self.create_date_picker_field(form_frame, "تاریخ ورود به تعمیرگاه", entry_date_var, row)
            row += 1
        
        # تاریخ خروج از تعمیرگاه
        if 'exit_date' in self.available_columns:
            self.create_date_picker_field(form_frame, "تاریخ خروج از تعمیرگاه", exit_date_var, row)
            row += 1
        
        # هزینه کارکرد
        if 'labor_cost' in self.available_columns:
            ttk.Label(form_frame, text="هزینه کارکرد (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=labor_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # هزینه قطعات
        if 'parts_cost' in self.available_columns:
            ttk.Label(form_frame, text="هزینه قطعات (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=parts_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # نام تعمیرکار
        if 'mechanic_name' in self.available_columns:
            ttk.Label(form_frame, text="نام تعمیرکار").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=mechanic_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # گارانتی (warranty_months)
        if 'warranty_months' in self.available_columns:
            ttk.Label(form_frame, text="گارانتی (ماه)").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=warranty_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره",
                             command=lambda: self.save_repair(dialog, {
                                 'vehicle_plate': vehicle_var.get(),
                                 'breakdown_date': breakdown_date_var.get(),
                                 'problem_type': problem_type_var.get(),
                                 'priority': priority_var.get(),
                                 'description': description_var.text_widget.get("1.0", tk.END).strip() if hasattr(description_var, 'text_widget') else '',
                                 'location': location_var.get(),
                                 'driver_name': driver_var.get(),
                                 'workshop_name': workshop_var.get(),
                                 'entry_date': entry_date_var.get(),
                                 'exit_date': exit_date_var.get(),
                                 'labor_cost': labor_cost_var.get(),
                                 'parts_cost': parts_cost_var.get(),
                                 'mechanic_name': mechanic_var.get(),
                                 'warranty': warranty_var.get()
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
            query = "SELECT plate_number, brand, model FROM vehicles ORDER BY plate_number"
            result = self.db_manager.execute_query(query)
            return [f"{row['plate_number']} ({row['brand']} {row['model']})" for row in result]
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت لیست خودروها: {e}")
            return []
        
    def get_drivers_list(self):
        """دریافت لیست رانندگان"""
        try:
            query = "SELECT first_name, last_name FROM drivers ORDER BY first_name"
            result = self.db_manager.execute_query(query)
            return [f"{row['first_name']} {row['last_name']}" for row in result]
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت لیست رانندگان: {e}")
            return []
        
    def build_insert_query(self, repair_data):
        """ساخت query درج بر اساس ستون‌های موجود"""
        # فیلدهای اصلی
        fields = ['vehicle_id', 'breakdown_date', 'problem_type', 'priority', 'status']
        values = [
            repair_data.get('vehicle_id'),
            repair_data.get('breakdown_date'),
            repair_data.get('problem_type'),
            repair_data.get('priority', 'عادی'),
            repair_data.get('status', 'در انتظار')
        ]
        placeholders = ['?' for _ in fields]
        
        # اضافه کردن فیلدهای اختیاری
        # problem_description همیشه باید مقدار داشته باشد (NOT NULL)
        if 'problem_description' in self.available_columns:
            fields.append('problem_description')
            description_value = repair_data.get('description', '').strip()
            if not description_value:
                description_value = 'بدون شرح'  # مقدار پیش‌فرض
            values.append(description_value)
            placeholders.append('?')
            
        if 'breakdown_location' in self.available_columns and repair_data.get('location'):
            fields.append('breakdown_location')
            values.append(repair_data.get('location'))
            placeholders.append('?')
            
        if 'reporting_driver_id' in self.available_columns and repair_data.get('driver_id'):
            fields.append('reporting_driver_id')
            values.append(repair_data.get('driver_id'))
            placeholders.append('?')
            
        if 'workshop_name' in self.available_columns and repair_data.get('workshop_name'):
            fields.append('workshop_name')
            values.append(repair_data.get('workshop_name'))
            placeholders.append('?')
            
        if 'entry_date' in self.available_columns and repair_data.get('entry_date'):
            fields.append('entry_date')
            values.append(repair_data.get('entry_date'))
            placeholders.append('?')
            
        if 'exit_date' in self.available_columns and repair_data.get('exit_date'):
            fields.append('exit_date')
            values.append(repair_data.get('exit_date'))
            placeholders.append('?')
            
        if 'labor_cost' in self.available_columns and repair_data.get('labor_cost') is not None:
            fields.append('labor_cost')
            values.append(repair_data.get('labor_cost'))
            placeholders.append('?')
            
        if 'parts_cost' in self.available_columns and repair_data.get('parts_cost') is not None:
            fields.append('parts_cost')
            values.append(repair_data.get('parts_cost'))
            placeholders.append('?')
            
        if 'total_cost' in self.available_columns and repair_data.get('total_cost') is not None:
            fields.append('total_cost')
            values.append(repair_data.get('total_cost'))
            placeholders.append('?')
            
        if 'mechanic_name' in self.available_columns and repair_data.get('mechanic_name'):
            fields.append('mechanic_name')
            values.append(repair_data.get('mechanic_name'))
            placeholders.append('?')
            
        if 'warranty_months' in self.available_columns and repair_data.get('warranty') is not None:
            fields.append('warranty_months')
            values.append(repair_data.get('warranty'))
            placeholders.append('?')
        
        # ساخت query
        query = f"INSERT INTO repairs ({', '.join(fields)}) VALUES ({', '.join(placeholders)})"
        
        return query, values
        
    def save_repair(self, dialog, repair_data):
        """ذخیره خرابی جدید"""
        # اعتبارسنجی
        if not repair_data.get('vehicle_plate'):
            messagebox.showerror("خطا", "انتخاب خودرو الزامی است")
            return
            
        if not repair_data.get('breakdown_date'):
            messagebox.showerror("خطا", "تاریخ خرابی الزامی است")
            return
            
        if not repair_data.get('problem_type'):
            messagebox.showerror("خطا", "نوع مشکل الزامی است")
            return
            
        try:
            # استخراج شماره پلاک
            plate_number = repair_data['vehicle_plate'].split(' ')[0]
            
            # پیدا کردن ID خودرو
            vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
            vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
            
            if not vehicle_result:
                messagebox.showerror("خطا", "خودرو یافت نشد")
                return
                
            vehicle_id = vehicle_result[0]['id']
            
            # پیدا کردن ID راننده (اگر نیاز باشد)
            driver_id = None
            if 'reporting_driver_id' in self.available_columns and repair_data.get('driver_name'):
                driver_name_parts = repair_data['driver_name'].split(' ')
                if len(driver_name_parts) >= 2:
                    try:
                        driver_query = "SELECT id FROM drivers WHERE first_name = ? AND last_name = ?"
                        driver_result = self.db_manager.execute_query(driver_query, (driver_name_parts[0], driver_name_parts[1]))
                        if driver_result:
                            driver_id = driver_result[0]['id']
                    except:
                        pass
            
            # تبدیل هزینه‌ها به عدد
            labor_cost = None
            parts_cost = None
            total_cost = None
            
            if repair_data.get('labor_cost'):
                try:
                    labor_cost = float(str(repair_data['labor_cost']).replace(',', ''))
                except:
                    messagebox.showerror("خطا", "هزینه کارکرد معتبر نیست")
                    return
                    
            if repair_data.get('parts_cost'):
                try:
                    parts_cost = float(str(repair_data['parts_cost']).replace(',', ''))
                except:
                    messagebox.showerror("خطا", "هزینه قطعات معتبر نیست")
                    return
            
            if labor_cost is not None or parts_cost is not None:
                total_cost = (labor_cost or 0) + (parts_cost or 0)
            
            # تعیین وضعیت
            status = "در انتظار"
            if repair_data.get('entry_date'):
                status = "در حال تعمیر"
            if repair_data.get('exit_date'):
                status = "تکمیل شده"
            
            # تبدیل warranty به عدد
            warranty = None
            if repair_data.get('warranty'):
                try:
                    warranty = int(repair_data['warranty'])
                except:
                    pass
            
            # آماده‌سازی داده‌ها - مدیریت NOT NULL برای problem_description
            description_value = repair_data.get('description', '').strip()
            if not description_value and 'problem_description' in self.available_columns:
                description_value = 'بدون شرح'  # مقدار پیش‌فرض
            
            processed_data = {
                'vehicle_id': vehicle_id,
                'breakdown_date': repair_data.get('breakdown_date'),
                'problem_type': repair_data.get('problem_type'),
                'priority': repair_data.get('priority', 'عادی'),
                'status': status,
                'description': description_value,
                'location': repair_data.get('location', ''),
                'driver_id': driver_id,
                'workshop_name': repair_data.get('workshop_name'),
                'entry_date': repair_data.get('entry_date') or None,
                'exit_date': repair_data.get('exit_date') or None,
                'labor_cost': labor_cost,
                'parts_cost': parts_cost,
                'total_cost': total_cost,
                'mechanic_name': repair_data.get('mechanic_name'),
                'warranty': warranty
            }
            
            # ساخت و اجرای query
            query, values = self.build_insert_query(processed_data)
            self.db_manager.execute_insert(query, values)
            
            messagebox.showinfo("موفق", "خرابی با موفقیت ثبت شد")
            dialog.destroy()
            self.load_repairs()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت خرابی: {e}")
            
    def edit_selected_repair(self):
        """ویرایش تعمیر انتخاب شده"""
        if not self.current_repair_id:
            messagebox.showwarning("هشدار", "لطفاً یک تعمیر انتخاب کنید")
            return
            
        try:
            # دریافت اطلاعات تعمیر
            base_query = self.build_select_query()
            query = base_query.replace("ORDER BY r.breakdown_date DESC", "WHERE r.id = ?")
            result = self.db_manager.execute_query(query, (self.current_repair_id,))
            
            if not result:
                messagebox.showerror("خطا", "تعمیر یافت نشد")
                return
                
            repair = result[0]
            self.show_edit_repair_dialog(repair)
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت اطلاعات تعمیر: {e}")
        
    def show_edit_repair_dialog(self, repair):
        """نمایش پنجره ویرایش تعمیر"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش تعمیر")
        dialog.geometry("700x650")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text=f"ویرایش تعمیر {repair.get('plate_number', '')}",
                               font=('Tahoma', 12, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar(value=f"{repair.get('plate_number', '')} ({repair.get('brand', '')} {repair.get('model', '')})")
        breakdown_date_var = tk.StringVar(value=repair.get('breakdown_date', ''))
        problem_type_var = tk.StringVar(value=repair.get('problem_type', ''))
        priority_var = tk.StringVar(value=repair.get('priority', 'عادی'))
        status_var = tk.StringVar(value=repair.get('status', 'در انتظار'))
        description_var = tk.StringVar()
        location_var = tk.StringVar(value=repair.get('breakdown_location', ''))
        driver_var = tk.StringVar(value=repair.get('driver_name', ''))
        workshop_var = tk.StringVar(value=repair.get('workshop_name', ''))
        entry_date_var = tk.StringVar(value=repair.get('entry_date', ''))
        exit_date_var = tk.StringVar(value=repair.get('exit_date', ''))
        labor_cost_var = tk.StringVar(value=str(repair.get('labor_cost', '')) if repair.get('labor_cost') else '')
        parts_cost_var = tk.StringVar(value=str(repair.get('parts_cost', '')) if repair.get('parts_cost') else '')
        mechanic_var = tk.StringVar(value=repair.get('mechanic_name', ''))
        warranty_var = tk.StringVar(value=str(repair.get('warranty_months', '')) if repair.get('warranty_months') else '')
        
        row = 0
        
        # خودرو (غیرقابل ویرایش)
        ttk.Label(form_frame, text="خودرو").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        vehicle_entry = ttk.Entry(form_frame, textvariable=vehicle_var, width=38, state='readonly')
        vehicle_entry.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # تاریخ خرابی
        self.create_date_picker_field(form_frame, "تاریخ خرابی *", breakdown_date_var, row)
        row += 1
        
        # نوع مشکل - فیلد دستی
        ttk.Label(form_frame, text="نوع مشکل *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        ttk.Entry(form_frame, textvariable=problem_type_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
        ttk.Label(form_frame, text="مثال: مشکل موتور، ترمز، گیربکس و...", font=('Tahoma', 8), foreground='gray').grid(row=row, column=0, sticky='w', padx=(5, 0), pady=(30, 0))
        row += 1
        
        # اولویت
        ttk.Label(form_frame, text="اولویت *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        priority_combo = ttk.Combobox(form_frame, textvariable=priority_var,
                                    values=["فوری", "عادی", "غیرضروری"], state="readonly", width=35)
        priority_combo.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # وضعیت
        ttk.Label(form_frame, text="وضعیت *").grid(row=row, column=1, sticky='e', padx=5, pady=5)
        status_combo = ttk.Combobox(form_frame, textvariable=status_var,
                                  values=["در انتظار", "در حال تعمیر", "تکمیل شده"], state="readonly", width=35)
        status_combo.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        row += 1
        
        # شرح مشکل (problem_description) - الزامی
        if 'problem_description' in self.available_columns:
            ttk.Label(form_frame, text="شرح مشکل *").grid(row=row, column=1, sticky='ne', padx=5, pady=5)
            
            desc_frame = ttk.Frame(form_frame)
            desc_frame.grid(row=row, column=0, sticky='w', padx=5, pady=5)
            
            desc_widget = tk.Text(desc_frame, height=3, width=35, wrap=tk.WORD)
            desc_scrollbar = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=desc_widget.yview)
            desc_widget.configure(yscrollcommand=desc_scrollbar.set)
            
            desc_widget.pack(side=tk.LEFT)
            desc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # پر کردن محتوا
            current_description = repair.get('problem_description', '')
            if current_description:
                desc_widget.insert("1.0", current_description)
            else:
                desc_widget.insert("1.0", "شرح مشکل را وارد کنید")
            
            description_var.text_widget = desc_widget
            row += 1
        
        # محل خرابی (breakdown_location)
        if 'breakdown_location' in self.available_columns:
            ttk.Label(form_frame, text="محل خرابی").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=location_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # راننده گزارش‌دهنده
        if 'reporting_driver_id' in self.available_columns:
            ttk.Label(form_frame, text="راننده گزارش‌دهنده").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            driver_combo = ttk.Combobox(form_frame, textvariable=driver_var,
                                      values=self.get_drivers_list(), state="readonly", width=35)
            driver_combo.grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # نام تعمیرگاه
        if 'workshop_name' in self.available_columns:
            ttk.Label(form_frame, text="نام تعمیرگاه").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=workshop_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # تاریخ ورود به تعمیرگاه
        if 'entry_date' in self.available_columns:
            self.create_date_picker_field(form_frame, "تاریخ ورود به تعمیرگاه", entry_date_var, row)
            row += 1
        
        # تاریخ خروج از تعمیرگاه
        if 'exit_date' in self.available_columns:
            self.create_date_picker_field(form_frame, "تاریخ خروج از تعمیرگاه", exit_date_var, row)
            row += 1
        
        # هزینه کارکرد
        if 'labor_cost' in self.available_columns:
            ttk.Label(form_frame, text="هزینه کارکرد (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=labor_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # هزینه قطعات
        if 'parts_cost' in self.available_columns:
            ttk.Label(form_frame, text="هزینه قطعات (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=parts_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # نام تعمیرکار
        if 'mechanic_name' in self.available_columns:
            ttk.Label(form_frame, text="نام تعمیرکار").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=mechanic_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
        
        # گارانتی (warranty_months)
        if 'warranty_months' in self.available_columns:
            ttk.Label(form_frame, text="گارانتی (ماه)").grid(row=row, column=1, sticky='e', padx=5, pady=5)
            ttk.Entry(form_frame, textvariable=warranty_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=5)
            row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره تغییرات",
                             command=lambda: self.update_repair(dialog, {
                                 'breakdown_date': breakdown_date_var.get(),
                                 'problem_type': problem_type_var.get(),
                                 'priority': priority_var.get(),
                                 'status': status_var.get(),
                                 'description': description_var.text_widget.get("1.0", tk.END).strip() if hasattr(description_var, 'text_widget') else '',
                                 'location': location_var.get(),
                                 'driver_name': driver_var.get(),
                                 'workshop_name': workshop_var.get(),
                                 'entry_date': entry_date_var.get(),
                                 'exit_date': exit_date_var.get(),
                                 'labor_cost': labor_cost_var.get(),
                                 'parts_cost': parts_cost_var.get(),
                                 'mechanic_name': mechanic_var.get(),
                                 'warranty': warranty_var.get()
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
    def build_update_query(self, repair_data):
        """ساخت query بروزرسانی بر اساس ستون‌های موجود"""
        # فیلدهای اصلی
        set_fields = [
            'breakdown_date = ?',
            'problem_type = ?',
            'priority = ?',
            'status = ?'
        ]
        values = [
            repair_data.get('breakdown_date'),
            repair_data.get('problem_type'),
            repair_data.get('priority', 'عادی'),
            repair_data.get('status', 'در انتظار')
        ]
        
        # اضافه کردن فیلدهای اختیاری
        if 'problem_description' in self.available_columns:
            set_fields.append('problem_description = ?')
            description_value = repair_data.get('description', '').strip()
            if not description_value:
                description_value = 'بدون شرح'  # مقدار پیش‌فرض
            values.append(description_value)
            
        if 'breakdown_location' in self.available_columns:
            set_fields.append('breakdown_location = ?')
            values.append(repair_data.get('location', ''))
            
        if 'reporting_driver_id' in self.available_columns:
            set_fields.append('reporting_driver_id = ?')
            values.append(repair_data.get('driver_id'))
            
        if 'workshop_name' in self.available_columns:
            set_fields.append('workshop_name = ?')
            values.append(repair_data.get('workshop_name'))
            
        if 'entry_date' in self.available_columns:
            set_fields.append('entry_date = ?')
            values.append(repair_data.get('entry_date'))
            
        if 'exit_date' in self.available_columns:
            set_fields.append('exit_date = ?')
            values.append(repair_data.get('exit_date'))
            
        if 'labor_cost' in self.available_columns:
            set_fields.append('labor_cost = ?')
            values.append(repair_data.get('labor_cost'))
            
        if 'parts_cost' in self.available_columns:
            set_fields.append('parts_cost = ?')
            values.append(repair_data.get('parts_cost'))
            
        if 'total_cost' in self.available_columns:
            set_fields.append('total_cost = ?')
            values.append(repair_data.get('total_cost'))
            
        if 'mechanic_name' in self.available_columns:
            set_fields.append('mechanic_name = ?')
            values.append(repair_data.get('mechanic_name'))
            
        if 'warranty_months' in self.available_columns:
            set_fields.append('warranty_months = ?')
            values.append(repair_data.get('warranty'))
        
        # ساخت query
        query = f"UPDATE repairs SET {', '.join(set_fields)} WHERE id = ?"
        values.append(self.current_repair_id)
        
        return query, values
        
    def update_repair(self, dialog, repair_data):
        """به‌روزرسانی تعمیر"""
        # اعتبارسنجی
        if not repair_data.get('breakdown_date'):
            messagebox.showerror("خطا", "تاریخ خرابی الزامی است")
            return
            
        if not repair_data.get('problem_type'):
            messagebox.showerror("خطا", "نوع مشکل الزامی است")
            return
            
        try:
            # پیدا کردن ID راننده
            driver_id = None
            if 'reporting_driver_id' in self.available_columns and repair_data.get('driver_name'):
                driver_name_parts = repair_data['driver_name'].split(' ')
                if len(driver_name_parts) >= 2:
                    try:
                        driver_query = "SELECT id FROM drivers WHERE first_name = ? AND last_name = ?"
                        driver_result = self.db_manager.execute_query(driver_query, (driver_name_parts[0], driver_name_parts[1]))
                        if driver_result:
                            driver_id = driver_result[0]['id']
                    except:
                        pass
            
            # تبدیل هزینه‌ها به عدد
            labor_cost = None
            parts_cost = None
            total_cost = None
            
            if repair_data.get('labor_cost'):
                try:
                    labor_cost = float(str(repair_data['labor_cost']).replace(',', ''))
                except:
                    messagebox.showerror("خطا", "هزینه کارکرد معتبر نیست")
                    return
                    
            if repair_data.get('parts_cost'):
                try:
                    parts_cost = float(str(repair_data['parts_cost']).replace(',', ''))
                except:
                    messagebox.showerror("خطا", "هزینه قطعات معتبر نیست")
                    return
            
            if labor_cost is not None or parts_cost is not None:
                total_cost = (labor_cost or 0) + (parts_cost or 0)
            
            # تبدیل warranty به عدد
            warranty = None
            if repair_data.get('warranty'):
                try:
                    warranty = int(repair_data['warranty'])
                except:
                    pass
            
            # آماده‌سازی داده‌ها - مدیریت NOT NULL برای problem_description
            description_value = repair_data.get('description', '').strip()
            if not description_value and 'problem_description' in self.available_columns:
                description_value = 'بدون شرح'
            
            processed_data = {
                'breakdown_date': repair_data.get('breakdown_date'),
                'problem_type': repair_data.get('problem_type'),
                'priority': repair_data.get('priority', 'عادی'),
                'status': repair_data.get('status', 'در انتظار'),
                'description': description_value,
                'location': repair_data.get('location', ''),
                'driver_id': driver_id,
                'workshop_name': repair_data.get('workshop_name'),
                'entry_date': repair_data.get('entry_date') or None,
                'exit_date': repair_data.get('exit_date') or None,
                'labor_cost': labor_cost,
                'parts_cost': parts_cost,
                'total_cost': total_cost,
                'mechanic_name': repair_data.get('mechanic_name'),
                'warranty': warranty
            }
            
            # ساخت و اجرای query
            query, values = self.build_update_query(processed_data)
            self.db_manager.execute_update(query, values)
            
            messagebox.showinfo("موفق", "تعمیر با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_repairs()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی تعمیر: {e}")
            
    def delete_selected_repair(self):
        """حذف تعمیر انتخاب شده"""
        if not self.current_repair_id:
            messagebox.showwarning("هشدار", "لطفاً یک تعمیر انتخاب کنید")
            return
        
        try:
            # دریافت اطلاعات تعمیر برای تأیید
            query = """
                SELECT r.problem_type, r.breakdown_date, v.plate_number
                FROM repairs r
                JOIN vehicles v ON r.vehicle_id = v.id
                WHERE r.id = ?
            """
            result = self.db_manager.execute_query(query, (self.current_repair_id,))
            
            if not result:
                messagebox.showerror("خطا", "تعمیر یافت نشد")
                return
                
            repair = result[0]
            
            # تأیید حذف
            confirmation_text = f"آیا از حذف تعمیر زیر اطمینان دارید؟\n\n"
            confirmation_text += f"خودرو: {repair.get('plate_number', '')}\n"
            confirmation_text += f"نوع مشکل: {repair.get('problem_type', '')}\n"
            confirmation_text += f"تاریخ خرابی: {repair.get('breakdown_date', '')}"
            
            if not messagebox.askyesno("تأیید حذف", confirmation_text):
                return
                
            # حذف از پایگاه داده
            query = "DELETE FROM repairs WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_repair_id,))
            
            messagebox.showinfo("موفق", "تعمیر با موفقیت حذف شد")
            self.current_repair_id = None
            self.load_repairs()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف تعمیر: {e}")
    
    def show_repair_report(self):
        """نمایش گزارش تعمیرات"""
        dialog = tk.Toplevel()
        dialog.title("گزارش تعمیرات")
        dialog.geometry("650x580")
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="گزارش جامع تعمیرات",
                               font=('Tahoma', 12, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # آمار کلی
        stats = self.get_repair_statistics()
        
        stats_frame = ttk.LabelFrame(main_frame, text="آمار کلی", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 15))
        
        stats_info = f"""
کل تعمیرات: {stats.get('total_repairs', 0)}
در انتظار: {stats.get('pending_repairs', 0)}
در حال تعمیر: {stats.get('in_progress_repairs', 0)}
تکمیل شده: {stats.get('completed_repairs', 0)}
        """
        
        if 'total_cost' in self.available_columns:
            stats_info += f"""
هزینه کل: {stats.get('total_cost', 0):,} تومان
میانگین هزینه: {stats.get('avg_cost', 0):,.0f} تومان
            """
        
        ttk.Label(stats_frame, text=stats_info.strip(), font=('Tahoma', 10)).pack(anchor='w')
        
        # مشکلات رایج
        problems_frame = ttk.LabelFrame(main_frame, text="مشکلات رایج", padding="10")
        problems_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # جدول مشکلات رایج
        columns = ['نوع مشکل', 'تعداد']
        if 'total_cost' in self.available_columns:
            columns.append('میانگین هزینه')
            
        problems_tree = ttk.Treeview(problems_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            problems_tree.heading(col, text=col)
            problems_tree.column(col, width=180, anchor='center')
            
        scrollbar = ttk.Scrollbar(problems_frame, orient=tk.VERTICAL, command=problems_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        problems_tree.configure(yscrollcommand=scrollbar.set)
        problems_tree.pack(fill=tk.BOTH, expand=True)
        
        # بارگذاری مشکلات رایج
        common_problems = self.get_common_problems()
        for problem in common_problems:
            values = [
                problem.get('problem_type', ''),
                problem.get('count', 0)
            ]
            if 'total_cost' in self.available_columns:
                avg_cost = problem.get('avg_cost', 0)
                values.append(f"{avg_cost:,.0f} تومان" if avg_cost else '-')
            
            problems_tree.insert('', 'end', values=values)
        
        # دکمه‌های عمل
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        export_btn = ttk.Button(button_frame, text="📊 صدور گزارش Excel",
                               command=lambda: self.export_repair_report())
        export_btn.pack(side=tk.LEFT)
        
        close_btn = ttk.Button(button_frame, text="بستن",
                              command=dialog.destroy)
        close_btn.pack(side=tk.RIGHT)
        
    def export_repair_report(self):
        """صدور گزارش Excel"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="ذخیره گزارش تعمیرات"
            )
            
            if filename:
                # دریافت تمام اطلاعات تعمیرات
                base_query = """
                    SELECT 
                        v.plate_number as 'شماره پلاک',
                        v.brand as 'برند',
                        v.model as 'مدل',
                        r.breakdown_date as 'تاریخ خرابی',
                        r.problem_type as 'نوع مشکل',
                        r.priority as 'اولویت',
                        r.status as 'وضعیت'
                """
                
                # اضافه کردن ستون‌های اختیاری
                if 'breakdown_location' in self.available_columns:
                    base_query += ", r.breakdown_location as 'محل خرابی'"
                if 'workshop_name' in self.available_columns:
                    base_query += ", r.workshop_name as 'تعمیرگاه'"
                if 'total_cost' in self.available_columns:
                    base_query += ", r.total_cost as 'هزینه کل'"
                if 'mechanic_name' in self.available_columns:
                    base_query += ", r.mechanic_name as 'تعمیرکار'"
                
                base_query += """
                    FROM repairs r
                    JOIN vehicles v ON r.vehicle_id = v.id
                    ORDER BY r.breakdown_date DESC
                """
                
                result = self.db_manager.execute_query(base_query)
                
                # ایجاد DataFrame
                import pandas as pd
                df = pd.DataFrame(result)
                
                # ذخیره در فایل Excel
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='گزارش تعمیرات', index=False)
                    
                    # آمار
                    stats = self.get_repair_statistics()
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='آمار کلی', index=False)
                    
                    # مشکلات رایج
                    problems = self.get_common_problems()
                    problems_df = pd.DataFrame(problems)
                    problems_df.to_excel(writer, sheet_name='مشکلات رایج', index=False)
                
                messagebox.showinfo("موفق", "گزارش با موفقیت صادر شد")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
            
    def get_repair_statistics(self):
        """دریافت آمار تعمیرات بر اساس ستون‌های موجود"""
        try:
            # ساخت query بر اساس ستون‌های موجود
            base_query = """
                SELECT 
                    COUNT(*) as total_repairs,
                    COUNT(CASE WHEN status = 'در انتظار' THEN 1 END) as pending_repairs,
                    COUNT(CASE WHEN status = 'در حال تعمیر' THEN 1 END) as in_progress_repairs,
                    COUNT(CASE WHEN status = 'تکمیل شده' THEN 1 END) as completed_repairs
            """
            
            if 'total_cost' in self.available_columns:
                base_query += """,
                    COALESCE(SUM(total_cost), 0) as total_cost,
                    COALESCE(AVG(total_cost), 0) as avg_cost
                """
            
            base_query += " FROM repairs"
            
            result = self.db_manager.execute_query(base_query)
            
            if result:
                return result[0]
            else:
                return {
                    'total_repairs': 0,
                    'pending_repairs': 0,
                    'in_progress_repairs': 0,
                    'completed_repairs': 0,
                    'total_cost': 0,
                    'avg_cost': 0
                }
        except Exception as e:
            return {
                'total_repairs': 0,
                'pending_repairs': 0,
                'in_progress_repairs': 0,
                'completed_repairs': 0,
                'total_cost': 0,
                'avg_cost': 0
            }
        
    def get_common_problems(self):
        """دریافت مشکلات رایج بر اساس ستون‌های موجود"""
        try:
            base_query = """
                SELECT problem_type, COUNT(*) as count
            """
            
            if 'total_cost' in self.available_columns:
                base_query += ", AVG(total_cost) as avg_cost"
            
            base_query += """
                FROM repairs
                WHERE problem_type IS NOT NULL AND problem_type != ''
                GROUP BY problem_type
                ORDER BY count DESC
                LIMIT 10
            """
            
            return self.db_manager.execute_query(base_query)
        except Exception as e:
            return []
        
    def show_repair_documents(self):
        """نمایش پنجره مدیریت اسناد تعمیرات"""
        if not self.current_repair_id:
            messagebox.showwarning("هشدار", "لطفاً یک تعمیر انتخاب کنید")
            return
        
        try:
            # دریافت اطلاعات تعمیر
            query = """
                SELECT r.breakdown_date, r.problem_type, v.plate_number, v.brand, v.model
                FROM repairs r
                JOIN vehicles v ON r.vehicle_id = v.id
                WHERE r.id = ?
            """
            result = self.db_manager.execute_query(query, (self.current_repair_id,))
            
            if not result:
                messagebox.showerror("خطا", "تعمیر یافت نشد")
                return
                
            repair = result[0]
            repair_name = f"تعمیر {repair.get('problem_type', '')} - {repair.get('plate_number', '')} ({repair.get('breakdown_date', '')})"
            
            # نمایش پنجره مدیریت اسناد
            self.document_viewer.show_documents_window(
                None, 'repair', self.current_repair_id, repair_name
            )
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در نمایش اسناد: {e}")

    def get_repair_alerts(self):
        """دریافت هشدارهای تعمیرات برای داشبورد"""
        alerts = []
        
        try:
            # تعمیرات فوری در انتظار
            urgent_query = """
                SELECT v.plate_number, r.problem_type, r.breakdown_date
                FROM repairs r
                JOIN vehicles v ON r.vehicle_id = v.id
                WHERE r.priority = 'فوری' AND r.status = 'در انتظار'
                ORDER BY r.breakdown_date
                LIMIT 5
            """
            
            urgent_result = self.db_manager.execute_query(urgent_query)
            for repair in urgent_result:
                alerts.append({
                    'type': 'error',
                    'title': 'تعمیر فوری در انتظار',
                    'message': f"تعمیر {repair.get('problem_type', '')} خودرو {repair.get('plate_number', '')} از تاریخ {repair.get('breakdown_date', '')} در انتظار است"
                })
            
            # تعمیرات طولانی مدت (اگر ستون entry_date موجود باشد)
            if 'entry_date' in self.available_columns:
                long_repair_query = """
                    SELECT v.plate_number, r.problem_type, r.entry_date
                    FROM repairs r
                    JOIN vehicles v ON r.vehicle_id = v.id
                    WHERE r.status = 'در حال تعمیر' 
                    AND r.entry_date IS NOT NULL
                    AND julianday('now') - julianday(r.entry_date) > 7
                    ORDER BY r.entry_date
                    LIMIT 3
                """
                
                long_repair_result = self.db_manager.execute_query(long_repair_query)
                for repair in long_repair_result:
                    alerts.append({
                        'type': 'warning',
                        'title': 'تعمیر طولانی مدت',
                        'message': f"تعمیر {repair.get('problem_type', '')} خودرو {repair.get('plate_number', '')} بیش از یک هفته در تعمیرگاه است"
                    })
        except Exception as e:
            # در صورت خطا، لیست خالی برمی‌گردانیم
            pass
        
        return alerts
