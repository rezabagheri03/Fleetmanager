#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ماژول تبدیل تاریخ میلادی به شمسی
"""

from datetime import datetime, date
import calendar

class JalaliDate:
    """کلاس تبدیل تاریخ میلادی به شمسی"""
    
    @staticmethod
    def gregorian_to_jalali(gy, gm, gd):
        """تبدیل تاریخ میلادی به شمسی"""
        g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
        if gm > 2:
            gy2 = gy + 1
        else:
            gy2 = gy
        days = 355666 + (365 * gy) + ((gy2 + 3) // 4) - ((gy2 + 99) // 100) + ((gy2 + 399) // 400) + gd + g_d_m[gm - 1]
        jy = -1595 + (33 * (days // 12053))
        days %= 12053
        jy += 4 * (days // 1461)
        days %= 1461
        if days > 365:
            jy += (days - 1) // 365
            days = (days - 1) % 365
        if days < 186:
            jm = 1 + (days // 31)
            jd = 1 + (days % 31)
        else:
            jm = 7 + ((days - 186) // 30)
            jd = 1 + ((days - 186) % 30)
        return jy, jm, jd
    
    @staticmethod
    def jalali_to_gregorian(jy, jm, jd):
        """تبدیل تاریخ شمسی به میلادی"""
        jy += 1595
        days = -355668 + (365 * jy) + ((jy // 33) * 8) + (((jy % 33) + 3) // 4) + jd
        if jm < 7:
            days += (jm - 1) * 31
        else:
            days += ((jm - 7) * 30) + 186
        gy = 400 * (days // 146097)
        days %= 146097
        if days > 36524:
            days -= 1
            gy += 100 * (days // 36524)
            days %= 36524
            if days >= 365:
                days += 1
        gy += 4 * (days // 1461)
        days %= 1461
        if days > 365:
            gy += ((days - 1) // 365)
            days = (days - 1) % 365
        gd = days + 1
        if (gy % 4 == 0 and gy % 100 != 0) or (gy % 400 == 0):
            kab = 29
        else:
            kab = 28
        sal_a = [0, 31, kab, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        gm = 0
        while gm < 13 and gd > sal_a[gm]:
            gd -= sal_a[gm]
            gm += 1
        return gy, gm, gd
    
    @staticmethod
    def datetime_to_jalali(dt):
        """تبدیل datetime میلادی به رشته شمسی"""
        if isinstance(dt, str):
            try:
                dt = datetime.strptime(dt, '%Y-%m-%d')
            except:
                try:
                    dt = datetime.strptime(dt, '%Y-%m-%d %H:%M:%S')
                except:
                    return dt
        
        jy, jm, jd = JalaliDate.gregorian_to_jalali(dt.year, dt.month, dt.day)
        return f"{jy:04d}/{jm:02d}/{jd:02d}"
    
    @staticmethod
    def jalali_to_datetime(jalali_str):
        """تبدیل رشته شمسی به datetime میلادی"""
        try:
            parts = jalali_str.split('/')
            jy, jm, jd = int(parts[0]), int(parts[1]), int(parts[2])
            gy, gm, gd = JalaliDate.jalali_to_gregorian(jy, jm, jd)
            return datetime(gy, gm, gd)
        except:
            return None
    
    @staticmethod
    def get_jalali_month_name(month):
        """دریافت نام ماه شمسی"""
        months = {
            1: 'فروردین', 2: 'اردیبهشت', 3: 'خرداد',
            4: 'تیر', 5: 'مرداد', 6: 'شهریور',
            7: 'مهر', 8: 'آبان', 9: 'آذر',
            10: 'دی', 11: 'بهمن', 12: 'اسفند'
        }
        return months.get(month, '')
    
    @staticmethod
    def get_jalali_weekday_name(weekday):
        """دریافت نام روز هفته شمسی"""
        weekdays = {
            0: 'شنبه', 1: 'یکشنبه', 2: 'دوشنبه', 3: 'سه‌شنبه',
            4: 'چهارشنبه', 5: 'پنج‌شنبه', 6: 'جمعه'
        }
        return weekdays.get(weekday, '')
    
    @staticmethod
    def format_jalali_date(jalali_str, format_type='full'):
        """فرمت‌دهی تاریخ شمسی"""
        try:
            parts = jalali_str.split('/')
            jy, jm, jd = int(parts[0]), int(parts[1]), int(parts[2])
            
            if format_type == 'full':
                return f"{jd} {JalaliDate.get_jalali_month_name(jm)} {jy}"
            elif format_type == 'short':
                return f"{jy}/{jm:02d}/{jd:02d}"
            elif format_type == 'month_name':
                return f"{jd} {JalaliDate.get_jalali_month_name(jm)}"
            else:
                return jalali_str
        except:
            return jalali_str 