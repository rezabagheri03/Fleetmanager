#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
انتخابگر تاریخ شمسی
"""

import tkinter as tk
from tkinter import ttk
import jdatetime
from datetime import datetime
import calendar

class JalaliDatePicker:
    """انتخابگر تاریخ شمسی"""
    
    def __init__(self, parent, initial_date=None):
        self.parent = parent
        self.selected_date = initial_date or jdatetime.date.today()
        self.callback = None
        
    def create_date_entry(self, parent, textvariable, **kwargs):
        """ایجاد فیلد انتخاب تاریخ"""
        frame = ttk.Frame(parent)
        
        # فیلد نمایش تاریخ
        self.date_entry = ttk.Entry(frame, textvariable=textvariable, width=15, **kwargs)
        self.date_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        # دکمه باز کردن تقویم
        calendar_btn = ttk.Button(frame, text="📅", width=3,
                                 command=lambda: self.show_calendar(textvariable))
        calendar_btn.pack(side=tk.LEFT)
        
        # تنظیم تاریخ پیش‌فرض
        if not textvariable.get():
            textvariable.set(self.selected_date.strftime("%Y/%m/%d"))
            
        return frame
    
    def show_calendar(self, textvariable):
        """نمایش پنجره تقویم شمسی"""
        # ایجاد پنجره تقویم
        self.calendar_window = tk.Toplevel(self.parent)
        self.calendar_window.title("انتخاب تاریخ")
        self.calendar_window.geometry("350x400")
        self.calendar_window.resizable(False, False)
        self.calendar_window.transient(self.parent)
        self.calendar_window.grab_set()
        
        # تنظیم موقعیت پنجره
        self.calendar_window.geometry("+{}+{}".format(
            self.parent.winfo_rootx() + 50,
            self.parent.winfo_rooty() + 50
        ))
        
        # تجزیه تاریخ فعلی
        try:
            if textvariable.get():
                date_parts = textvariable.get().split('/')
                if len(date_parts) == 3:
                    year, month, day = map(int, date_parts)
                    self.selected_date = jdatetime.date(year, month, day)
        except:
            self.selected_date = jdatetime.date.today()
            
        self.current_year = self.selected_date.year
        self.current_month = self.selected_date.month
        
        self.create_calendar_widgets(textvariable)
        self.update_calendar()
        
    def create_calendar_widgets(self, textvariable):
        """ایجاد عناصر تقویم"""
        # فریم بالا - انتخاب سال و ماه
        top_frame = ttk.Frame(self.calendar_window)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # دکمه‌های ناوبری سال
        ttk.Button(top_frame, text="<<", width=3,
                  command=self.prev_year).pack(side=tk.LEFT)
        ttk.Button(top_frame, text="<", width=3,
                  command=self.prev_month).pack(side=tk.LEFT, padx=(5, 0))
        
        # نمایش سال و ماه
        self.year_month_label = ttk.Label(top_frame, font=('Tahoma', 12, 'bold'))
        self.year_month_label.pack(side=tk.LEFT, expand=True)
        
        # دکمه‌های ناوبری ماه
        ttk.Button(top_frame, text=">", width=3,
                  command=self.next_month).pack(side=tk.RIGHT, padx=(0, 5))
        ttk.Button(top_frame, text=">>", width=3,
                  command=self.next_year).pack(side=tk.RIGHT)
        
        # فریم وسط - تقویم
        calendar_frame = ttk.Frame(self.calendar_window)
        calendar_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # عنوان روزهای هفته
        days_of_week = ['ش', 'ی', 'د', 'س', 'چ', 'پ', 'ج']
        for i, day in enumerate(days_of_week):
            label = ttk.Label(calendar_frame, text=day, font=('Tahoma', 10, 'bold'))
            label.grid(row=0, column=i, padx=2, pady=2, sticky='nsew')
            
        # فریم روزها
        self.days_frame = ttk.Frame(calendar_frame)
        self.days_frame.grid(row=1, column=0, columnspan=7, sticky='nsew', pady=(10, 0))
        
        # تنظیم grid
        for i in range(7):
            calendar_frame.columnconfigure(i, weight=1)
            self.days_frame.columnconfigure(i, weight=1)
        for i in range(6):
            self.days_frame.rowconfigure(i, weight=1)
            
        # فریم پایین - دکمه‌ها
        bottom_frame = ttk.Frame(self.calendar_window)
        bottom_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # دکمه امروز
        today_btn = ttk.Button(bottom_frame, text="امروز",
                              command=lambda: self.select_today(textvariable))
        today_btn.pack(side=tk.LEFT)
        
        # دکمه‌های تایید و انصراف
        cancel_btn = ttk.Button(bottom_frame, text="انصراف",
                               command=self.calendar_window.destroy)
        cancel_btn.pack(side=tk.RIGHT)
        
        ok_btn = ttk.Button(bottom_frame, text="تایید",
                           command=lambda: self.confirm_selection(textvariable))
        ok_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
    def update_calendar(self):
        """به‌روزرسانی نمایش تقویم"""
        # پاک کردن روزهای قبلی
        for widget in self.days_frame.winfo_children():
            widget.destroy()
            
        # نمایش سال و ماه
        month_names = [
            '', 'فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
            'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند'
        ]
        self.year_month_label.config(text=f"{month_names[self.current_month]} {self.current_year}")
        
        # محاسبه اولین روز ماه
        first_day = jdatetime.date(self.current_year, self.current_month, 1)
        first_weekday = (first_day.weekday() + 1) % 7  # تبدیل به شنبه = 0
        
        # تعداد روزهای ماه
        if self.current_month == 12:
            next_month = jdatetime.date(self.current_year + 1, 1, 1)
        else:
            next_month = jdatetime.date(self.current_year, self.current_month + 1, 1)
        last_day = (next_month - jdatetime.timedelta(days=1)).day
        
        # ایجاد دکمه‌های روزها
        row, col = 0, first_weekday
        
        for day in range(1, last_day + 1):
            if col > 6:
                row += 1
                col = 0
                
            btn = tk.Button(self.days_frame, text=str(day),
                           width=4, height=2,
                           bg='white', relief='solid', bd=1,
                           command=lambda d=day: self.select_day(d))
            btn.grid(row=row, column=col, padx=1, pady=1, sticky='nsew')
            
            # برجسته کردن روز انتخاب شده
            if (day == self.selected_date.day and 
                self.current_month == self.selected_date.month and 
                self.current_year == self.selected_date.year):
                btn.config(bg='#007acc', fg='white', font=('Tahoma', 10, 'bold'))
                
            col += 1
            
    def select_day(self, day):
        """انتخاب روز"""
        try:
            self.selected_date = jdatetime.date(self.current_year, self.current_month, day)
            self.update_calendar()
        except:
            pass
            
    def select_today(self, textvariable):
        """انتخاب امروز"""
        today = jdatetime.date.today()
        self.current_year = today.year
        self.current_month = today.month
        self.selected_date = today
        self.update_calendar()
        
    def confirm_selection(self, textvariable):
        """تایید انتخاب"""
        textvariable.set(self.selected_date.strftime("%Y/%m/%d"))
        self.calendar_window.destroy()
        
    def prev_month(self):
        """ماه قبل"""
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.update_calendar()
        
    def next_month(self):
        """ماه بعد"""
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.update_calendar()
        
    def prev_year(self):
        """سال قبل"""
        self.current_year -= 1
        self.update_calendar()
        
    def next_year(self):
        """سال بعد"""
        self.current_year += 1
        self.update_calendar()
