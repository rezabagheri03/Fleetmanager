#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت سرویس‌های دوره‌ای - نسخه کامل
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
from utils.jalali_date import JalaliDate
from utils.jalali_date_picker import JalaliDatePicker
from utils.file_manager import FileManager, DocumentViewer


class ServiceManager:
    """مدیریت سرویس‌های دوره‌ای"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.services_data = []
        self.current_service_id = None
        self.file_manager = FileManager(db_manager)
        self.document_viewer = DocumentViewer(self.file_manager)
        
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
        
    def create_service_management(self, parent):
        """ایجاد رابط مدیریت سرویس‌ها"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت سرویس‌های دوره‌ای",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات
        add_btn = ttk.Button(buttons_frame, text="➕ ثبت سرویس جدید",
                            command=self.show_add_service_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_service,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_service,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه مدیریت اسناد
        documents_btn = ttk.Button(buttons_frame, text="📁 اسناد",
                                  command=self.show_service_documents,
                                  style="Info.TButton")
        documents_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه گزارش
        report_btn = ttk.Button(buttons_frame, text="📊 گزارش",
                               command=self.show_service_report,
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
        search_entry.bind('<KeyRelease>', self.filter_services)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول سرویس‌ها
        columns = ('خودرو', 'تاریخ سرویس', 'کیلومتر', 'نوع سرویس', 'هزینه', 'تعمیرگاه', 'سرویس بعدی')
        self.services_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        column_widths = {
            'خودرو': 180,
            'تاریخ سرویس': 110,
            'کیلومتر': 100,
            'نوع سرویس': 130,
            'هزینه': 120,
            'تعمیرگاه': 150,
            'سرویس بعدی': 160
        }
        
        for col in columns:
            self.services_tree.heading(col, text=col)
            self.services_tree.column(col, width=column_widths.get(col, 120), anchor='center')
            
        # نوار اسکرول
        scrollbar_v = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.services_tree.yview)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.services_tree.configure(yscrollcommand=scrollbar_v.set)
        
        scrollbar_h = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.services_tree.xview)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.services_tree.configure(xscrollcommand=scrollbar_h.set)
        
        self.services_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.services_tree.bind('<<TreeviewSelect>>', self.on_service_select)
        
        # بارگذاری داده‌ها
        self.load_services()
        
    def load_services(self):
        """بارگذاری لیست سرویس‌ها"""
        # پاک کردن جدول
        for item in self.services_tree.get_children():
            self.services_tree.delete(item)
            
        try:
            # دریافت داده‌ها
            query = """
                SELECT s.*, v.plate_number, v.brand, v.model
                FROM services s
                JOIN vehicles v ON s.vehicle_id = v.id
                ORDER BY s.service_date DESC
            """
            self.services_data = self.db_manager.execute_query(query)
            
            # اضافه کردن به جدول
            for service in self.services_data:
                # محاسبه سرویس بعدی
                next_service = self.calculate_next_service(service)
                
                # تبدیل تاریخ برای نمایش
                service_date_display = self.convert_gregorian_to_jalali_display(service['service_date'])
                
                self.services_tree.insert('', 'end', values=(
                    f"{service['plate_number']} ({service['brand']} {service['model']})",
                    service_date_display,
                    f"{service['kilometer']:,}",
                    service['service_type'],
                    f"{service['cost']:,} تومان" if service['cost'] else '-',
                    service['workshop_name'] or '-',
                    next_service
                ))
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری سرویس‌ها: {e}")
            
    def filter_services(self, event=None):
        """فیلتر کردن سرویس‌ها"""
        search_term = self.search_var.get().lower()
        
        # پاک کردن جدول
        for item in self.services_tree.get_children():
            self.services_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for service in self.services_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{service['plate_number']} {service['brand']} {service['model']} {service['service_type']}".lower()
                if search_term not in searchable_text:
                    continue
                    
            # محاسبه سرویس بعدی
            next_service = self.calculate_next_service(service)
            
            # تبدیل تاریخ برای نمایش
            service_date_display = self.convert_gregorian_to_jalali_display(service['service_date'])
            
            # اضافه کردن به جدول
            self.services_tree.insert('', 'end', values=(
                f"{service['plate_number']} ({service['brand']} {service['model']})",
                service_date_display,
                f"{service['kilometer']:,}",
                service['service_type'],
                f"{service['cost']:,} تومان" if service['cost'] else '-',
                service['workshop_name'] or '-',
                next_service
            ))
            
    def on_service_select(self, event):
        """انتخاب سرویس"""
        selection = self.services_tree.selection()
        if selection:
            item = self.services_tree.item(selection[0])
            # پیدا کردن ID سرویس بر اساس داده‌های جدول
            plate_info = item['values'][0]
            plate_number = plate_info.split(' ')[0]
            service_date_display = item['values'][1]
            
            # پیدا کردن ID سرویس
            for service in self.services_data:
                service_date_jalali = self.convert_gregorian_to_jalali_display(service['service_date'])
                if service['plate_number'] == plate_number and service_date_jalali == service_date_display:
                    self.current_service_id = service['id']
                    break
                    
    def show_add_service_dialog(self):
        """نمایش پنجره ثبت سرویس جدید"""
        dialog = tk.Toplevel()
        dialog.title("ثبت سرویس جدید")
        dialog.geometry("600x800")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="اطلاعات سرویس جدید",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar()
        service_date_var = tk.StringVar()
        kilometer_var = tk.StringVar()
        service_type_var = tk.StringVar()
        description_var = tk.StringVar()
        cost_var = tk.StringVar()
        workshop_var = tk.StringVar()
        
        row = 0
        
        # خودرو
        ttk.Label(form_frame, text="خودرو *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_combo = ttk.Combobox(form_frame, textvariable=vehicle_var,
                                   values=self.get_vehicles_list(), state="readonly", width=35)
        vehicle_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ سرویس - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ سرویس *", service_date_var, row)
        row += 1
        
        # کیلومتر
        ttk.Label(form_frame, text="کیلومتر *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=kilometer_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نوع سرویس
        ttk.Label(form_frame, text="نوع سرویس *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        service_type_combo = ttk.Combobox(form_frame, textvariable=service_type_var,
                                        values=["تعویض روغن", "تعویض فیلتر هوا", "تعویض فیلتر روغن", 
                                               "بررسی ترمز", "تعمیر باتری", "تعویض لاستیک", "سرویس کامل"],
                                        width=35)
        service_type_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # توضیحات
        ttk.Label(form_frame, text="توضیحات").grid(row=row, column=1, sticky='ne', padx=5, pady=8)
        
        desc_frame = ttk.Frame(form_frame)
        desc_frame.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        
        desc_widget = tk.Text(desc_frame, height=3, width=35, wrap=tk.WORD)
        desc_scrollbar = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=desc_widget.yview)
        desc_widget.configure(yscrollcommand=desc_scrollbar.set)
        
        desc_widget.pack(side=tk.LEFT)
        desc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        description_var.text_widget = desc_widget
        row += 1
        
        # هزینه
        ttk.Label(form_frame, text="هزینه (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نام تعمیرگاه
        ttk.Label(form_frame, text="نام تعمیرگاه").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=workshop_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره",
                             command=lambda: self.save_service(dialog, {
                                 'vehicle_plate': vehicle_var.get(),
                                 'service_date': service_date_var.get(),
                                 'kilometer': kilometer_var.get(),
                                 'service_type': service_type_var.get(),
                                 'description': description_var.text_widget.get("1.0", tk.END).strip() if hasattr(description_var, 'text_widget') else '',
                                 'cost': cost_var.get(),
                                 'workshop_name': workshop_var.get()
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
        
    def save_service(self, dialog, service_data):
        """ذخیره سرویس جدید"""
        # اعتبارسنجی
        if not service_data['vehicle_plate']:
            messagebox.showerror("خطا", "انتخاب خودرو الزامی است")
            return
            
        if not service_data['service_date']:
            messagebox.showerror("خطا", "تاریخ سرویس الزامی است")
            return
            
        if not service_data['kilometer']:
            messagebox.showerror("خطا", "کیلومتر الزامی است")
            return
            
        if not service_data['service_type']:
            messagebox.showerror("خطا", "نوع سرویس الزامی است")
            return
            
        try:
            # استخراج شماره پلاک
            plate_number = service_data['vehicle_plate'].split(' ')[0]
            
            # پیدا کردن ID خودرو
            vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
            vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
            
            if not vehicle_result:
                messagebox.showerror("خطا", "خودرو یافت نشد")
                return
                
            vehicle_id = vehicle_result[0]['id']
            
            # تبدیل کیلومتر به عدد
            kilometer = int(service_data['kilometer'])
            
            # تبدیل هزینه به عدد
            cost = float(service_data['cost']) if service_data['cost'] else None
            
            # تبدیل تاریخ شمسی به میلادی
            gregorian_service_date = self.convert_jalali_to_gregorian(service_data['service_date'])
            
            # محاسبه سرویس بعدی
            next_service_kilometer = self.calculate_next_service_kilometer(service_data['service_type'], kilometer)
            next_service_date = self.calculate_next_service_date(service_data['service_type'], gregorian_service_date)
            
            # درج در پایگاه داده
            query = """
                INSERT INTO services (
                    vehicle_id, service_date, kilometer, service_type, description,
                    cost, workshop_name, next_service_kilometer, next_service_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            self.db_manager.execute_insert(query, (
                vehicle_id,
                gregorian_service_date,  # تاریخ میلادی ذخیره می‌شود
                kilometer,
                service_data['service_type'],
                service_data['description'],
                cost,
                service_data['workshop_name'],
                next_service_kilometer,
                next_service_date
            ))
            
            messagebox.showinfo("موفق", "سرویس با موفقیت ثبت شد")
            dialog.destroy()
            self.load_services()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت سرویس: {e}")
            
    def calculate_next_service_kilometer(self, service_type, current_kilometer):
        """محاسبه کیلومتر سرویس بعدی"""
        service_intervals = {
            'تعویض روغن': 5000,
            'تعویض فیلتر هوا': 10000,
            'تعویض فیلتر روغن': 10000,
            'بررسی ترمز': 15000,
            'تعمیر باتری': 20000,
            'تعویض لاستیک': 40000,
            'سرویس کامل': 10000
        }
        
        interval = service_intervals.get(service_type, 10000)
        return current_kilometer + interval
        
    def calculate_next_service_date(self, service_type, service_date):
        """محاسبه تاریخ سرویس بعدی"""
        service_date_obj = datetime.strptime(service_date, '%Y-%m-%d').date()
        
        # دوره‌های زمانی بر اساس ماه
        service_periods = {
            'تعویض روغن': 3,
            'تعویض فیلتر هوا': 6,
            'تعویض فیلتر روغن': 6,
            'بررسی ترمز': 12,
            'تعمیر باتری': 24,
            'تعویض لاستیک': 48,
            'سرویس کامل': 6
        }
        
        months = service_periods.get(service_type, 6)
        next_date = service_date_obj + timedelta(days=months * 30)
        return next_date.strftime('%Y-%m-%d')
        
    def calculate_next_service(self, service):
        """محاسبه سرویس بعدی برای نمایش"""
        if service['next_service_kilometer'] and service['next_service_date']:
            next_date_jalali = self.convert_gregorian_to_jalali_display(service['next_service_date'])
            return f"{service['next_service_kilometer']:,} کیلومتر - {next_date_jalali}"
        return "تعیین نشده"
        
    def edit_selected_service(self):
        """ویرایش سرویس انتخاب شده"""
        if not self.current_service_id:
            messagebox.showwarning("هشدار", "لطفاً یک سرویس انتخاب کنید")
            return
            
        # دریافت اطلاعات سرویس
        query = """
            SELECT s.*, v.plate_number, v.brand, v.model
            FROM services s
            JOIN vehicles v ON s.vehicle_id = v.id
            WHERE s.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_service_id,))
        
        if not result:
            messagebox.showerror("خطا", "سرویس یافت نشد")
            return
            
        service = result[0]
        self.show_edit_service_dialog(service)
        
    def show_edit_service_dialog(self, service):
        """نمایش پنجره ویرایش سرویس"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش سرویس")
        dialog.geometry("600x800")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text=f"ویرایش سرویس {service['plate_number']}",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar(value=f"{service['plate_number']} ({service['brand']} {service['model']})")
        
        # تبدیل تاریخ میلادی به شمسی برای نمایش در فرم
        service_date_jalali = self.convert_gregorian_to_jalali_display(service['service_date'])
        service_date_var = tk.StringVar(value=service_date_jalali)
        
        kilometer_var = tk.StringVar(value=str(service['kilometer']))
        service_type_var = tk.StringVar(value=service['service_type'])
        description_var = tk.StringVar(value=service['description'] or '')
        cost_var = tk.StringVar(value=str(service['cost']) if service['cost'] else '')
        workshop_var = tk.StringVar(value=service['workshop_name'] or '')
        
        row = 0
        
        # خودرو (غیرقابل ویرایش)
        ttk.Label(form_frame, text="خودرو").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_entry = ttk.Entry(form_frame, textvariable=vehicle_var, width=38, state='readonly')
        vehicle_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ سرویس - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ سرویس *", service_date_var, row)
        row += 1
        
        # کیلومتر
        ttk.Label(form_frame, text="کیلومتر *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=kilometer_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نوع سرویس
        ttk.Label(form_frame, text="نوع سرویس *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        service_type_combo = ttk.Combobox(form_frame, textvariable=service_type_var,
                                        values=["تعویض روغن", "تعویض فیلتر هوا", "تعویض فیلتر روغن", 
                                               "بررسی ترمز", "تعمیر باتری", "تعویض لاستیک", "سرویس کامل"],
                                        width=35)
        service_type_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # توضیحات
        ttk.Label(form_frame, text="توضیحات").grid(row=row, column=1, sticky='ne', padx=5, pady=8)
        
        desc_frame = ttk.Frame(form_frame)
        desc_frame.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        
        desc_widget = tk.Text(desc_frame, height=3, width=35, wrap=tk.WORD)
        desc_scrollbar = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=desc_widget.yview)
        desc_widget.configure(yscrollcommand=desc_scrollbar.set)
        
        desc_widget.pack(side=tk.LEFT)
        desc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # پر کردن محتوا
        desc_widget.insert("1.0", description_var.get())
        description_var.text_widget = desc_widget
        row += 1
        
        # هزینه
        ttk.Label(form_frame, text="هزینه (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نام تعمیرگاه
        ttk.Label(form_frame, text="نام تعمیرگاه").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=workshop_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره تغییرات",
                             command=lambda: self.update_service(dialog, {
                                 'service_date': service_date_var.get(),
                                 'kilometer': kilometer_var.get(),
                                 'service_type': service_type_var.get(),
                                 'description': description_var.text_widget.get("1.0", tk.END).strip() if hasattr(description_var, 'text_widget') else '',
                                 'cost': cost_var.get(),
                                 'workshop_name': workshop_var.get()
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
    def update_service(self, dialog, service_data):
        """به‌روزرسانی سرویس"""
        # اعتبارسنجی
        if not service_data['service_date']:
            messagebox.showerror("خطا", "تاریخ سرویس الزامی است")
            return
            
        if not service_data['kilometer']:
            messagebox.showerror("خطا", "کیلومتر الزامی است")
            return
            
        if not service_data['service_type']:
            messagebox.showerror("خطا", "نوع سرویس الزامی است")
            return
            
        try:
            # تبدیل کیلومتر به عدد
            kilometer = int(service_data['kilometer'])
            
            # تبدیل هزینه به عدد
            cost = float(service_data['cost']) if service_data['cost'] else None
            
            # تبدیل تاریخ شمسی به میلادی
            gregorian_service_date = self.convert_jalali_to_gregorian(service_data['service_date'])
            
            # محاسبه سرویس بعدی
            next_service_kilometer = self.calculate_next_service_kilometer(service_data['service_type'], kilometer)
            next_service_date = self.calculate_next_service_date(service_data['service_type'], gregorian_service_date)
            
            # به‌روزرسانی در پایگاه داده
            query = """
                UPDATE services SET
                    service_date = ?, kilometer = ?, service_type = ?, description = ?,
                    cost = ?, workshop_name = ?, next_service_kilometer = ?, next_service_date = ?
                WHERE id = ?
            """
            
            self.db_manager.execute_update(query, (
                gregorian_service_date,  # تاریخ میلادی ذخیره می‌شود
                kilometer,
                service_data['service_type'],
                service_data['description'],
                cost,
                service_data['workshop_name'],
                next_service_kilometer,
                next_service_date,
                self.current_service_id
            ))
            
            messagebox.showinfo("موفق", "سرویس با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_services()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی سرویس: {e}")
            
    def delete_selected_service(self):
        """حذف سرویس انتخاب شده"""
        if not self.current_service_id:
            messagebox.showwarning("هشدار", "لطفاً یک سرویس انتخاب کنید")
            return
            
        # تأیید حذف
        if not messagebox.askyesno("تأیید حذف", "آیا از حذف این سرویس اطمینان دارید؟"):
            return
            
        try:
            # حذف از پایگاه داده
            query = "DELETE FROM services WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_service_id,))
            
            messagebox.showinfo("موفق", "سرویس با موفقیت حذف شد")
            self.current_service_id = None
            self.load_services()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف سرویس: {e}")
    
    def show_service_report(self):
        """نمایش گزارش سرویس‌ها"""
        dialog = tk.Toplevel()
        dialog.title("گزارش سرویس‌های دوره‌ای")
        dialog.geometry("650x580")
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="گزارش جامع سرویس‌های دوره‌ای",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # آمار کلی
        stats = self.get_service_statistics()
        
        stats_frame = ttk.LabelFrame(main_frame, text="آمار کلی", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        stats_info = f"""
کل سرویس‌ها: {stats.get('total_services', 0)}
هزینه کل: {stats.get('total_cost', 0):,} تومان
میانگین هزینه: {stats.get('avg_cost', 0):,.0f} تومان
        """
        
        ttk.Label(stats_frame, text=stats_info.strip(), font=('Tahoma', 10)).pack(anchor='w')
        
        # سرویس‌های رایج
        services_frame = ttk.LabelFrame(main_frame, text="انواع سرویس‌های انجام شده", padding="10")
        services_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # جدول انواع سرویس‌ها
        columns = ['نوع سرویس', 'تعداد', 'میانگین هزینه', 'هزینه کل']
        services_tree = ttk.Treeview(services_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            services_tree.heading(col, text=col)
            services_tree.column(col, width=200, anchor='center')
            
        scrollbar = ttk.Scrollbar(services_frame, orient=tk.VERTICAL, command=services_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        services_tree.configure(yscrollcommand=scrollbar.set)
        services_tree.pack(fill=tk.BOTH, expand=True)
        
        # بارگذاری آمار سرویس‌ها
        service_types = self.get_service_types_stats()
        for service_type in service_types:
            services_tree.insert('', 'end', values=(
                service_type.get('service_type', ''),
                service_type.get('count', 0),
                f"{service_type.get('avg_cost', 0):,.0f} تومان" if service_type.get('avg_cost') else '0 تومان',
                f"{service_type.get('total_cost', 0):,.0f} تومان" if service_type.get('total_cost') else '0 تومان'
            ))
        
        # دکمه‌های عمل
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        export_btn = ttk.Button(button_frame, text="📊 صدور گزارش Excel",
                               command=lambda: self.export_service_report())
        export_btn.pack(side=tk.LEFT)
        
        close_btn = ttk.Button(button_frame, text="بستن",
                              command=dialog.destroy)
        close_btn.pack(side=tk.RIGHT)
        
    def export_service_report(self):
        """صدور گزارش Excel"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="ذخیره گزارش سرویس‌ها"
            )
            
            if filename:
                # دریافت تمام اطلاعات سرویس‌ها
                query = """
                    SELECT 
                        v.plate_number as 'شماره پلاک',
                        v.brand || ' ' || v.model as 'خودرو',
                        s.service_date as 'تاریخ سرویس',
                        s.kilometer as 'کیلومتر',
                        s.service_type as 'نوع سرویس',
                        s.description as 'توضیحات',
                        s.cost as 'هزینه',
                        s.workshop_name as 'تعمیرگاه',
                        s.next_service_kilometer as 'کیلومتر سرویس بعدی',
                        s.next_service_date as 'تاریخ سرویس بعدی'
                    FROM services s
                    JOIN vehicles v ON s.vehicle_id = v.id
                    ORDER BY s.service_date DESC
                """
                
                result = self.db_manager.execute_query(query)
                
                # ایجاد DataFrame
                import pandas as pd
                df = pd.DataFrame(result)
                
                # ذخیره در فایل Excel
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='گزارش سرویس‌ها', index=False)
                    
                    # آمار کلی
                    stats = self.get_service_statistics()
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='آمار کلی', index=False)
                    
                    # آمار انواع سرویس
                    service_types = self.get_service_types_stats()
                    service_types_df = pd.DataFrame(service_types)
                    service_types_df.to_excel(writer, sheet_name='آمار انواع سرویس', index=False)
                
                messagebox.showinfo("موفق", "گزارش با موفقیت صادر شد")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
    
    def get_service_statistics(self):
        """دریافت آمار سرویس‌ها"""
        try:
            query = """
                SELECT 
                    COUNT(*) as total_services,
                    COALESCE(SUM(cost), 0) as total_cost,
                    COALESCE(AVG(cost), 0) as avg_cost
                FROM services
                WHERE cost IS NOT NULL
            """
            result = self.db_manager.execute_query(query)
            return result[0] if result else {}
        except Exception as e:
            return {}
    
    def get_service_types_stats(self):
        """دریافت آمار انواع سرویس‌ها"""
        try:
            query = """
                SELECT 
                    service_type,
                    COUNT(*) as count,
                    COALESCE(AVG(cost), 0) as avg_cost,
                    COALESCE(SUM(cost), 0) as total_cost
                FROM services
                WHERE service_type IS NOT NULL AND service_type != ''
                GROUP BY service_type
                ORDER BY count DESC
            """
            return self.db_manager.execute_query(query)
        except Exception as e:
            return []
            
    def get_service_reminders(self):
        """دریافت یادآوری‌های سرویس"""
        today = datetime.now().date()
        
        try:
            query = """
                SELECT s.*, v.plate_number, v.brand, v.model, v.current_kilometer
                FROM services s
                JOIN vehicles v ON s.vehicle_id = v.id
                WHERE (s.next_service_date <= ? OR 
                       (v.current_kilometer - s.kilometer) >= (s.next_service_kilometer - s.kilometer - 500))
                AND v.status = 'فعال'
                ORDER BY s.next_service_date
            """
            
            result = self.db_manager.execute_query(query, (today,))
            return result
        except Exception as e:
            return []
        
    def show_service_documents(self):
        """نمایش پنجره مدیریت اسناد سرویس"""
        if not self.current_service_id:
            messagebox.showwarning("هشدار", "لطفاً یک سرویس انتخاب کنید")
            return
            
        try:
            # دریافت اطلاعات سرویس
            query = """
                SELECT s.service_date, s.service_type, v.plate_number, v.brand, v.model
                FROM services s
                JOIN vehicles v ON s.vehicle_id = v.id
                WHERE s.id = ?
            """
            result = self.db_manager.execute_query(query, (self.current_service_id,))
            
            if not result:
                messagebox.showerror("خطا", "سرویس یافت نشد")
                return
                
            service = result[0]
            service_name = f"سرویس {service['service_type']} - {service['plate_number']} ({service['service_date']})"
            
            # نمایش پنجره مدیریت اسناد
            self.document_viewer.show_documents_window(
                None, 'service', self.current_service_id, service_name
            )
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در نمایش اسناد: {e}")
