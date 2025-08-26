#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت بیمه و مجوزها - با انتخابگر تاریخ شمسی - نسخه تصحیح شده (حل مشکل jdatetime)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
import jdatetime
from utils.jalali_date_picker import JalaliDatePicker
from utils.file_manager import FileManager, DocumentViewer


class InsuranceManager:
    """مدیریت بیمه و مجوزها"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.insurance_data = []
        self.current_insurance_id = None
        self.file_manager = FileManager(db_manager)
        self.document_viewer = DocumentViewer(self.file_manager)
        
    def create_date_picker_field(self, parent, label_text, date_var, row):
        """ایجاد فیلد انتخابگر تاریخ"""
        ttk.Label(parent, text=label_text).grid(row=row, column=1, sticky='e', padx=5, pady=5)
        
        date_picker = JalaliDatePicker(parent)
        date_frame = date_picker.create_date_entry(parent, date_var)
        date_frame.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        
        return date_frame

    def normalize_jalali_date(self, date_str):
        """تطبیق فرمت تاریخ شمسی به فرمت استاندارد yyyy/mm/dd"""
        if not date_str or not date_str.strip():
            return ""
        
        # حذف فضاهای خالی
        date_str = date_str.strip()
        
        # جایگزینی جداکننده‌های مختلف با /
        date_str = date_str.replace('-', '/').replace('.', '/').replace(' ', '/')
        
        # حذف جداکننده‌های اضافی
        while '//' in date_str:
            date_str = date_str.replace('//', '/')
        
        parts = date_str.split('/')
        if len(parts) != 3:
            raise ValueError(f"فرمت تاریخ نامعتبر: {date_str}")
        
        # تبدیل به عدد و کنترل صحت
        try:
            year, month, day = map(int, parts)
        except ValueError:
            raise ValueError(f"اجزای تاریخ باید عدد باشند: {date_str}")
        
        # کنترل محدوده‌ها
        if not (1300 <= year <= 1450):
            raise ValueError(f"سال باید بین 1300 تا 1450 باشد: {year}")
        if not (1 <= month <= 12):
            raise ValueError(f"ماه باید بین 1 تا 12 باشد: {month}")
        if not (1 <= day <= 31):
            raise ValueError(f"روز باید بین 1 تا 31 باشد: {day}")
        
        # بازگردان به فرمت استاندارد
        return f"{year:04d}/{month:02d}/{day:02d}"

    def convert_jalali_to_gregorian(self, jalali_date_str):
        """تبدیل تاریخ شمسی به میلادی برای ذخیره در دیتابیس با استفاده از jdatetime"""
        if not jalali_date_str:
            return None
        
        try:
            # ابتدا فرمت تاریخ را تطبیق دهیم
            normalized_date = self.normalize_jalali_date(jalali_date_str)
            if not normalized_date:
                return None
            
            # تجزیه تاریخ شمسی
            parts = normalized_date.split('/')
            year, month, day = map(int, parts)
            
            # ایجاد شیء jdatetime
            jalali_date = jdatetime.date(year, month, day)
            
            # تبدیل به میلادی
            gregorian_date = jalali_date.togregorian()
            
            # بازگشت به فرمت رشته
            return gregorian_date.strftime('%Y-%m-%d')
            
        except Exception as e:
            print(f"خطا در تبدیل تاریخ شمسی به میلادی: {jalali_date_str} -> {e}")
            raise ValueError(f"فرمت تاریخ نامعتبر است: {e}")
    
    def convert_gregorian_to_jalali(self, gregorian_date_str):
        """تبدیل تاریخ میلادی به شمسی برای نمایش با استفاده از jdatetime"""
        if not gregorian_date_str:
            return '-'
        try:
            # تجزیه تاریخ میلادی
            if isinstance(gregorian_date_str, str):
                gregorian_date = datetime.strptime(gregorian_date_str, '%Y-%m-%d').date()
            else:
                gregorian_date = gregorian_date_str
            
            # تبدیل به شمسی
            jalali_date = jdatetime.date.fromgregorian(date=gregorian_date)
            
            # بازگشت به فرمت رشته
            return jalali_date.strftime('%Y/%m/%d')
            
        except Exception as e:
            print(f"خطا در تبدیل تاریخ میلادی به شمسی: {gregorian_date_str} -> {e}")
            return gregorian_date_str

    def get_current_jalali_date(self):
        """دریافت تاریخ فعلی شمسی"""
        try:
            today = jdatetime.date.today()
            return today.strftime('%Y/%m/%d')
        except:
            # اگر مشکلی پیش آمد، از datetime استفاده کن و تبدیل کن
            today = date.today()
            return self.convert_gregorian_to_jalali(today.strftime('%Y-%m-%d'))

    def calculate_days_difference_jalali(self, jalali_date_str):
        """محاسبه تفاوت روزهای تاریخ شمسی با امروز"""
        if not jalali_date_str:
            return None
        
        try:
            # تطبیق فرمت تاریخ
            normalized_date = self.normalize_jalali_date(jalali_date_str)
            
            # تجزیه تاریخ هدف
            parts = normalized_date.split('/')
            year, month, day = map(int, parts)
            target_jalali = jdatetime.date(year, month, day)
            
            # تاریخ امروز شمسی
            today_jalali = jdatetime.date.today()
            
            # تبدیل هر دو به میلادی برای محاسبه دقیق تفاوت
            target_gregorian = target_jalali.togregorian()
            today_gregorian = today_jalali.togregorian()
            
            # محاسبه تفاوت
            return (target_gregorian - today_gregorian).days
            
        except Exception as e:
            print(f"خطا در محاسبه تفاوت تاریخ: {jalali_date_str} -> {e}")
            return None

    def get_insurance_status_and_days(self, expiry_jalali_date):
        """تعیین وضعیت بیمه و روزهای باقی‌مانده بر اساس تاریخ شمسی"""
        if not expiry_jalali_date or expiry_jalali_date == '-':
            return "تاریخ نامشخص", "-", "expired"
        
        days_diff = self.calculate_days_difference_jalali(expiry_jalali_date)
        
        if days_diff is None:
            return "تاریخ نامعتبر", "-", "expired"
        
        if days_diff < 0:
            return "منقضی شده", f"{abs(days_diff)} روز پیش", "expired"
        elif days_diff <= 30:
            return f"تا {days_diff} روز", f"{days_diff} روز", "expiring"
        else:
            return "معتبر", f"{days_diff} روز", "valid"

    def validate_jalali_date_order(self, start_date_jalali, expiry_date_jalali):
        """اعتبارسنجی ترتیب تاریخ‌های شمسی"""
        try:
            # تطبیق فرمت تاریخ‌ها
            start_normalized = self.normalize_jalali_date(start_date_jalali)
            expiry_normalized = self.normalize_jalali_date(expiry_date_jalali)
            
            # تجزیه تاریخ شروع
            start_parts = start_normalized.split('/')
            start_year, start_month, start_day = map(int, start_parts)
            start_jalali = jdatetime.date(start_year, start_month, start_day)
            
            # تجزیه تاریخ انقضا
            expiry_parts = expiry_normalized.split('/')
            expiry_year, expiry_month, expiry_day = map(int, expiry_parts)
            expiry_jalali = jdatetime.date(expiry_year, expiry_month, expiry_day)
            
            # مقایسه
            if expiry_jalali <= start_jalali:
                return False, "تاریخ انقضا باید بعد از تاریخ شروع باشد"
                
            return True, ""
        except Exception as e:
            return False, f"خطا در اعتبارسنجی تاریخ: {e}"
        
    def create_insurance_management(self, parent):
        """ایجاد رابط مدیریت بیمه"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت بیمه و مجوزها",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات
        add_btn = ttk.Button(buttons_frame, text="➕ ثبت بیمه جدید",
                            command=self.show_add_insurance_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_insurance,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_insurance,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه مدیریت اسناد
        documents_btn = ttk.Button(buttons_frame, text="📁 اسناد",
                                  command=self.show_insurance_documents,
                                  style="Info.TButton")
        documents_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه گزارش
        report_btn = ttk.Button(buttons_frame, text="📊 گزارش",
                               command=self.show_insurance_report,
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
        search_entry.bind('<KeyRelease>', self.filter_insurance)
        
        # فیلتر وضعیت
        ttk.Label(search_frame, text="وضعیت:").pack(side=tk.RIGHT, padx=(10, 5))
        self.status_filter = tk.StringVar(value="همه")
        status_combo = ttk.Combobox(search_frame, textvariable=self.status_filter,
                                   values=["همه", "معتبر", "منقضی شده", "در حال انقضا"],
                                   state="readonly", width=15)
        status_combo.pack(side=tk.RIGHT, padx=5)
        status_combo.bind('<<ComboboxSelected>>', self.filter_insurance)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول بیمه
        columns = ('خودرو', 'نوع', 'شرکت', 'شماره', 'تاریخ شروع', 'تاریخ انقضا', 'وضعیت', 'باقیمانده')
        self.insurance_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        column_widths = {
            'خودرو': 200,
            'نوع': 120,
            'شرکت': 150,
            'شماره': 120,
            'تاریخ شروع': 100,
            'تاریخ انقضا': 100,
            'وضعیت': 100,
            'باقیمانده': 80
        }
        
        for col in columns:
            self.insurance_tree.heading(col, text=col)
            self.insurance_tree.column(col, width=column_widths.get(col, 120), anchor='center')
            
        # نوار اسکرول
        scrollbar_v = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.insurance_tree.yview)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.insurance_tree.configure(yscrollcommand=scrollbar_v.set)
        
        scrollbar_h = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.insurance_tree.xview)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.insurance_tree.configure(xscrollcommand=scrollbar_h.set)
        
        self.insurance_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.insurance_tree.bind('<<TreeviewSelect>>', self.on_insurance_select)
        self.insurance_tree.bind('<Double-1>', self.edit_selected_insurance)
        
        # بارگذاری داده‌ها
        self.load_insurance()
        
        # تنظیم timer برای به‌روزرسانی وضعیت
        self.schedule_status_update()
        
    def schedule_status_update(self):
        """برنامه‌ریزی به‌روزرسانی وضعیت"""
        self.update_insurance_status()
        # برنامه‌ریزی برای به‌روزرسانی بعدی (هر ساعت)
        self.insurance_tree.after(3600000, self.schedule_status_update)  # 3600000ms = 1 hour
        
    def update_insurance_status(self):
        """به‌روزرسانی وضعیت بیمه‌ها"""
        for item in self.insurance_tree.get_children():
            values = list(self.insurance_tree.item(item)['values'])
            if len(values) >= 6:
                expiry_date_jalali = values[5]  # تاریخ انقضا شمسی
                status, days_text, tag = self.get_insurance_status_and_days(expiry_date_jalali)
                
                # به‌روزرسانی مقادیر
                self.insurance_tree.set(item, 'وضعیت', status)
                self.insurance_tree.set(item, 'باقیمانده', days_text)
                
                # حذف تگ‌های قبلی
                for old_tag in self.insurance_tree.item(item, 'tags'):
                    self.insurance_tree.item(item, tags=())
                
                # اعمال تگ جدید
                self.insurance_tree.item(item, tags=(tag,))
        
        # تنظیم رنگ‌ها
        self.insurance_tree.tag_configure('expired', background='#ffebee')
        self.insurance_tree.tag_configure('expiring', background='#fff3e0')
        self.insurance_tree.tag_configure('valid', background='#e8f5e8')
        
    def load_insurance(self):
        """بارگذاری لیست بیمه"""
        # پاک کردن جدول
        for item in self.insurance_tree.get_children():
            self.insurance_tree.delete(item)
            
        try:
            # دریافت داده‌ها
            query = """
                SELECT i.*, v.plate_number, v.brand, v.model
                FROM insurance i
                JOIN vehicles v ON i.vehicle_id = v.id
                ORDER BY i.expiry_date
            """
            self.insurance_data = self.db_manager.execute_query(query)
            
            # اضافه کردن به جدول
            for insurance in self.insurance_data:
                # تبدیل تاریخ‌های میلادی به شمسی برای نمایش
                start_date_jalali = self.convert_gregorian_to_jalali(insurance.get('start_date'))
                expiry_date_jalali = self.convert_gregorian_to_jalali(insurance.get('expiry_date'))
                
                # محاسبه وضعیت بر اساس تاریخ شمسی
                status, days_text, tag = self.get_insurance_status_and_days(expiry_date_jalali)
                
                item = self.insurance_tree.insert('', 'end', values=(
                    f"{insurance['plate_number']} ({insurance['brand']} {insurance['model']})",
                    insurance['insurance_type'],
                    insurance['company_name'],
                    insurance['policy_number'],
                    start_date_jalali,
                    expiry_date_jalali,
                    status,
                    days_text
                ), tags=(tag,))
                
            # تنظیم رنگ‌ها
            self.insurance_tree.tag_configure('expired', background='#ffebee')
            self.insurance_tree.tag_configure('expiring', background='#fff3e0')
            self.insurance_tree.tag_configure('valid', background='#e8f5e8')
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری بیمه: {e}")
            
    def filter_insurance(self, event=None):
        """فیلتر کردن بیمه"""
        search_term = self.search_var.get().lower()
        status_filter = self.status_filter.get()
        
        # پاک کردن جدول
        for item in self.insurance_tree.get_children():
            self.insurance_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for insurance in self.insurance_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{insurance['plate_number']} {insurance['brand']} {insurance['model']} {insurance['company_name']} {insurance['policy_number']} {insurance['insurance_type']}".lower()
                if search_term not in searchable_text:
                    continue
            
            # تبدیل تاریخ‌های میلادی به شمسی
            start_date_jalali = self.convert_gregorian_to_jalali(insurance.get('start_date'))
            expiry_date_jalali = self.convert_gregorian_to_jalali(insurance.get('expiry_date'))
            
            # محاسبه وضعیت
            status, days_text, tag = self.get_insurance_status_and_days(expiry_date_jalali)
                    
            # فیلتر وضعیت
            if status_filter != "همه":
                if status_filter == "معتبر" and tag != 'valid':
                    continue
                elif status_filter == "منقضی شده" and tag != 'expired':
                    continue
                elif status_filter == "در حال انقضا" and tag != 'expiring':
                    continue
            
            # اضافه کردن به جدول
            self.insurance_tree.insert('', 'end', values=(
                f"{insurance['plate_number']} ({insurance['brand']} {insurance['model']})",
                insurance['insurance_type'],
                insurance['company_name'],
                insurance['policy_number'],
                start_date_jalali,
                expiry_date_jalali,
                status,
                days_text
            ), tags=(tag,))
            
        # تنظیم رنگ‌ها
        self.insurance_tree.tag_configure('expired', background='#ffebee')
        self.insurance_tree.tag_configure('expiring', background='#fff3e0')
        self.insurance_tree.tag_configure('valid', background='#e8f5e8')
            
    def on_insurance_select(self, event):
        """انتخاب بیمه"""
        selection = self.insurance_tree.selection()
        if selection:
            item = self.insurance_tree.item(selection[0])
            plate_info = item['values'][0]
            plate_number = plate_info.split(' ')[0]
            policy_number = item['values'][3]
            
            # پیدا کردن ID بیمه
            for insurance in self.insurance_data:
                if insurance['plate_number'] == plate_number and insurance['policy_number'] == policy_number:
                    self.current_insurance_id = insurance['id']
                    break
                    
    def show_add_insurance_dialog(self):
        """نمایش پنجره ثبت بیمه جدید"""
        dialog = tk.Toplevel()
        dialog.title("ثبت بیمه جدید")
        dialog.geometry("650x800")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="اطلاعات بیمه جدید",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        vehicle_var = tk.StringVar()
        insurance_type_var = tk.StringVar()
        company_name_var = tk.StringVar()
        policy_number_var = tk.StringVar()
        start_date_var = tk.StringVar()
        expiry_date_var = tk.StringVar()
        premium_amount_var = tk.StringVar()
        coverage_details_var = tk.StringVar()
        
        # فیلدهای فرم
        row = 0
        
        # خودرو
        ttk.Label(form_frame, text="خودرو *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_combo = ttk.Combobox(form_frame, textvariable=vehicle_var, 
                                   values=self.get_vehicles_list(), state="readonly", width=35)
        vehicle_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نوع بیمه
        ttk.Label(form_frame, text="نوع بیمه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        insurance_type_combo = ttk.Combobox(form_frame, textvariable=insurance_type_var,
                                          values=["شخص ثالث", "بیمه کامل", "کارت سلامت", "معاینه فنی"], 
                                          width=35)
        insurance_type_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # شرکت بیمه
        ttk.Label(form_frame, text="شرکت بیمه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        company_combo = ttk.Combobox(form_frame, textvariable=company_name_var,
                                   values=["ایران", "البرز", "آسیا", "پارسیان", "ملت", "تجارت نو", "کوثر", "رازی"], 
                                   width=35)
        company_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # شماره بیمه‌نامه
        ttk.Label(form_frame, text="شماره بیمه‌نامه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=policy_number_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ شروع
        self.create_date_picker_field(form_frame, "تاریخ شروع *", start_date_var, row)
        row += 1
        
        # تاریخ انقضا
        self.create_date_picker_field(form_frame, "تاریخ انقضا *", expiry_date_var, row)
        row += 1
        
        # مبلغ حق بیمه
        ttk.Label(form_frame, text="مبلغ حق بیمه (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        premium_entry = ttk.Entry(form_frame, textvariable=premium_amount_var, width=38)
        premium_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        
        # راهنمای فرمت عدد
        ttk.Label(form_frame, text="مثال: 5000000", font=('Tahoma', 8), foreground='gray').grid(row=row, column=0, sticky='w', padx=(5, 0), pady=(35, 0))
        row += 1
        
        # جزئیات پوشش
        ttk.Label(form_frame, text="جزئیات پوشش").grid(row=row, column=1, sticky='ne', padx=5, pady=8)
        
        # فریم برای text widget و scrollbar
        text_frame = ttk.Frame(form_frame)
        text_frame.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        
        text_widget = tk.Text(text_frame, height=4, width=35, wrap=tk.WORD)
        text_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=text_scrollbar.set)
        
        text_widget.pack(side=tk.LEFT)
        text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        coverage_details_var.text_widget = text_widget
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره",
                             command=lambda: self.save_insurance(dialog, {
                                 'vehicle_plate': vehicle_var.get(),
                                 'insurance_type': insurance_type_var.get(),
                                 'company_name': company_name_var.get(),
                                 'policy_number': policy_number_var.get(),
                                 'start_date': start_date_var.get(),
                                 'expiry_date': expiry_date_var.get(),
                                 'premium_amount': premium_amount_var.get(),
                                 'coverage_details': coverage_details_var.text_widget.get("1.0", tk.END).strip() if hasattr(coverage_details_var, 'text_widget') else ''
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
        
    def save_insurance(self, dialog, insurance_data):
        """ذخیره بیمه جدید"""
        # اعتبارسنجی
        if not insurance_data['vehicle_plate']:
            messagebox.showerror("خطا", "انتخاب خودرو الزامی است")
            return
            
        if not insurance_data['insurance_type']:
            messagebox.showerror("خطا", "نوع بیمه الزامی است")
            return
            
        if not insurance_data['company_name']:
            messagebox.showerror("خطا", "نام شرکت بیمه الزامی است")
            return
            
        if not insurance_data['policy_number']:
            messagebox.showerror("خطا", "شماره بیمه‌نامه الزامی است")
            return
            
        if not insurance_data['start_date']:
            messagebox.showerror("خطا", "تاریخ شروع الزامی است")
            return
            
        if not insurance_data['expiry_date']:
            messagebox.showerror("خطا", "تاریخ انقضا الزامی است")
            return
        
        try:
            # اعتبارسنجی ترتیب تاریخ‌ها
            is_valid, error_msg = self.validate_jalali_date_order(
                insurance_data['start_date'], 
                insurance_data['expiry_date']
            )
            if not is_valid:
                messagebox.showerror("خطا", error_msg)
                return
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در اعتبارسنجی تاریخ‌ها: {e}")
            return
            
        try:
            # استخراج شماره پلاک
            plate_number = insurance_data['vehicle_plate'].split(' ')[0]
            
            # پیدا کردن ID خودرو
            vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
            vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
            
            if not vehicle_result:
                messagebox.showerror("خطا", "خودرو یافت نشد")
                return
                
            vehicle_id = vehicle_result[0]['id']
            
            # بررسی تکراری نبودن شماره بیمه‌نامه
            policy_check_query = "SELECT COUNT(*) as count FROM insurance WHERE policy_number = ?"
            policy_result = self.db_manager.execute_query(policy_check_query, (insurance_data['policy_number'],))
            
            if policy_result and policy_result[0]['count'] > 0:
                messagebox.showerror("خطا", "شماره بیمه‌نامه تکراری است")
                return
            
            # تبدیل مبلغ به عدد
            premium_amount = None
            if insurance_data['premium_amount']:
                try:
                    premium_amount = float(insurance_data['premium_amount'].replace(',', ''))
                except:
                    messagebox.showerror("خطا", "مبلغ حق بیمه معتبر نیست")
                    return
            
            # تبدیل تاریخ‌های شمسی به میلادی برای ذخیره
            start_date_gregorian = self.convert_jalali_to_gregorian(insurance_data['start_date'])
            expiry_date_gregorian = self.convert_jalali_to_gregorian(insurance_data['expiry_date'])
            
            # درج در پایگاه داده
            query = """
                INSERT INTO insurance (
                    vehicle_id, insurance_type, company_name, policy_number,
                    start_date, expiry_date, premium_amount, coverage_details, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """
            
            self.db_manager.execute_insert(query, (
                vehicle_id,
                insurance_data['insurance_type'],
                insurance_data['company_name'],
                insurance_data['policy_number'],
                start_date_gregorian,
                expiry_date_gregorian,
                premium_amount,
                insurance_data['coverage_details']
            ))
            
            messagebox.showinfo("موفق", "بیمه با موفقیت ثبت شد")
            dialog.destroy()
            self.load_insurance()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت بیمه: {e}")

    def edit_selected_insurance(self):
        """ویرایش بیمه انتخاب شده"""
        if not self.current_insurance_id:
            messagebox.showwarning("هشدار", "لطفاً یک بیمه انتخاب کنید")
            return
            
        # دریافت اطلاعات بیمه
        query = """
            SELECT i.*, v.plate_number, v.brand, v.model
            FROM insurance i
            JOIN vehicles v ON i.vehicle_id = v.id
            WHERE i.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_insurance_id,))
        
        if not result:
            messagebox.showerror("خطا", "بیمه یافت نشد")
            return
            
        insurance = result[0]
        self.show_edit_insurance_dialog(insurance)
        
    def show_edit_insurance_dialog(self, insurance):
        """نمایش پنجره ویرایش بیمه"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش بیمه")
        dialog.geometry("650x800")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text=f"ویرایش بیمه {insurance['plate_number']}",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم - تبدیل تاریخ‌های میلادی به شمسی برای نمایش
        vehicle_var = tk.StringVar(value=f"{insurance['plate_number']} ({insurance['brand']} {insurance['model']})")
        insurance_type_var = tk.StringVar(value=insurance['insurance_type'] or '')
        company_name_var = tk.StringVar(value=insurance['company_name'] or '')
        policy_number_var = tk.StringVar(value=insurance['policy_number'] or '')
        start_date_var = tk.StringVar(value=self.convert_gregorian_to_jalali(insurance.get('start_date')))
        expiry_date_var = tk.StringVar(value=self.convert_gregorian_to_jalali(insurance.get('expiry_date')))
        premium_amount_var = tk.StringVar(value=str(insurance['premium_amount']) if insurance['premium_amount'] else '')
        coverage_details_var = tk.StringVar(value=insurance['coverage_details'] or '')
        
        # فیلدهای فرم
        row = 0
        
        # خودرو (غیرقابل تغییر)
        ttk.Label(form_frame, text="خودرو").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_entry = ttk.Entry(form_frame, textvariable=vehicle_var, width=38, state='readonly')
        vehicle_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # نوع بیمه
        ttk.Label(form_frame, text="نوع بیمه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        insurance_type_combo = ttk.Combobox(form_frame, textvariable=insurance_type_var,
                                          values=["شخص ثالث", "بیمه کامل", "کارت سلامت", "معاینه فنی"], 
                                          width=35)
        insurance_type_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # شرکت بیمه
        ttk.Label(form_frame, text="شرکت بیمه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        company_combo = ttk.Combobox(form_frame, textvariable=company_name_var,
                                   values=["ایران", "البرز", "آسیا", "پارسیان", "ملت", "تجارت نو", "کوثر", "رازی"], 
                                   width=35)
        company_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # شماره بیمه‌نامه
        ttk.Label(form_frame, text="شماره بیمه‌نامه *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=policy_number_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ شروع
        self.create_date_picker_field(form_frame, "تاریخ شروع *", start_date_var, row)
        row += 1
        
        # تاریخ انقضا
        self.create_date_picker_field(form_frame, "تاریخ انقضا *", expiry_date_var, row)
        row += 1
        
        # مبلغ حق بیمه
        ttk.Label(form_frame, text="مبلغ حق بیمه (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        premium_entry = ttk.Entry(form_frame, textvariable=premium_amount_var, width=38)
        premium_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        
        # راهنمای فرمت عدد
        ttk.Label(form_frame, text="مثال: 5000000", font=('Tahoma', 8), foreground='gray').grid(row=row, column=0, sticky='w', padx=(5, 0), pady=(35, 0))
        row += 1
        
        # جزئیات پوشش
        ttk.Label(form_frame, text="جزئیات پوشش").grid(row=row, column=1, sticky='ne', padx=5, pady=8)
        
        # فریم برای text widget و scrollbar
        text_frame = ttk.Frame(form_frame)
        text_frame.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        
        text_widget = tk.Text(text_frame, height=4, width=35, wrap=tk.WORD)
        text_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=text_scrollbar.set)
        
        text_widget.pack(side=tk.LEFT)
        text_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # پر کردن محتوا
        text_widget.insert("1.0", coverage_details_var.get())
        coverage_details_var.text_widget = text_widget
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره تغییرات",
                             command=lambda: self.update_insurance(dialog, {
                                 'insurance_type': insurance_type_var.get(),
                                 'company_name': company_name_var.get(),
                                 'policy_number': policy_number_var.get(),
                                 'start_date': start_date_var.get(),
                                 'expiry_date': expiry_date_var.get(),
                                 'premium_amount': premium_amount_var.get(),
                                 'coverage_details': coverage_details_var.text_widget.get("1.0", tk.END).strip() if hasattr(coverage_details_var, 'text_widget') else ''
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
        # فوکوس روی اولین فیلد قابل ویرایش
        insurance_type_combo.focus()
        
    def update_insurance(self, dialog, insurance_data):
        """به‌روزرسانی بیمه"""
        # اعتبارسنجی
        if not insurance_data['insurance_type']:
            messagebox.showerror("خطا", "نوع بیمه الزامی است")
            return
            
        if not insurance_data['company_name']:
            messagebox.showerror("خطا", "نام شرکت بیمه الزامی است")
            return
            
        if not insurance_data['policy_number']:
            messagebox.showerror("خطا", "شماره بیمه‌نامه الزامی است")
            return
            
        if not insurance_data['start_date']:
            messagebox.showerror("خطا", "تاریخ شروع الزامی است")
            return
            
        if not insurance_data['expiry_date']:
            messagebox.showerror("خطا", "تاریخ انقضا الزامی است")
            return
            
        try:
            # اعتبارسنجی ترتیب تاریخ‌ها
            is_valid, error_msg = self.validate_jalali_date_order(
                insurance_data['start_date'], 
                insurance_data['expiry_date']
            )
            if not is_valid:
                messagebox.showerror("خطا", error_msg)
                return
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در اعتبارسنجی تاریخ‌ها: {e}")
            return
            
        try:
            # بررسی تکراری نبودن شماره بیمه‌نامه (به جز بیمه فعلی)
            policy_check_query = "SELECT COUNT(*) as count FROM insurance WHERE policy_number = ? AND id != ?"
            policy_result = self.db_manager.execute_query(policy_check_query, 
                                                        (insurance_data['policy_number'], self.current_insurance_id))
            
            if policy_result and policy_result[0]['count'] > 0:
                messagebox.showerror("خطا", "شماره بیمه‌نامه تکراری است")
                return
            
            # تبدیل مبلغ به عدد
            premium_amount = None
            if insurance_data['premium_amount']:
                try:
                    premium_amount = float(insurance_data['premium_amount'].replace(',', ''))
                except:
                    messagebox.showerror("خطا", "مبلغ حق بیمه معتبر نیست")
                    return
            
            # تبدیل تاریخ‌های شمسی به میلادی برای ذخیره
            start_date_gregorian = self.convert_jalali_to_gregorian(insurance_data['start_date'])
            expiry_date_gregorian = self.convert_jalali_to_gregorian(insurance_data['expiry_date'])
            
            # به‌روزرسانی در پایگاه داده
            query = """
                UPDATE insurance SET
                    insurance_type = ?, company_name = ?, policy_number = ?,
                    start_date = ?, expiry_date = ?, premium_amount = ?, 
                    coverage_details = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """
            
            self.db_manager.execute_update(query, (
                insurance_data['insurance_type'],
                insurance_data['company_name'],
                insurance_data['policy_number'],
                start_date_gregorian,
                expiry_date_gregorian,
                premium_amount,
                insurance_data['coverage_details'],
                self.current_insurance_id
            ))
            
            messagebox.showinfo("موفق", "بیمه با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_insurance()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی بیمه: {e}")
            
    def delete_selected_insurance(self):
        """حذف بیمه انتخاب شده"""
        if not self.current_insurance_id:
            messagebox.showwarning("هشدار", "لطفاً یک بیمه انتخاب کنید")
            return
            
        # دریافت اطلاعات بیمه برای تأیید
        query = """
            SELECT i.policy_number, i.insurance_type, v.plate_number
            FROM insurance i
            JOIN vehicles v ON i.vehicle_id = v.id
            WHERE i.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_insurance_id,))
        
        if not result:
            messagebox.showerror("خطا", "بیمه یافت نشد")
            return
            
        insurance = result[0]
        
        # تأیید حذف
        confirmation_text = f"آیا از حذف بیمه زیر اطمینان دارید؟\n\n"
        confirmation_text += f"خودرو: {insurance['plate_number']}\n"
        confirmation_text += f"نوع بیمه: {insurance['insurance_type']}\n"
        confirmation_text += f"شماره بیمه‌نامه: {insurance['policy_number']}"
        
        if not messagebox.askyesno("تأیید حذف", confirmation_text):
            return
            
        try:
            # حذف از پایگاه داده
            query = "DELETE FROM insurance WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_insurance_id,))
            
            messagebox.showinfo("موفق", "بیمه با موفقیت حذف شد")
            self.current_insurance_id = None
            self.load_insurance()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف بیمه: {e}")
            
    def show_insurance_report(self):
        """نمایش گزارش بیمه"""
        dialog = tk.Toplevel()
        dialog.title("گزارش بیمه")
        dialog.geometry("800x600")
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="گزارش جامع بیمه",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # آمار کلی
        stats = self.get_insurance_statistics()
        
        stats_frame = ttk.LabelFrame(main_frame, text="آمار کلی", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        stats_info = f"""
کل بیمه‌ها: {stats.get('total_insurance', 0)}
بیمه‌های معتبر: {stats.get('valid_insurance', 0)}
بیمه‌های منقضی: {stats.get('expired_insurance', 0)}
در حال انقضا: {stats.get('expiring_soon', 0)}
        """
        
        ttk.Label(stats_frame, text=stats_info.strip(), font=('Tahoma', 10)).pack(anchor='w')
        
        # بیمه‌های در حال انقضا
        expiring_frame = ttk.LabelFrame(main_frame, text="بیمه‌های در حال انقضا", padding="10")
        expiring_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # جدول بیمه‌های در حال انقضا
        columns = ('خودرو', 'نوع بیمه', 'شرکت', 'تاریخ انقضا', 'باقیمانده')
        tree = ttk.Treeview(expiring_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor='center')
            
        scrollbar = ttk.Scrollbar(expiring_frame, orient=tk.VERTICAL, command=tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # بارگذاری بیمه‌های در حال انقضا
        expiring_insurance = self.get_expiring_insurance()
        for insurance in expiring_insurance:
            expiry_jalali = self.convert_gregorian_to_jalali(insurance.get('expiry_date'))
            _, days_text, _ = self.get_insurance_status_and_days(expiry_jalali)
                
            tree.insert('', 'end', values=(
                insurance['plate_number'],
                insurance['insurance_type'],
                insurance['company_name'],
                expiry_jalali,
                days_text
            ))
        
        # دکمه‌های عمل
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        export_btn = ttk.Button(button_frame, text="📊 صدور گزارش Excel",
                               command=lambda: self.export_insurance_report())
        export_btn.pack(side=tk.LEFT)
        
        close_btn = ttk.Button(button_frame, text="بستن",
                              command=dialog.destroy)
        close_btn.pack(side=tk.RIGHT)
        
    def export_insurance_report(self):
        """صدور گزارش Excel"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="ذخیره گزارش بیمه"
            )
            
            if filename:
                # دریافت تمام اطلاعات بیمه
                query = """
                    SELECT 
                        v.plate_number as 'شماره پلاک',
                        v.brand as 'برند',
                        v.model as 'مدل',
                        i.insurance_type as 'نوع بیمه',
                        i.company_name as 'شرکت بیمه',
                        i.policy_number as 'شماره بیمه‌نامه',
                        i.start_date as 'تاریخ شروع میلادی',
                        i.expiry_date as 'تاریخ انقضا میلادی',
                        i.premium_amount as 'مبلغ حق بیمه',
                        i.coverage_details as 'جزئیات پوشش'
                    FROM insurance i
                    JOIN vehicles v ON i.vehicle_id = v.id
                    ORDER BY i.expiry_date
                """
                
                result = self.db_manager.execute_query(query)
                
                # ایجاد DataFrame
                import pandas as pd
                df = pd.DataFrame(result)
                
                # اضافه کردن ستون‌های تاریخ شمسی و وضعیت
                if not df.empty:
                    df['تاریخ شروع شمسی'] = df['تاریخ شروع میلادی'].apply(
                        lambda x: self.convert_gregorian_to_jalali(x) if x else '-'
                    )
                    df['تاریخ انقضا شمسی'] = df['تاریخ انقضا میلادی'].apply(
                        lambda x: self.convert_gregorian_to_jalali(x) if x else '-'
                    )
                    df['وضعیت'] = df['تاریخ انقضا شمسی'].apply(
                        lambda x: self.get_insurance_status_and_days(x)[0]
                    )
                    df['روزهای باقی‌مانده'] = df['تاریخ انقضا شمسی'].apply(
                        lambda x: self.get_insurance_status_and_days(x)[1]
                    )
                
                # ذخیره در فایل Excel
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='گزارش بیمه', index=False)
                    
                    # آمار
                    stats = self.get_insurance_statistics()
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='آمار کلی', index=False)
                
                messagebox.showinfo("موفق", "گزارش با موفقیت صادر شد")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
            
    def get_expiring_insurance(self):
        """دریافت بیمه‌های در حال انقضا (30 روز آینده و منقضی شده)"""
        query = """
            SELECT 
                v.plate_number,
                v.brand,
                v.model,
                i.insurance_type,
                i.company_name,
                i.expiry_date
            FROM insurance i
            JOIN vehicles v ON i.vehicle_id = v.id
            WHERE i.expiry_date IS NOT NULL
            ORDER BY i.expiry_date
        """
        
        result = self.db_manager.execute_query(query)
        
        # فیلتر کردن بیمه‌های در حال انقضا بر اساس تاریخ شمسی
        filtered_result = []
        for insurance in result:
            expiry_jalali = self.convert_gregorian_to_jalali(insurance.get('expiry_date'))
            days_diff = self.calculate_days_difference_jalali(expiry_jalali)
            
            # شامل بیمه‌های منقضی شده یا 30 روز آینده
            if days_diff is not None and days_diff <= 30:
                filtered_result.append(insurance)
        
        return filtered_result
        
    def get_insurance_statistics(self):
        """دریافت آمار بیمه بر اساس تاریخ شمسی"""
        query = """
            SELECT 
                COUNT(*) as total_insurance
            FROM insurance i
        """
        result = self.db_manager.execute_query(query)
        
        total = result[0]['total_insurance'] if result else 0
        
        # محاسبه آمار بر اساس تاریخ شمسی
        valid_count = 0
        expired_count = 0
        expiring_count = 0
        
        # دریافت تمام بیمه‌ها برای محاسبه دقیق آمار
        all_query = "SELECT expiry_date FROM insurance WHERE expiry_date IS NOT NULL"
        all_result = self.db_manager.execute_query(all_query)
        
        for insurance in all_result:
            expiry_jalali = self.convert_gregorian_to_jalali(insurance.get('expiry_date'))
            days_diff = self.calculate_days_difference_jalali(expiry_jalali)
            
            if days_diff is not None:
                if days_diff < 0:
                    expired_count += 1
                elif days_diff <= 30:
                    expiring_count += 1
                else:
                    valid_count += 1
        
        return {
            'total_insurance': total,
            'valid_insurance': valid_count,
            'expired_insurance': expired_count,
            'expiring_soon': expiring_count
        }
        
    def show_insurance_documents(self):
        """نمایش پنجره مدیریت اسناد بیمه"""
        if not self.current_insurance_id:
            messagebox.showwarning("هشدار", "لطفاً یک بیمه انتخاب کنید")
            return
            
        # دریافت اطلاعات بیمه
        query = """
            SELECT i.policy_number, i.insurance_type, i.start_date, v.plate_number, v.brand, v.model
            FROM insurance i
            JOIN vehicles v ON i.vehicle_id = v.id
            WHERE i.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_insurance_id,))
        
        if not result:
            messagebox.showerror("خطا", "بیمه یافت نشد")
            return
            
        insurance = result[0]
        insurance_name = f"بیمه {insurance['insurance_type']} - {insurance['plate_number']} ({insurance['policy_number']})"
        
        # نمایش پنجره مدیریت اسناد
        self.document_viewer.show_documents_window(
            None, 'insurance', self.current_insurance_id, insurance_name
        )

    def get_insurance_alerts(self):
        """دریافت هشدارهای بیمه برای داشبورد بر اساس تاریخ شمسی"""
        alerts = []
        
        # بیمه‌های منقضی شده و در حال انقضا
        query = """
            SELECT v.plate_number, i.insurance_type, i.expiry_date
            FROM insurance i
            JOIN vehicles v ON i.vehicle_id = v.id
            WHERE i.expiry_date IS NOT NULL
            ORDER BY i.expiry_date DESC
            LIMIT 10
        """
        
        result = self.db_manager.execute_query(query)
        
        for insurance in result:
            expiry_jalali = self.convert_gregorian_to_jalali(insurance.get('expiry_date'))
            days_diff = self.calculate_days_difference_jalali(expiry_jalali)
            
            if days_diff is not None:
                if days_diff < 0:
                    # منقضی شده
                    alerts.append({
                        'type': 'error',
                        'title': 'بیمه منقضی شده',
                        'message': f"بیمه {insurance['insurance_type']} خودرو {insurance['plate_number']} {abs(days_diff)} روز پیش منقضی شده"
                    })
                elif days_diff <= 30:
                    # در حال انقضا
                    alerts.append({
                        'type': 'warning',
                        'title': 'بیمه در حال انقضا',
                        'message': f"بیمه {insurance['insurance_type']} خودرو {insurance['plate_number']} تا {days_diff} روز دیگر منقضی می‌شود"
                    })
            
            # محدود کردن تعداد هشدارها
            if len(alerts) >= 10:
                break
        
        return alerts
