#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول مدیریت مأموریت‌ها - همخوان با جدول missions بدون ستون‌های start_date و end_date
- تاریخ مأموریت فقط در ستون mission_date ذخیره/نمایش داده می‌شود.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Any, Optional
from utils.jalali_date import JalaliDate
from utils.jalali_date_picker import JalaliDatePicker


class MissionManager:
    """مدیریت مأموریت‌ها"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.missions_data = []
        self.current_mission_id = None
        
    def create_date_picker_field(self, parent, label_text, date_var, row):
        """ایجاد فیلد انتخابگر تاریخ"""
        ttk.Label(parent, text=label_text).grid(row=row, column=1, sticky='e', padx=5, pady=5)
        date_picker = JalaliDatePicker(parent)
        date_frame = date_picker.create_date_entry(parent, date_var)
        date_frame.grid(row=row, column=0, sticky='w', padx=5, pady=5)
        return date_frame
        
    def create_mission_management(self, parent):
        """ایجاد رابط مدیریت مأموریت‌ها"""
        # فریم اصلی
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت مأموریت‌ها",
                               font=('Tahoma', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌های عملیات
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # دکمه‌های عملیات
        add_btn = ttk.Button(buttons_frame, text="➕ ثبت مأموریت جدید",
                            command=self.show_add_mission_dialog,
                            style="Action.TButton")
        add_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        edit_btn = ttk.Button(buttons_frame, text="✏️ ویرایش",
                             command=self.edit_selected_mission,
                             style="Warning.TButton")
        edit_btn.pack(side=tk.RIGHT, padx=5)
        
        delete_btn = ttk.Button(buttons_frame, text="🗑️ حذف",
                               command=self.delete_selected_mission,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.RIGHT, padx=5)
        
        # دکمه گزارش
        report_btn = ttk.Button(buttons_frame, text="📊 گزارش",
                               command=self.show_mission_report,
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
        search_entry.bind('<KeyRelease>', self.filter_missions)
        
        # فیلتر وضعیت
        ttk.Label(search_frame, text="وضعیت:").pack(side=tk.RIGHT, padx=(10, 5))
        self.status_filter = tk.StringVar(value="همه")
        status_combo = ttk.Combobox(search_frame, textvariable=self.status_filter,
                                   values=["همه", "در حال انجام", "تکمیل شده", "لغو شده"],
                                   state="readonly", width=15)
        status_combo.pack(side=tk.RIGHT, padx=5)
        status_combo.bind('<<ComboboxSelected>>', self.filter_missions)
        
        # فریم جدول
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # جدول مأموریت‌ها (نمایش یک تاریخ: تاریخ مأموریت)
        columns = ('راننده', 'خودرو', 'تاریخ مأموریت', 'مقصد', 'هدف', 'مسافت', 'وضعیت')
        self.missions_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        column_widths = {
            'راننده': 150,
            'خودرو': 170,
            'تاریخ مأموریت': 110,
            'مقصد': 140,
            'هدف': 180,
            'مسافت': 110,
            'وضعیت': 110
        }
        
        for col in columns:
            self.missions_tree.heading(col, text=col)
            self.missions_tree.column(col, width=column_widths.get(col, 120), anchor='center')
            
        # نوار اسکرول
        scrollbar_v = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.missions_tree.yview)
        scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.missions_tree.configure(yscrollcommand=scrollbar_v.set)
        
        scrollbar_h = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.missions_tree.xview)
        scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.missions_tree.configure(xscrollcommand=scrollbar_h.set)
        
        self.missions_tree.pack(fill=tk.BOTH, expand=True)
        
        # انتخاب ردیف
        self.missions_tree.bind('<<TreeviewSelect>>', self.on_mission_select)
        
        # بارگذاری داده‌ها
        self.load_missions()
        
    def load_missions(self):
        """بارگذاری لیست مأموریت‌ها"""
        # پاک کردن جدول
        for item in self.missions_tree.get_children():
            self.missions_tree.delete(item)
            
        try:
            # دریافت داده‌ها
            query = """
                SELECT m.*, d.first_name, d.last_name, v.plate_number, v.brand, v.model
                FROM missions m
                JOIN drivers d ON m.driver_id = d.id
                JOIN vehicles v ON m.vehicle_id = v.id
                ORDER BY m.mission_date DESC
            """
            self.missions_data = self.db_manager.execute_query(query)
            
            # اضافه کردن به جدول
            for mission in self.missions_data:
                # محاسبه مسافت
                distance = 0
                if mission.get('start_kilometer') is not None and mission.get('end_kilometer') is not None:
                    try:
                        distance = (mission['end_kilometer'] or 0) - (mission['start_kilometer'] or 0)
                    except:
                        distance = 0
                
                mission_date = mission.get('mission_date', '') or '-'
                
                self.missions_tree.insert('', 'end', values=(
                    f"{mission['first_name']} {mission['last_name']}",
                    f"{mission['plate_number']} ({mission['brand']} {mission['model']})",
                    mission_date,
                    mission.get('destination', ''),
                    mission.get('purpose', ''),
                    f"{distance:,} کیلومتر" if distance > 0 else "تعیین نشده",
                    mission.get('status', '')
                ))
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری مأموریت‌ها: {e}")
            
    def filter_missions(self, event=None):
        """فیلتر کردن مأموریت‌ها"""
        search_term = self.search_var.get().lower()
        status_filter = self.status_filter.get()
        
        # پاک کردن جدول
        for item in self.missions_tree.get_children():
            self.missions_tree.delete(item)
            
        # فیلتر کردن داده‌ها
        for mission in self.missions_data:
            # فیلتر جستجو
            if search_term:
                searchable_text = f"{mission['first_name']} {mission['last_name']} {mission['plate_number']} {mission.get('destination','')} {mission.get('purpose','')}".lower()
                if search_term not in searchable_text:
                    continue
                    
            # فیلتر وضعیت
            if status_filter != "همه" and mission.get('status','') != status_filter:
                continue
                
            # محاسبه مسافت
            distance = 0
            if mission.get('start_kilometer') is not None and mission.get('end_kilometer') is not None:
                try:
                    distance = (mission['end_kilometer'] or 0) - (mission['start_kilometer'] or 0)
                except:
                    distance = 0
            
            mission_date = mission.get('mission_date', '') or '-'
            
            # اضافه کردن به جدول
            self.missions_tree.insert('', 'end', values=(
                f"{mission['first_name']} {mission['last_name']}",
                f"{mission['plate_number']} ({mission['brand']} {mission['model']})",
                mission_date,
                mission.get('destination',''),
                mission.get('purpose',''),
                f"{distance:,} کیلومتر" if distance > 0 else "تعیین نشده",
                mission.get('status','')
            ))
            
    def on_mission_select(self, event):
        """انتخاب مأموریت"""
        selection = self.missions_tree.selection()
        if selection:
            item = self.missions_tree.item(selection[0])
            driver_name = item['values'][0]
            vehicle_info = item['values'][1]
            mission_date_val = item['values'][2]
            
            # پیدا کردن ID مأموریت
            for mission in self.missions_data:
                if (f"{mission['first_name']} {mission['last_name']}" == driver_name and
                    f"{mission['plate_number']} ({mission['brand']} {mission['model']})" == vehicle_info and
                    (mission.get('mission_date','') or '-') == mission_date_val):
                    self.current_mission_id = mission['id']
                    break
                    
    def show_add_mission_dialog(self):
        """نمایش پنجره ثبت مأموریت جدید"""
        dialog = tk.Toplevel()
        dialog.title("ثبت مأموریت جدید")
        dialog.geometry("600x760")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="اطلاعات مأموریت جدید",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        driver_var = tk.StringVar()
        vehicle_var = tk.StringVar()
        mission_date_var = tk.StringVar()
        destination_var = tk.StringVar()
        purpose_var = tk.StringVar()
        start_kilometer_var = tk.StringVar()
        end_kilometer_var = tk.StringVar()
        fuel_cost_var = tk.StringVar()
        toll_cost_var = tk.StringVar()
        parking_cost_var = tk.StringVar()
        notes_var = tk.StringVar()
        status_var = tk.StringVar(value="در حال انجام")
        
        row = 0
        
        # راننده
        ttk.Label(form_frame, text="راننده *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        driver_combo = ttk.Combobox(form_frame, textvariable=driver_var,
                                  values=self.get_drivers_list(), state="readonly", width=35)
        driver_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # خودرو
        ttk.Label(form_frame, text="خودرو *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_combo = ttk.Combobox(form_frame, textvariable=vehicle_var,
                                  values=self.get_vehicles_list(), state="readonly", width=35)
        vehicle_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ مأموریت - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ مأموریت *", mission_date_var, row)
        row += 1
        
        # مقصد
        ttk.Label(form_frame, text="مقصد *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=destination_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # هدف مأموریت
        ttk.Label(form_frame, text="هدف مأموریت *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=purpose_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # کیلومتر شروع
        ttk.Label(form_frame, text="کیلومتر شروع").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=start_kilometer_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # کیلومتر پایان
        ttk.Label(form_frame, text="کیلومتر پایان").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=end_kilometer_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # هزینه سوخت
        ttk.Label(form_frame, text="هزینه سوخت (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=fuel_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # هزینه عوارض
        ttk.Label(form_frame, text="هزینه عوارض (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=toll_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # هزینه پارکینگ
        ttk.Label(form_frame, text="هزینه پارکینگ (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=parking_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # توضیحات
        ttk.Label(form_frame, text="توضیحات").grid(row=row, column=1, sticky='ne', padx=5, pady=8)
        notes_frame = ttk.Frame(form_frame)
        notes_frame.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        notes_widget = tk.Text(notes_frame, height=3, width=35, wrap=tk.WORD)
        notes_scrollbar = ttk.Scrollbar(notes_frame, orient=tk.VERTICAL, command=notes_widget.yview)
        notes_widget.configure(yscrollcommand=notes_scrollbar.set)
        notes_widget.pack(side=tk.LEFT)
        notes_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        notes_var.text_widget = notes_widget
        row += 1
        
        # وضعیت
        ttk.Label(form_frame, text="وضعیت").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        status_combo = ttk.Combobox(form_frame, textvariable=status_var,
                                   values=["در حال انجام", "تکمیل شده", "لغو شده"], state="readonly", width=35)
        status_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
            
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره",
                             command=lambda: self.save_mission(dialog, {
                                 'driver_name': driver_var.get(),
                                 'vehicle_plate': vehicle_var.get(),
                                 'mission_date': mission_date_var.get(),
                                 'destination': destination_var.get(),
                                 'purpose': purpose_var.get(),
                                 'start_kilometer': start_kilometer_var.get(),
                                 'end_kilometer': end_kilometer_var.get(),
                                 'fuel_cost': fuel_cost_var.get(),
                                 'toll_cost': toll_cost_var.get(),
                                 'parking_cost': parking_cost_var.get(),
                                 'notes': notes_var.text_widget.get("1.0", tk.END).strip() if hasattr(notes_var, 'text_widget') else '',
                                 'status': status_var.get()
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
        # فوکوس روی اولین فیلد
        driver_combo.focus()
        
    def get_drivers_list(self):
        """دریافت لیست رانندگان"""
        try:
            query = "SELECT first_name, last_name, personnel_code FROM drivers WHERE status = 'فعال' ORDER BY first_name, last_name"
            result = self.db_manager.execute_query(query)
            return [f"{row['first_name']} {row['last_name']} ({row['personnel_code']})" for row in result]
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت لیست رانندگان: {e}")
            return []
        
    def get_vehicles_list(self):
        """دریافت لیست خودروها"""
        try:
            query = "SELECT plate_number, brand, model FROM vehicles WHERE status = 'فعال' ORDER BY plate_number"
            result = self.db_manager.execute_query(query)
            return [f"{row['plate_number']} ({row['brand']} {row['model']})" for row in result]
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت لیست خودروها: {e}")
            return []
        
    def save_mission(self, dialog, mission_data):
        """ذخیره مأموریت جدید"""
        # اعتبارسنجی
        if not mission_data['driver_name']:
            messagebox.showerror("خطا", "انتخاب راننده الزامی است")
            return
            
        if not mission_data['vehicle_plate']:
            messagebox.showerror("خطا", "انتخاب خودرو الزامی است")
            return
            
        if not mission_data['mission_date']:
            messagebox.showerror("خطا", "تاریخ مأموریت الزامی است")
            return
            
        if not mission_data['destination']:
            messagebox.showerror("خطا", "مقصد الزامی است")
            return
            
        if not mission_data['purpose']:
            messagebox.showerror("خطا", "هدف مأموریت الزامی است")
            return
            
        try:
            # استخراج اطلاعات راننده
            driver_name_full = mission_data['driver_name'].split(' (')[0]
            personnel_code = mission_data['driver_name'].split('(')[1].split(')')[0]
            driver_query = "SELECT id FROM drivers WHERE first_name || ' ' || last_name = ? AND personnel_code = ?"
            driver_result = self.db_manager.execute_query(driver_query, (driver_name_full, personnel_code))
            if not driver_result:
                messagebox.showerror("خطا", "راننده یافت نشد")
                return
            driver_id = driver_result[0]['id']
            
            # استخراج شماره پلاک و یافتن خودرو
            plate_number = mission_data['vehicle_plate'].split(' ')[0]
            vehicle_query = "SELECT id FROM vehicles WHERE plate_number = ?"
            vehicle_result = self.db_manager.execute_query(vehicle_query, (plate_number,))
            if not vehicle_result:
                messagebox.showerror("خطا", "خودرو یافت نشد")
                return
            vehicle_id = vehicle_result[0]['id']
            
            # تبدیل مقادیر به عدد
            start_kilometer = int(mission_data['start_kilometer']) if mission_data['start_kilometer'] else None
            end_kilometer = int(mission_data['end_kilometer']) if mission_data['end_kilometer'] else None
            fuel_cost = float(mission_data['fuel_cost']) if mission_data['fuel_cost'] else 0
            toll_cost = float(mission_data['toll_cost']) if mission_data['toll_cost'] else 0
            parking_cost = float(mission_data['parking_cost']) if mission_data['parking_cost'] else 0
            total_cost = fuel_cost + toll_cost + parking_cost
            
            # درج در پایگاه داده (بدون start_date/end_date؛ فقط mission_date)
            query = """
                INSERT INTO missions (
                    driver_id, vehicle_id, mission_date, destination, purpose,
                    start_kilometer, end_kilometer, fuel_cost, toll_cost, parking_cost,
                    total_cost, notes, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            self.db_manager.execute_insert(query, (
                driver_id,
                vehicle_id,
                mission_data['mission_date'],
                mission_data['destination'],
                mission_data['purpose'],
                start_kilometer,
                end_kilometer,
                fuel_cost,
                toll_cost,
                parking_cost,
                total_cost,
                mission_data['notes'],
                mission_data['status']
            ))
            
            messagebox.showinfo("موفق", "مأموریت با موفقیت ثبت شد")
            dialog.destroy()
            self.load_missions()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت مأموریت: {e}")
            
    def edit_selected_mission(self):
        """ویرایش مأموریت انتخاب شده"""
        if not self.current_mission_id:
            messagebox.showwarning("هشدار", "لطفاً یک مأموریت انتخاب کنید")
            return
            
        # دریافت اطلاعات مأموریت
        query = """
            SELECT m.*, d.first_name, d.last_name, d.personnel_code, v.plate_number, v.brand, v.model
            FROM missions m
            JOIN drivers d ON m.driver_id = d.id
            JOIN vehicles v ON m.vehicle_id = v.id
            WHERE m.id = ?
        """
        result = self.db_manager.execute_query(query, (self.current_mission_id,))
        
        if not result:
            messagebox.showerror("خطا", "مأموریت یافت نشد")
            return
            
        mission = result[0]
        self.show_edit_mission_dialog(mission)
        
    def show_edit_mission_dialog(self, mission):
        """نمایش پنجره ویرایش مأموریت"""
        dialog = tk.Toplevel()
        dialog.title("ویرایش مأموریت")
        dialog.geometry("600x760")
        dialog.resizable(False, False)
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text=f"ویرایش مأموریت {mission.get('destination','')}",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # متغیرهای فرم
        driver_var = tk.StringVar(value=f"{mission['first_name']} {mission['last_name']} ({mission['personnel_code']})")
        vehicle_var = tk.StringVar(value=f"{mission['plate_number']} ({mission['brand']} {mission['model']})")
        mission_date_var = tk.StringVar(value=mission.get('mission_date',''))
        destination_var = tk.StringVar(value=mission.get('destination',''))
        purpose_var = tk.StringVar(value=mission.get('purpose',''))
        start_kilometer_var = tk.StringVar(value=str(mission['start_kilometer']) if mission.get('start_kilometer') is not None else '')
        end_kilometer_var = tk.StringVar(value=str(mission['end_kilometer']) if mission.get('end_kilometer') is not None else '')
        fuel_cost_var = tk.StringVar(value=str(mission.get('fuel_cost') or ''))
        toll_cost_var = tk.StringVar(value=str(mission.get('toll_cost') or ''))
        parking_cost_var = tk.StringVar(value=str(mission.get('parking_cost') or ''))
        notes_var = tk.StringVar(value=mission.get('notes') or '')
        status_var = tk.StringVar(value=mission.get('status','در حال انجام'))
        
        row = 0
        
        # راننده (غیرقابل ویرایش)
        ttk.Label(form_frame, text="راننده").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        driver_entry = ttk.Entry(form_frame, textvariable=driver_var, width=38, state='readonly')
        driver_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # خودرو (غیرقابل ویرایش)
        ttk.Label(form_frame, text="خودرو").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        vehicle_entry = ttk.Entry(form_frame, textvariable=vehicle_var, width=38, state='readonly')
        vehicle_entry.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # تاریخ مأموریت - با انتخابگر تاریخ شمسی
        self.create_date_picker_field(form_frame, "تاریخ مأموریت *", mission_date_var, row)
        row += 1
        
        # مقصد
        ttk.Label(form_frame, text="مقصد *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=destination_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # هدف مأموریت
        ttk.Label(form_frame, text="هدف مأموریت *").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=purpose_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # کیلومتر شروع
        ttk.Label(form_frame, text="کیلومتر شروع").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=start_kilometer_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # کیلومتر پایان
        ttk.Label(form_frame, text="کیلومتر پایان").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=end_kilometer_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # هزینه‌ها
        ttk.Label(form_frame, text="هزینه سوخت (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=fuel_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        ttk.Label(form_frame, text="هزینه عوارض (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=toll_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        ttk.Label(form_frame, text="هزینه پارکینگ (تومان)").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        ttk.Entry(form_frame, textvariable=parking_cost_var, width=38).grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # توضیحات
        ttk.Label(form_frame, text="توضیحات").grid(row=row, column=1, sticky='ne', padx=5, pady=8)
        notes_frame = ttk.Frame(form_frame)
        notes_frame.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        notes_widget = tk.Text(notes_frame, height=3, width=35, wrap=tk.WORD)
        notes_scrollbar = ttk.Scrollbar(notes_frame, orient=tk.VERTICAL, command=notes_widget.yview)
        notes_widget.configure(yscrollcommand=notes_scrollbar.set)
        notes_widget.pack(side=tk.LEFT)
        notes_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        notes_widget.insert("1.0", notes_var.get())
        notes_var.text_widget = notes_widget
        row += 1
        
        # وضعیت
        ttk.Label(form_frame, text="وضعیت").grid(row=row, column=1, sticky='e', padx=5, pady=8)
        status_combo = ttk.Combobox(form_frame, textvariable=status_var,
                                   values=["در حال انجام", "تکمیل شده", "لغو شده"], state="readonly", width=35)
        status_combo.grid(row=row, column=0, sticky='w', padx=5, pady=8)
        row += 1
        
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        save_btn = ttk.Button(button_frame, text="💾 ذخیره تغییرات",
                             command=lambda: self.update_mission(dialog, {
                                 'mission_date': mission_date_var.get(),
                                 'destination': destination_var.get(),
                                 'purpose': purpose_var.get(),
                                 'start_kilometer': start_kilometer_var.get(),
                                 'end_kilometer': end_kilometer_var.get(),
                                 'fuel_cost': fuel_cost_var.get(),
                                 'toll_cost': toll_cost_var.get(),
                                 'parking_cost': parking_cost_var.get(),
                                 'notes': notes_var.text_widget.get("1.0", tk.END).strip() if hasattr(notes_var, 'text_widget') else '',
                                 'status': status_var.get()
                             }),
                             style="Action.TButton")
        save_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        cancel_btn = ttk.Button(button_frame, text="❌ انصراف",
                               command=dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
    def update_mission(self, dialog, mission_data):
        """به‌روزرسانی مأموریت"""
        # اعتبارسنجی
        if not mission_data['mission_date']:
            messagebox.showerror("خطا", "تاریخ مأموریت الزامی است")
            return
            
        if not mission_data['destination']:
            messagebox.showerror("خطا", "مقصد الزامی است")
            return
            
        if not mission_data['purpose']:
            messagebox.showerror("خطا", "هدف مأموریت الزامی است")
            return
            
        try:
            # تبدیل مقادیر به عدد
            start_kilometer = int(mission_data['start_kilometer']) if mission_data['start_kilometer'] else None
            end_kilometer = int(mission_data['end_kilometer']) if mission_data['end_kilometer'] else None
            fuel_cost = float(mission_data['fuel_cost']) if mission_data['fuel_cost'] else 0
            toll_cost = float(mission_data['toll_cost']) if mission_data['toll_cost'] else 0
            parking_cost = float(mission_data['parking_cost']) if mission_data['parking_cost'] else 0
            total_cost = fuel_cost + toll_cost + parking_cost
            
            # به‌روزرسانی در پایگاه داده (تنها mission_date)
            query = """
                UPDATE missions SET
                    mission_date = ?, destination = ?, purpose = ?,
                    start_kilometer = ?, end_kilometer = ?, fuel_cost = ?, toll_cost = ?,
                    parking_cost = ?, total_cost = ?, notes = ?, status = ?
                WHERE id = ?
            """
            self.db_manager.execute_update(query, (
                mission_data['mission_date'],
                mission_data['destination'],
                mission_data['purpose'],
                start_kilometer,
                end_kilometer,
                fuel_cost,
                toll_cost,
                parking_cost,
                total_cost,
                mission_data['notes'],
                mission_data['status'],
                self.current_mission_id
            ))
            
            messagebox.showinfo("موفق", "مأموریت با موفقیت به‌روزرسانی شد")
            dialog.destroy()
            self.load_missions()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در به‌روزرسانی مأموریت: {e}")
            
    def delete_selected_mission(self):
        """حذف مأموریت انتخاب شده"""
        if not self.current_mission_id:
            messagebox.showwarning("هشدار", "لطفاً یک مأموریت انتخاب کنید")
            return
            
        # تأیید حذف
        if not messagebox.askyesno("تأیید حذف", "آیا از حذف این مأموریت اطمینان دارید؟"):
            return
            
        try:
            # حذف از پایگاه داده
            query = "DELETE FROM missions WHERE id = ?"
            self.db_manager.execute_update(query, (self.current_mission_id,))
            
            messagebox.showinfo("موفق", "مأموریت با موفقیت حذف شد")
            self.current_mission_id = None
            self.load_missions()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف مأموریت: {e}")
    
    def show_mission_report(self):
        """نمایش گزارش مأموریت‌ها"""
        dialog = tk.Toplevel()
        dialog.title("گزارش مأموریت‌ها")
        dialog.geometry("900x700")
        
        # تنظیم موقعیت
        dialog.transient()
        dialog.grab_set()
        
        # فریم اصلی
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="گزارش جامع مأموریت‌ها",
                               font=('Tahoma', 14, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # آمار کلی
        stats = self.get_mission_statistics()
        
        stats_frame = ttk.LabelFrame(main_frame, text="آمار کلی", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        stats_info = f"""
کل مأموریت‌ها: {stats.get('total_missions', 0)}
در حال انجام: {stats.get('active_missions', 0)}
تکمیل شده: {stats.get('completed_missions', 0)}
لغو شده: {stats.get('cancelled_missions', 0)}
هزینه کل: {stats.get('total_cost', 0):,} تومان
میانگین هزینه: {stats.get('avg_cost_per_mission', 0):,.0f} تومان
        """
        ttk.Label(stats_frame, text=stats_info.strip(), font=('Tahoma', 10)).pack(anchor='w')
        
        # آمار رانندگان
        drivers_frame = ttk.LabelFrame(main_frame, text="آمار رانندگان", padding="10")
        drivers_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # جدول آمار رانندگان
        columns = ['راننده', 'تعداد مأموریت', 'هزینه کل', 'میانگین هزینه']
        drivers_tree = ttk.Treeview(drivers_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            drivers_tree.heading(col, text=col)
            drivers_tree.column(col, width=200, anchor='center')
            
        scrollbar = ttk.Scrollbar(drivers_frame, orient=tk.VERTICAL, command=drivers_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        drivers_tree.configure(yscrollcommand=scrollbar.set)
        drivers_tree.pack(fill=tk.BOTH, expand=True)
        
        # بارگذاری آمار رانندگان
        driver_stats = self.get_driver_mission_stats()
        for driver in driver_stats:
            drivers_tree.insert('', 'end', values=(
                f"{driver['first_name']} {driver['last_name']}",
                driver.get('total_missions', 0),
                f"{driver.get('total_cost', 0):,} تومان" if driver.get('total_cost') else '0 تومان',
                f"{driver.get('avg_cost_per_mission', 0):,.0f} تومان" if driver.get('avg_cost_per_mission') else '0 تومان'
            ))
        
        # دکمه‌های عمل
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        export_btn = ttk.Button(button_frame, text="📊 صدور گزارش Excel",
                               command=lambda: self.export_mission_report())
        export_btn.pack(side=tk.LEFT)
        
        close_btn = ttk.Button(button_frame, text="بستن",
                              command=dialog.destroy)
        close_btn.pack(side=tk.RIGHT)
        
    def export_mission_report(self):
        """صدور گزارش Excel"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="ذخیره گزارش مأموریت‌ها"
            )
            
            if filename:
                # دریافت تمام اطلاعات مأموریت‌ها (فقط mission_date)
                query = """
                    SELECT 
                        d.first_name || ' ' || d.last_name as 'راننده',
                        v.plate_number as 'شماره پلاک',
                        v.brand || ' ' || v.model as 'خودرو',
                        m.mission_date as 'تاریخ مأموریت',
                        m.destination as 'مقصد',
                        m.purpose as 'هدف',
                        m.start_kilometer as 'کیلومتر شروع',
                        m.end_kilometer as 'کیلومتر پایان',
                        (COALESCE(m.end_kilometer,0) - COALESCE(m.start_kilometer,0)) as 'مسافت (کیلومتر)',
                        m.fuel_cost as 'هزینه سوخت',
                        m.toll_cost as 'هزینه عوارض',
                        m.parking_cost as 'هزینه پارکینگ',
                        m.total_cost as 'هزینه کل',
                        m.status as 'وضعیت',
                        m.notes as 'توضیحات'
                    FROM missions m
                    JOIN drivers d ON m.driver_id = d.id
                    JOIN vehicles v ON m.vehicle_id = v.id
                    ORDER BY m.mission_date DESC
                """
                
                result = self.db_manager.execute_query(query)
                
                # ایجاد DataFrame
                import pandas as pd
                df = pd.DataFrame(result)
                
                # ذخیره در فایل Excel
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='گزارش مأموریت‌ها', index=False)
                    
                    # آمار کلی
                    stats = self.get_mission_statistics()
                    stats_df = pd.DataFrame([stats])
                    stats_df.to_excel(writer, sheet_name='آمار کلی', index=False)
                    
                    # آمار رانندگان
                    driver_stats = self.get_driver_mission_stats()
                    driver_stats_df = pd.DataFrame(driver_stats)
                    driver_stats_df.to_excel(writer, sheet_name='آمار رانندگان', index=False)
                
                messagebox.showinfo("موفق", "گزارش با موفقیت صادر شد")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صدور گزارش: {e}")
            
    def get_mission_statistics(self):
        """دریافت آمار مأموریت‌ها"""
        try:
            query = """
                SELECT 
                    COUNT(*) as total_missions,
                    COUNT(CASE WHEN status = 'در حال انجام' THEN 1 END) as active_missions,
                    COUNT(CASE WHEN status = 'تکمیل شده' THEN 1 END) as completed_missions,
                    COUNT(CASE WHEN status = 'لغو شده' THEN 1 END) as cancelled_missions,
                    COALESCE(SUM(total_cost), 0) as total_cost,
                    COALESCE(AVG(total_cost), 0) as avg_cost_per_mission
                FROM missions
            """
            result = self.db_manager.execute_query(query)
            return result[0] if result else {}
        except Exception as e:
            return {}
        
    def get_driver_mission_stats(self, driver_id=None):
        """دریافت آمار مأموریت‌های راننده"""
        try:
            if driver_id:
                query = """
                    SELECT 
                        d.first_name, d.last_name,
                        COUNT(m.id) as total_missions,
                        COALESCE(SUM(m.total_cost), 0) as total_cost,
                        COALESCE(AVG(m.total_cost), 0) as avg_cost_per_mission
                    FROM drivers d
                    LEFT JOIN missions m ON d.id = m.driver_id
                    WHERE d.id = ?
                    GROUP BY d.id, d.first_name, d.last_name
                """
                result = self.db_manager.execute_query(query, (driver_id,))
            else:
                query = """
                    SELECT 
                        d.first_name, d.last_name,
                        COUNT(m.id) as total_missions,
                        COALESCE(SUM(m.total_cost), 0) as total_cost,
                        COALESCE(AVG(m.total_cost), 0) as avg_cost_per_mission
                    FROM drivers d
                    LEFT JOIN missions m ON d.id = m.driver_id
                    GROUP BY d.id, d.first_name, d.last_name
                    HAVING COUNT(m.id) > 0
                    ORDER BY total_missions DESC
                """
                result = self.db_manager.execute_query(query)
                
            return result
        except Exception as e:
            return []
