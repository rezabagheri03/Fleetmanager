#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت خودروها با فیلد پلاک ستاره‌ای - فایل کامل بروزرسانی شده
"""


import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import os
import shutil
import re
from typing import List, Dict, Any, Optional, Tuple
from utils.jalali_date import JalaliDate
from utils.file_manager import FileManager, DocumentViewer


# جدول کدهای استان‌ها و شهرهای ایران - بروزرسانی شده
PROVINCE_CODES = {
    # آذربایجان شرقی
    '15': 'آذربایجان شرقی', '25': 'آذربایجان شرقی', '45': 'آذربایجان شرقی',
    # آذربایجان غربی
    '17': 'آذربایجان غربی', '27': 'آذربایجان غربی', '37': 'آذربایجان غربی',
    # اردبیل
    '18': 'اردبیل', '28': 'اردبیل', '38': 'اردبیل',
    # اصفهان
    '13': 'اصفهان', '53': 'اصفهان', '67': 'اصفهان', '23': 'اصفهان', '43': 'اصفهان',
    # البرز
    '68': 'البرز', '78': 'البرز', '21': 'البرز', '30': 'البرز', '38': 'البرز',
    # ایلام
    '98': 'ایلام', '88': 'ایلام',
    # بوشهر
    '48': 'بوشهر', '58': 'بوشهر', '68': 'بوشهر',
    # تهران
    '11': 'تهران', '22': 'تهران', '33': 'تهران', '44': 'تهران', '55': 'تهران',
    '66': 'تهران', '77': 'تهران', '88': 'تهران', '99': 'تهران', '10': 'تهران',
    '20': 'تهران', '40': 'تهران', '50': 'تهران', '60': 'تهران', '21': 'تهران',
    '38': 'تهران', '78': 'تهران', '21': 'تهران', '30': 'تهران', '38': 'تهران',
    # چهارمحال و بختیاری
    '71': 'چهارمحال و بختیاری', '81': 'چهارمحال و بختیاری',
    # خراسان جنوبی
    '94': 'خراسان جنوبی', '84': 'خراسان جنوبی',
    # خراسان رضوی
    '12': 'خراسان رضوی', '32': 'خراسان رضوی', '42': 'خراسان رضوی', '36': 'خراسان رضوی',
    '74': 'خراسان رضوی', '52': 'خراسان رضوی', '62': 'خراسان رضوی', '72': 'خراسان رضوی',
    # خراسان شمالی
    '95': 'خراسان شمالی', '85': 'خراسان شمالی',
    # خوزستان
    '14': 'خوزستان', '24': 'خوزستان', '34': 'خوزستان', '44': 'خوزستان', '54': 'خوزستان',
    # زنجان
    '19': 'زنجان', '29': 'زنجان', '39': 'زنجان',
    # سمنان
    '97': 'سمنان', '87': 'سمنان',
    # سیستان و بلوچستان
    '80': 'سیستان و بلوچستان', '90': 'سیستان و بلوچستان',
    # فارس
    '63': 'فارس', '73': 'فارس', '83': 'فارس', '93': 'فارس', '43': 'فارس', '53': 'فارس',
    # قزوین
    '79': 'قزوین', '89': 'قزوین',
    # قم
    '16': 'قم', '26': 'قم',
    # کردستان
    '51': 'کردستان', '61': 'کردستان', '71': 'کردستان',
    # کرمان
    '46': 'کرمان', '76': 'کرمان', '56': 'کرمان', '66': 'کرمان',
    # کرمانشاه
    '19': 'کرمانشاه', '29': 'کرمانشاه', '39': 'کرمانشاه',
    # کهگیلویه و بویراحمد
    '51': 'کهگیلویه و بویراحمد', '61': 'کهگیلویه و بویراحمد', '71': 'کهگیلویه و بویراحمد',
    # گلستان
    '59': 'گلستان', '69': 'گلستان', '79': 'گلستان',
    # گیلان
    '46': 'گیلان', '76': 'گیلان', '56': 'گیلان', '66': 'گیلان',
    # لرستان
    '31': 'لرستان', '41': 'لرستان', '51': 'لرستان',
    # مازندران
    '62': 'مازندران', '72': 'مازندران', '82': 'مازندران', '92': 'مازندران',
    '42': 'مازندران', '52': 'مازندران',
    # مرکزی
    '47': 'مرکزی', '57': 'مرکزی', '67': 'مرکزی',
    # هرمزگان
    '84': 'هرمزگان', '94': 'هرمزگان',
    # همدان
    '18': 'همدان', '28': 'همدان', '38': 'همدان',
    # یزد
    '53': 'یزد', '63': 'یزد', '73': 'یزد'
}


class VehicleManager:
    """مدیریت خودروها"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.vehicles_data = []
        self.current_vehicle_id = None
        self.file_manager = FileManager(db_manager)
        self.document_viewer = DocumentViewer(self.file_manager)
    
    def create_plate_star_input_frame(self, parent, plate_vars=None):
        """ایجاد فیلد پلاک ستاره‌ای بدون راهنما و مثال"""
        if plate_vars is None:
            plate_vars = {
                'part1': tk.StringVar(),  # دو رقم اول
                'letter': tk.StringVar(), # حرف
                'part2': tk.StringVar(),  # سه رقم وسط
                'province': tk.StringVar() # کد استان
            }
        
        # فریم اصلی پلاک
        plate_frame = ttk.Frame(parent)
        
        # عنوان
        title_label = ttk.Label(plate_frame, text="شماره پلاک:", font=('Tahoma', 10, 'bold'))
        title_label.pack(anchor='w', pady=(0, 3))
        
        # فریم ورودی پلاک
        input_frame = ttk.Frame(plate_frame)
        input_frame.pack(fill=tk.X)
        
        # فریم شبیه‌سازی پلاک ایرانی - کوچک‌تر شده
        plate_container = ttk.Frame(input_frame, relief='solid', borderwidth=2, padding=5)
        plate_container.pack(pady=3)
        
        # قسمت بالای پلاک (I.R. IRAN) - کوچک‌تر شده
        iran_frame = ttk.Frame(plate_container)
        iran_frame.pack(fill=tk.X, pady=(0, 2))
        
        ttk.Label(iran_frame, text="🇮🇷", font=('Arial', 10)).pack(side=tk.LEFT)
        ttk.Label(iran_frame, text="I.R. IRAN", font=('Arial', 7, 'bold')).pack(side=tk.LEFT, padx=(3, 0))
        
        # فریم اصلی اعداد و حروف
        main_plate_frame = ttk.Frame(plate_container)
        main_plate_frame.pack(fill=tk.X, pady=2)
        
        # قسمت اصلی پلاک (از چپ به راست)
        # کد استان (سمت چپ) - کوچک‌تر شده
        province_frame = ttk.Frame(main_plate_frame, relief='solid', borderwidth=1, padding=2)
        province_frame.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Label(province_frame, text="ایران", font=('Tahoma', 7)).pack()
        province_entry = tk.Entry(province_frame, textvariable=plate_vars['province'], 
                                 width=3, font=('Tahoma', 14, 'bold'), 
                                 justify='center', relief='flat')
        province_entry.pack()
        
        # قسمت اعداد و حروف (سمت راست) - کوچک‌تر شده
        numbers_frame = ttk.Frame(main_plate_frame)
        numbers_frame.pack(side=tk.LEFT)
        
        # دو رقم اول
        part1_entry = tk.Entry(numbers_frame, textvariable=plate_vars['part1'], 
                              width=3, font=('Tahoma', 16, 'bold'), 
                              justify='center', relief='flat')
        part1_entry.pack(side=tk.LEFT, padx=1)
        
        # حرف
        letter_entry = tk.Entry(numbers_frame, textvariable=plate_vars['letter'], 
                               width=2, font=('Tahoma', 16, 'bold'), 
                               justify='center', relief='flat')
        letter_entry.pack(side=tk.LEFT, padx=1)
        
        # سه رقم وسط
        part2_entry = tk.Entry(numbers_frame, textvariable=plate_vars['part2'], 
                              width=4, font=('Tahoma', 16, 'bold'), 
                              justify='center', relief='flat')
        part2_entry.pack(side=tk.LEFT, padx=1)
        
        # نمایش اطلاعات استان - کوچک‌تر شده
        self.plate_info_label = ttk.Label(plate_frame, text="", 
                                         font=('Tahoma', 9, 'bold'), foreground='green')
        self.plate_info_label.pack(pady=2)
        
        # تنظیم placeholder ها
        self._set_placeholder(part1_entry, "**")
        self._set_placeholder(letter_entry, "*")
        self._set_placeholder(part2_entry, "***")
        self._set_placeholder(province_entry, "**")
        
        # تنظیم validation ها
        part1_entry.bind('<KeyRelease>', lambda e: self._validate_numbers(plate_vars['part1'], 2))
        part2_entry.bind('<KeyRelease>', lambda e: self._validate_numbers(plate_vars['part2'], 3))
        province_entry.bind('<KeyRelease>', lambda e: self._validate_province(plate_vars))
        letter_entry.bind('<KeyRelease>', lambda e: self._validate_letter(plate_vars['letter']))
        
        # تنظیم Tab Order
        part1_entry.bind('<Return>', lambda e: letter_entry.focus())
        letter_entry.bind('<Return>', lambda e: part2_entry.focus())
        part2_entry.bind('<Return>', lambda e: province_entry.focus())
        
        # ذخیره reference ها
        plate_frame.plate_vars = plate_vars
        plate_frame.entries = {
            'part1': part1_entry,
            'letter': letter_entry,
            'part2': part2_entry,
            'province': province_entry
        }
        
        return plate_frame
    
    def _set_placeholder(self, entry, placeholder):
        """تنظیم placeholder برای فیلدها"""
        entry.insert(0, placeholder)
        entry.config(foreground='gray')
        
        def on_focus_in(event):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.config(foreground='black')
        
        def on_focus_out(event):
            if entry.get() == '':
                entry.insert(0, placeholder)
                entry.config(foreground='gray')
        
        entry.bind('<FocusIn>', on_focus_in)
        entry.bind('<FocusOut>', on_focus_out)
    
    def _validate_numbers(self, var, max_length):
        """اعتبارسنجی اعداد"""
        value = var.get()
        # فقط اعداد مجاز
        numeric_value = re.sub(r'[^\d]', '', value)
        if len(numeric_value) > max_length:
            numeric_value = numeric_value[:max_length]
        var.set(numeric_value)
    
    def _validate_letter(self, var):
        """اعتبارسنجی حرف"""
        value = var.get()
        # فقط یک حرف فارسی یا انگلیسی
        valid_letters = 'آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیABCDEFGHIJKLMNOPQRSTUVWXYZ'
        if value and value[-1] in valid_letters:
            var.set(value[-1])
        elif value:
            var.set('')
    
    def _validate_province(self, plate_vars):
        """اعتبارسنجی کد استان و نمایش نام"""
        province_code = plate_vars['province'].get()
        if len(province_code) == 2 and province_code.isdigit():
            province_name = PROVINCE_CODES.get(province_code, 'کد نامشخص')
            if hasattr(self, 'plate_info_label'):
                self.plate_info_label.config(text=f"استان: {province_name}")
        else:
            if hasattr(self, 'plate_info_label'):
                self.plate_info_label.config(text="")
    
    def get_plate_from_fields(self, plate_vars):
        """دریافت پلاک کامل از فیلدها"""
        part1 = plate_vars['part1'].get()
        letter = plate_vars['letter'].get()
        part2 = plate_vars['part2'].get()
        province = plate_vars['province'].get()
        
        # بررسی خالی نبودن فیلدها
        if not all([part1, letter, part2, province]):
            return ""
        
        # بررسی placeholder ها
        if part1 == "**" or letter == "*" or part2 == "***" or province == "**":
            return ""
        
        return f"{part1}{letter}{part2}{province}"
    
    def set_plate_to_fields(self, plate_vars, plate_number):
        """تنظیم مقادیر فیلدها از پلاک"""
        if not plate_number:
            return
        
        # تجزیه پلاک
        match = re.match(r'^(\d{2})([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیA-Z])(\d{3})(\d{2})$', plate_number.replace('-', ''))
        
        if match:
            part1, letter, part2, province = match.groups()
            plate_vars['part1'].set(part1)
            plate_vars['letter'].set(letter)
            plate_vars['part2'].set(part2)
            plate_vars['province'].set(province)
    
    def validate_complete_plate(self, plate_vars):
        """اعتبارسنجی پلاک کامل"""
        plate_number = self.get_plate_from_fields(plate_vars)
        
        if not plate_number:
            return False, "لطفاً تمام قسمت‌های پلاک را تکمیل کنید"
        
        if len(plate_number) != 8:
            return False, "فرمت پلاک صحیح نیست"
        
        # بررسی فرمت
        pattern = r'^(\d{2})([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیA-Z])(\d{3})(\d{2})$'
        if not re.match(pattern, plate_number):
            return False, "فرمت پلاک صحیح نیست"
        
        return True, ""
    
    def format_plate_display(self, plate_number):
        """فرمت‌بندی پلاک برای نمایش"""
        if not plate_number:
            return ""
        
        match = re.match(r'^(\d{2})([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیA-Z])(\d{3})(\d{2})$', plate_number.replace('-', ''))
        
        if match:
            part1, letter, part2, province = match.groups()
            province_name = PROVINCE_CODES.get(province, f'کد {province}')
            return f"{part1}{letter}{part2} - ایران {province} ({province_name})"
        
        return plate_number
    
    def create_vehicle_management(self, parent):
        """ایجاد رابط مدیریت خودروها"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت خودروها",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات با style های قبلی
        add_btn = ttk.Button(buttons_frame, text="➕ افزودن خودرو جدید",
                            command=self.show_add_vehicle_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_vehicle,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_vehicle,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه مدیریت اسناد
        documents_btn = ttk.Button(buttons_frame, text="📁 اسناد",
                                  command=self.show_vehicle_documents,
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
        search_entry.bind('<KeyRelease>', self.filter_vehicles)
        
        # فیلتر وضعیت
        ttk.Label(search_frame, text="وضعیت:").pack(side=tk.RIGHT, padx=(10, 5))
        self.status_filter = tk.StringVar(value="همه")
        status_combo = ttk.Combobox(search_frame, textvariable=self.status_filter,
                                   values=["همه", "فعال", "غیرفعال", "نیاز به تعمیر", "در حال سرویس"],
                                   state="readonly", width=15)
        status_combo.pack(side=tk.RIGHT, padx=5)
        status_combo.bind('<<ComboboxSelected>>', self.filter_vehicles)
        
        # فیلتر نوع خودرو
        ttk.Label(search_frame, text="نوع:").pack(side=tk.RIGHT, padx=(10, 5))
        self.type_filter = tk.StringVar(value="همه")
        type_combo = ttk.Combobox(search_frame, textvariable=self.type_filter,
                                 values=["همه", "سواری", "وانت", "اتوبوس", "موتورسیکلت"],
                                 state="readonly", width=15)
        type_combo.pack(side=tk.RIGHT, padx=5)
        type_combo.bind('<<ComboboxSelected>>', self.filter_vehicles)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول خودروها
        columns = ('پلاک', 'استان', 'برند', 'مدل', 'سال', 'نوع', 'وضعیت', 'کیلومتر', 'راننده')
        self.vehicles_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        for col in columns:
            self.vehicles_tree.heading(col, text=col)
            if col == 'پلاک':
                self.vehicles_tree.column(col, width=150, anchor='center')
            elif col == 'استان':
                self.vehicles_tree.column(col, width=120, anchor='center')
            else:
                self.vehicles_tree.column(col, width=120, anchor='center')
            
        # نوار اسکرول
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.vehicles_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.vehicles_tree.configure(yscrollcommand=scrollbar.set)
        self.vehicles_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.vehicles_tree.bind('<<TreeviewSelect>>', self.on_vehicle_select)
        
        # بارگذاری داده‌ها
        self.load_vehicles()
        
    def load_vehicles(self):
        """بارگذاری لیست خودروها با ترتیب صحیح پلاک"""
        # پاک کردن جدول
        for item in self.vehicles_tree.get_children():
            self.vehicles_tree.delete(item)
            
        # دریافت داده‌ها
        query = """
            SELECT v.*, d.first_name || ' ' || d.last_name as driver_name
            FROM vehicles v
            LEFT JOIN drivers d ON v.assigned_driver_id = d.id
            ORDER BY v.plate_number
        """
        self.vehicles_data = self.db_manager.execute_query(query)
        
        # اضافه کردن به جدول
        for vehicle in self.vehicles_data:
            # تجزیه صحیح پلاک
            plate_clean = vehicle['plate_number'].replace('-', '')
            match = re.match(r'^(\d{2})([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیA-Z])(\d{3})(\d{2})$', plate_clean)
            
            if match:
                part1, letter, part2, province = match.groups()
                # ✅ ترتیب صحیح: دو رقم + حرف + سه رقم (بخش اصلی پلاک)
                main_plate = f"{part1}{letter}{part2}"
                province_name = PROVINCE_CODES.get(province, f'کد {province}')
            else:
                main_plate = vehicle['plate_number']
                province_name = '-'
            
            self.vehicles_tree.insert('', 'end', values=(
                main_plate,           # ✅ پلاک اصلی: 12ب345
                province_name,        # ✅ نام استان: فارس
                vehicle['brand'],
                vehicle['model'],
                vehicle['year'],
                vehicle['vehicle_type'],
                vehicle['status'],
                f"{vehicle['current_kilometer']:,}",
                vehicle['driver_name'] or '-'
            ))
            
    def filter_vehicles(self, event=None):
        """فیلتر کردن خودروها با ترتیب صحیح پلاک"""
        search_term = self.search_var.get().lower()
        status_filter = self.status_filter.get()
        type_filter = self.type_filter.get()
        
        # پاک کردن جدول
        for item in self.vehicles_tree.get_children():
            self.vehicles_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for vehicle in self.vehicles_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{vehicle['plate_number']} {vehicle['brand']} {vehicle['model']}".lower()
                if search_term not in searchable_text:
                    continue
                    
            # فیلتر وضعیت
            if status_filter != "همه" and vehicle['status'] != status_filter:
                continue
                
            # فیلتر نوع
            if type_filter != "همه" and vehicle['vehicle_type'] != type_filter:
                continue
                
            # تجزیه صحیح پلاک
            plate_clean = vehicle['plate_number'].replace('-', '')
            match = re.match(r'^(\d{2})([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیA-Z])(\d{3})(\d{2})$', plate_clean)
            
            if match:
                part1, letter, part2, province = match.groups()
                # ✅ ترتیب صحیح
                main_plate = f"{part1}{letter}{part2}"
                province_name = PROVINCE_CODES.get(province, f'کد {province}')
            else:
                main_plate = vehicle['plate_number']
                province_name = '-'
            
            self.vehicles_tree.insert('', 'end', values=(
                main_plate,           # ✅ 12ب345
                province_name,        # ✅ فارس
                vehicle['brand'],
                vehicle['model'],
                vehicle['year'],
                vehicle['vehicle_type'],
                vehicle['status'],
                f"{vehicle['current_kilometer']:,}",
                vehicle.get('driver_name', '-')
            ))
            
    def on_vehicle_select(self, event):
        """انتخاب خودرو"""
        selection = self.vehicles_tree.selection()
        if selection:
            item = self.vehicles_tree.item(selection[0])
            displayed_main_plate = item['values'][0]
            displayed_province = item['values'][1]
            
            # پیدا کردن ID خودرو
            for vehicle in self.vehicles_data:
                plate_clean = vehicle['plate_number'].replace('-', '')
                match = re.match(r'^(\d{2})([آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیA-Z])(\d{3})(\d{2})$', plate_clean)
                
                if match:
                    part1, letter, part2, province = match.groups()
                    main_plate = f"{part1}{letter}{part2}"
                    province_name = PROVINCE_CODES.get(province, f'کد {province}')
                else:
                    main_plate = vehicle['plate_number']
                    province_name = '-'
                
                if main_plate == displayed_main_plate and province_name == displayed_province:
                    self.current_vehicle_id = vehicle['id']
                    break
                    
    def show_vehicle_documents(self):
        """نمایش پنجره مدیریت اسناد خودرو"""
        if not self.current_vehicle_id:
            messagebox.showwarning("هشدار", "لطفاً یک خودرو انتخاب کنید")
            return
            
        # دریافت اطلاعات خودرو
        query = "SELECT plate_number, brand, model FROM vehicles WHERE id = ?"
        result = self.db_manager.execute_query(query, (self.current_vehicle_id,))
        
        if not result:
            messagebox.showerror("خطا", "خودرو یافت نشد")
            return
            
        vehicle = result[0]
        formatted_plate = self.format_plate_display(vehicle['plate_number'])
        vehicle_name = f"{formatted_plate} ({vehicle['brand']} {vehicle['model']})"
        
        # نمایش پنجره مدیریت اسناد
        self.document_viewer.show_documents_window(
            None, 'vehicle', self.current_vehicle_id, vehicle_name
        )
    
    def show_add_vehicle_dialog(self):
        """نمایش پنجره افزودن خودرو"""
        dialog = tk.Toplevel()
        dialog.title("افزودن خودرو جدید")
        dialog.geometry("650x580")  # 🔧 کوچک‌تر شده از 800x850
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی با padding کمتر
        main_frame = ttk.Frame(dialog, padding="10")  # 🔧 کم شده از 15
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان کوچک‌تر
        title_label = ttk.Label(main_frame, text="اطلاعات خودرو جدید",
                               font=('Tahoma', 12, 'bold'))  # 🔧 کم شده از 14
        title_label.pack(pady=(0, 10))  # 🔧 کم شده از 20
        
        # فریم پلاک
        plate_frame = self.create_plate_star_input_frame(main_frame)
        plate_frame.pack(fill=tk.X, pady=(0, 10))  # 🔧 کم شده از 15
        
        # فرم اطلاعات
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        chassis_var = tk.StringVar()
        brand_var = tk.StringVar()
        model_var = tk.StringVar()
        year_var = tk.StringVar()
        fuel_type_var = tk.StringVar()
        engine_capacity_var = tk.StringVar()
        vehicle_type_var = tk.StringVar()
        unit_var = tk.StringVar()
        status_var = tk.StringVar(value="فعال")
        kilometer_var = tk.StringVar()
        
        # فیلدهای فرم
        fields = [
            ("شماره شاسی", chassis_var, "entry"),
            ("برند *", brand_var, "entry"),
            ("مدل *", model_var, "entry"),
            ("سال ساخت", year_var, "entry"),
            ("نوع سوخت", fuel_type_var, "combobox", ["بنزین", "دیزل", "هیبرید", "الکتریکی"]),  # اصلاح شده
            ("ظرفیت موتور (لیتر)", engine_capacity_var, "entry"),
            ("نوع خودرو", vehicle_type_var, "combobox", ["سواری", "وانت", "اتوبوس", "موتورسیکلت", "سایر"]),
            ("واحد سازمانی", unit_var, "entry"),
            ("وضعیت", status_var, "combobox", ["فعال", "غیرفعال", "نیاز به تعمیر", "در حال سرویس"]),
            ("کیلومتر فعلی", kilometer_var, "entry")
        ]
        
        row = 0
        for label_text, var, field_type, *args in fields:
            ttk.Label(form_frame, text=label_text).grid(row=row, column=1, sticky='e', padx=5, pady=2)  # 🔧 کم شده از 5
            
            if field_type == "entry":
                ttk.Entry(form_frame, textvariable=var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=2)
            elif field_type == "combobox":
                combo = ttk.Combobox(form_frame, textvariable=var, values=args[0], width=27)
                combo.grid(row=row, column=0, sticky='w', padx=5, pady=2)
                
            row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(15, 0))  # 🔧 کم شده از 20
        
        save_btn = ttk.Button(button_frame, text="ذخیره",
                             command=lambda: self.save_vehicle(dialog, plate_frame.plate_vars, {
                                 'chassis_number': chassis_var.get(),
                                 'brand': brand_var.get(),
                                 'model': model_var.get(),
                                 'year': year_var.get(),
                                 'fuel_type': fuel_type_var.get(),
                                 'engine_capacity': engine_capacity_var.get(),
                                 'vehicle_type': vehicle_type_var.get(),
                                 'organizational_unit': unit_var.get(),
                                 'status': status_var.get(),
                                 'current_kilometer': kilometer_var.get()
                             }))
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
    def save_vehicle(self, dialog, plate_vars, vehicle_data):
        """ذخیره خودرو جدید"""
        # اعتبارسنجی پلاک
        is_valid, error_msg = self.validate_complete_plate(plate_vars)
        if not is_valid:
            messagebox.showerror("خطا", error_msg)
            return
            
        if not vehicle_data['brand']:
            messagebox.showerror("خطا", "برند خودرو الزامی است")
            return
            
        if not vehicle_data['model']:
            messagebox.showerror("خطا", "مدل خودرو الزامی است")
            return
            
        try:
            # دریافت پلاک کامل
            plate_number = self.get_plate_from_fields(plate_vars)
            
            # بررسی تکراری نبودن پلاک
            check_query = "SELECT COUNT(*) as count FROM vehicles WHERE plate_number = ?"
            result = self.db_manager.execute_query(check_query, (plate_number,))
            if result and result[0]['count'] > 0:
                messagebox.showerror("خطا", "شماره پلاک تکراری است")
                return
            
            # تبدیل کیلومتر به عدد
            kilometer = int(vehicle_data['current_kilometer']) if vehicle_data['current_kilometer'] else 0
            
            # درج در پایگاه داده
            query = """
                INSERT INTO vehicles (
                    plate_number, chassis_number, brand, model, year, fuel_type,
                    engine_capacity, vehicle_type, organizational_unit, status, current_kilometer
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            self.db_manager.execute_insert(query, (
                plate_number,
                vehicle_data['chassis_number'],
                vehicle_data['brand'],
                vehicle_data['model'],
                vehicle_data['year'],
                vehicle_data['fuel_type'],
                vehicle_data['engine_capacity'],
                vehicle_data['vehicle_type'],
                vehicle_data['organizational_unit'],
                vehicle_data['status'],
                kilometer
            ))
            
            messagebox.showinfo("موفق", "خودرو با موفقیت اضافه شد")
            dialog.destroy()
            self.load_vehicles()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره خودرو: {e}")
    
    def edit_selected_vehicle(self):
        """ویرایش خودرو انتخاب شده"""
        if not self.current_vehicle_id:
            messagebox.showwarning("هشدار", "لطفاً یک خودرو انتخاب کنید")
            return
            
        # دریافت اطلاعات خودرو
        query = "SELECT * FROM vehicles WHERE id = ?"
        result = self.db_manager.execute_query(query, (self.current_vehicle_id,))
        
        if not result:
            messagebox.showerror("خطا", "خودرو یافت نشد")
            return
            
        vehicle = result[0]
        self.show_edit_vehicle_dialog(vehicle)
        
    def show_edit_vehicle_dialog(self, vehicle):
        """نمایش پنجره ویرایش خودرو"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش خودرو")
        dialog.geometry("650x580")  # 🔧 کوچک‌تر شده از 800x850
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی با padding کمتر
        main_frame = ttk.Frame(dialog, padding="10")  # 🔧 کم شده از 15
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان کوچک‌تر
        title_label = ttk.Label(main_frame, text=f"ویرایش خودرو {vehicle['plate_number']}",
                               font=('Tahoma', 12, 'bold'))  # 🔧 کم شده از 14
        title_label.pack(pady=(0, 10))  # 🔧 کم شده از 20
        
        # فریم پلاک
        plate_frame = self.create_plate_star_input_frame(main_frame)
        plate_frame.pack(fill=tk.X, pady=(0, 10))  # 🔧 کم شده از 15
        
        # تنظیم مقادیر پلاک موجود
        self.set_plate_to_fields(plate_frame.plate_vars, vehicle['plate_number'])
        
        # فرم اطلاعات
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم با مقادیر موجود
        chassis_var = tk.StringVar(value=vehicle['chassis_number'] or '')
        brand_var = tk.StringVar(value=vehicle['brand'])
        model_var = tk.StringVar(value=vehicle['model'])
        year_var = tk.StringVar(value=str(vehicle['year']) if vehicle['year'] else '')
        fuel_type_var = tk.StringVar(value=vehicle['fuel_type'] or '')
        engine_capacity_var = tk.StringVar(value=str(vehicle['engine_capacity']) if vehicle['engine_capacity'] else '')
        vehicle_type_var = tk.StringVar(value=vehicle['vehicle_type'] or '')
        unit_var = tk.StringVar(value=vehicle['organizational_unit'] or '')
        status_var = tk.StringVar(value=vehicle['status'])
        kilometer_var = tk.StringVar(value=str(vehicle['current_kilometer']))
        
        # فیلدهای فرم
        fields = [
            ("شماره شاسی", chassis_var, "entry"),
            ("برند *", brand_var, "entry"),
            ("مدل *", model_var, "entry"),
            ("سال ساخت", year_var, "entry"),
            ("نوع سوخت", fuel_type_var, "combobox", ["بنزین", "دیزل", "هیبرید", "الکتریکی"]),  # اصلاح شده
            ("ظرفیت موتور (لیتر)", engine_capacity_var, "entry"),
            ("نوع خودرو", vehicle_type_var, "combobox", ["سواری", "وانت", "اتوبوس", "موتورسیکلت", "سایر"]),
            ("واحد سازمانی", unit_var, "entry"),
            ("وضعیت", status_var, "combobox", ["فعال", "غیرفعال", "نیاز به تعمیر", "در حال سرویس"]),
            ("کیلومتر فعلی", kilometer_var, "entry")
        ]
        
        row = 0
        for label_text, var, field_type, *args in fields:
            ttk.Label(form_frame, text=label_text).grid(row=row, column=1, sticky='e', padx=5, pady=2)  # 🔧 کم شده از 5
            
            if field_type == "entry":
                ttk.Entry(form_frame, textvariable=var, width=30).grid(row=row, column=0, sticky='w', padx=5, pady=2)
            elif field_type == "combobox":
                combo = ttk.Combobox(form_frame, textvariable=var, values=args[0], width=27)
                combo.grid(row=row, column=0, sticky='w', padx=5, pady=2)
                
            row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(15, 0))  # 🔧 کم شده از 20
        
        save_btn = ttk.Button(button_frame, text="ذخیره تغییرات",
                             command=lambda: self.update_vehicle(dialog, plate_frame.plate_vars, {
                                 'chassis_number': chassis_var.get(),
                                 'brand': brand_var.get(),
                                 'model': model_var.get(),
                                 'year': year_var.get(),
                                 'fuel_type': fuel_type_var.get(),
                                 'engine_capacity': engine_capacity_var.get(),
                                 'vehicle_type': vehicle_type_var.get(),
                                 'organizational_unit': unit_var.get(),
                                 'status': status_var.get(),
                                 'current_kilometer': kilometer_var.get()
                             }))
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
    
    def update_vehicle(self, dialog, plate_vars, vehicle_data):
        """به‌روزرسانی خودرو"""
        # اعتبارسنجی پلاک
        is_valid, error_msg = self.validate_complete_plate(plate_vars)
        if not is_valid:
            messagebox.showerror("خطا", error_msg)
            return
            
        if not vehicle_data['brand']:
            messagebox.showerror("خطا", "برند خودرو الزامی است")
            return
            
        if not vehicle_data['model']:
            messagebox.showerror("خطا", "مدل خودرو الزامی است")
            return
            
        try:
            # دریافت پلاک کامل
            plate_number = self.get_plate_from_fields(plate_vars)
            
            # بررسی تکراری نبودن پلاک (به جز خودرو فعلی)
            check_query = "SELECT COUNT(*) as count FROM vehicles WHERE plate_number = ? AND id != ?"
            result = self.db_manager.execute_query(check_query, (plate_number, self.current_vehicle_id))
            if result and result[0]['count'] > 0:
                messagebox.showerror("خطا", "شماره پلاک تکراری است")
                return
            
            # تبدیل کیلومتر به عدد
            kilometer = int(vehicle_data['current_kilometer']) if vehicle_data['current_kilometer'] else 0
            
            # به‌روزرسانی در پایگاه داده
            query = """
                UPDATE vehicles SET
                    plate_number = ?, chassis_number = ?, brand = ?, model = ?, year = ?,
                    fuel_type = ?, engine_capacity = ?, vehicle_type = ?, organizational_unit = ?,
                    status = ?, current_kilometer = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """
            
            self.db_manager.execute_update(query, (
                plate_number,
                vehicle_data['chassis_number'],
                vehicle_data['brand'],
                vehicle_data['model'],
                vehicle_data['year'],
                vehicle_data['fuel_type'],
                vehicle_data['engine_capacity'],
                vehicle_data['vehicle_type'],
                vehicle_data['organizational_unit'],
                vehicle_data['status'],
                kilometer,
                self.current_vehicle_id
            ))
            
            messagebox.showinfo("موفق", "خودرو با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_vehicles()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی خودرو: {e}")
    
    def delete_selected_vehicle(self):
        """حذف خودرو انتخاب شده"""
        if not self.current_vehicle_id:
            messagebox.showwarning("هشدار", "لطفاً یک خودرو انتخاب کنید")
            return
            
        # تأیید حذف
        if not messagebox.askyesno("تأیید حذف", "آیا از حذف این خودرو اطمینان دارید؟"):
            return
            
        try:
            # حذف از پایگاه داده
            query = "DELETE FROM vehicles WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_vehicle_id,))
            
            messagebox.showinfo("موفق", "خودرو با موفقیت حذف شد")
            self.current_vehicle_id = None
            self.load_vehicles()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف خودرو: {e}")
            
    def export_performance_report(self, filename: str):
        """صدور گزارش عملکرد خودروها"""
        try:
            # دریافت داده‌های عملکرد
            query = """
                SELECT 
                    v.plate_number,
                    v.brand,
                    v.model,
                    v.vehicle_type,
                    v.status,
                    v.current_kilometer,
                    COUNT(DISTINCT m.id) as missions_count,
                    SUM(COALESCE(m.end_kilometer - m.start_kilometer, 0)) as total_distance,
                    COUNT(r.id) as repairs_count,
                    SUM(r.total_cost) as total_repair_cost,
                    COUNT(s.id) as services_count,
                    SUM(s.cost) as total_service_cost
                FROM vehicles v
                LEFT JOIN missions m ON v.id = m.vehicle_id
                LEFT JOIN repairs r ON v.id = r.vehicle_id
                LEFT JOIN services s ON v.id = s.vehicle_id
                GROUP BY v.id, v.plate_number, v.brand, v.model
                ORDER BY v.plate_number
            """
            result = self.db_manager.execute_query(query)
            
            # ایجاد DataFrame
            import pandas as pd
            df = pd.DataFrame(result)
            
            # ذخیره در فایل Excel
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='عملکرد خودروها', index=False)
                
        except Exception as e:
            raise Exception(f"خطا در صدور گزارش عملکرد: {e}")
