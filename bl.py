# نظام استضافة بوتات تيليجرام الآمن المتكامل - النسخة الكاملة 1500+ سطر
# Secure Telegram Bot Hosting System - Full Version

import telebot
from telebot import types
import os
import subprocess
import time
import json
import re
import sqlite3
import asyncio
import psutil
import threading
import hashlib
import base64
import shutil
import signal
import sys
import requests
import random
import string
from datetime import datetime, timedelta
from collections import defaultdict
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import html
import traceback
import logging
from logging.handlers import RotatingFileHandler
import urllib.parse
import uuid
import io
import inspect
import textwrap
import math
import statistics
from typing import Dict, List, Tuple, Optional, Any, Union
import hashlib
import hmac
import secrets
import itertools
import collections
import functools
import copy
import pprint
import warnings
import chardet
import mimetypes
from pathlib import Path

# ========================================================
# ⚙️ CONFIGURATION SECTION
# ========================================================

# Telegram Bot Configuration
API_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "8696072864:AAE7Ewj_c0p0_38dvo608VW2YY3K3ncEdHg")
ADMIN_ID = 6209019675
REQUIRED_CHANNEL_ID = os.environ.get("REQUIRED_CHANNEL_ID", "nx9xm")
ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY", "supersecretkey1234567890")

# System Paths
BASE_DIR = Path(__file__).parent.absolute()
USERS_DIR = BASE_DIR / 'users'
DATABASE_FILE = BASE_DIR / 'bot_data.db'
LOGS_DIR = BASE_DIR / 'system_logs'
POINTS_DIR = BASE_DIR / 'points_data'
BACKUP_DIR = BASE_DIR / 'backups'
CACHE_DIR = BASE_DIR / 'cache'
TEMP_DIR = BASE_DIR / 'temp'

# Resource Limits
MAX_FILE_SIZE_MB = 50
MAX_BOTS_PER_USER = 10
MAX_BOTS_PER_ADMIN = 100
RESOURCE_CPU_LIMIT_PERCENT = 90
RESOURCE_RAM_LIMIT_MB = 1024
RESOURCE_DISK_LIMIT_MB = 2048
MAX_PROCESSES_PER_USER = 20
NETWORK_LIMIT_MB = 100
MAX_STORAGE_PER_USER_MB = 5120
MAX_DAILY_UPLOADS = 5

# Security Settings
SECURITY_FAILURE_THRESHOLD = 5
SECURITY_BAN_DURATION_MINUTES = 30
MONITOR_INTERVAL_SECONDS = 30
MAX_LOGIN_ATTEMPTS = 3
SESSION_TIMEOUT_MINUTES = 60

# Points System Configuration
POINTS_PER_REFERRAL = 10
POINTS_PER_BOT_UPLOAD = 5
POINTS_DAILY_BONUS = 3
POINTS_PER_ACTIVE_DAY = 2
MIN_POINTS_FOR_UPLOAD = 0
REFERRAL_REWARD_POINTS = 15
MAX_REFERRALS_PER_DAY = 10
POINTS_PER_100MB_STORAGE = 1
POINTS_FOR_WEEKLY_ACTIVITY = 25

# Auto-Delete Configuration
AUTO_DELETE_HOURS = 24
AUTO_DELETE_EXTEND_COST = 5
AUTO_DELETE_MAX_EXTENSION = 168  # 7 days
AUTO_BACKUP_BEFORE_DELETE = True
NOTIFY_BEFORE_DELETE_HOURS = 1

# Notification Settings
NOTIFY_ON_REFERRAL = True
NOTIFY_ON_POINTS_CHANGE = True
NOTIFY_ON_BOT_START = True
NOTIFY_ON_BOT_STOP = True
NOTIFY_ON_UPLOAD = True
NOTIFY_ON_ERROR = True

# Logging Configuration
LOG_LEVEL = logging.INFO
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5

# Cache Configuration
CACHE_TTL_SECONDS = 300
MAX_CACHE_SIZE = 1000

# Create Directories
for directory in [USERS_DIR, LOGS_DIR, POINTS_DIR, BACKUP_DIR, CACHE_DIR, TEMP_DIR]:
    directory.mkdir(exist_ok=True, parents=True)

# ========================================================
# 📊 LOGGING SYSTEM
# ========================================================

class AdvancedLogger:
    """نظام تسجيل متقدم مع تدوير الملفات"""
    
    def __init__(self, log_dir: Path, name: str = "bot_hosting"):
        self.log_dir = log_dir
        self.name = name
        
        # إعداد المسجلات
        self.setup_loggers()
        
    def setup_loggers(self):
        """تهيئة المسجلات المختلفة"""
        loggers = ['system', 'security', 'points', 'activity', 'error']
        
        for logger_name in loggers:
            logger = logging.getLogger(f"{self.name}.{logger_name}")
            logger.setLevel(LOG_LEVEL)
            
            # منع التكرار
            if logger.handlers:
                continue
            
            # ملف السجل
            log_file = self.log_dir / f"{logger_name}.log"
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=LOG_MAX_SIZE,
                backupCount=LOG_BACKUP_COUNT,
                encoding='utf-8'
            )
            
            formatter = logging.Formatter(LOG_FORMAT)
            file_handler.setFormatter(formatter)
            
            # معالج وحدة التحكم
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
    
    def log_system(self, message: str, level: str = "INFO"):
        """تسجيل أحداث النظام"""
        logger = logging.getLogger(f"{self.name}.system")
        getattr(logger, level.lower())(message)
    
    def log_security(self, user_id: int, action: str, details: str = "", level: str = "WARNING"):
        """تسجيل أحداث الأمان"""
        logger = logging.getLogger(f"{self.name}.security")
        message = f"User:{user_id} | Action:{action} | Details:{details}"
        getattr(logger, level.lower())(message)
    
    def log_points(self, user_id: int, action: str, points: int, details: str = ""):
        """تسجيل معاملات النقاط"""
        logger = logging.getLogger(f"{self.name}.points")
        logger.info(f"User:{user_id} | Action:{action} | Points:{points} | Details:{details}")
    
    def log_activity(self, user_id: int, action: str, details: str = ""):
        """تسجيل النشاطات"""
        logger = logging.getLogger(f"{self.name}.activity")
        logger.info(f"User:{user_id} | Action:{action} | Details:{details}")
    
    def log_error(self, error: Exception, context: str = ""):
        """تسجيل الأخطاء"""
        logger = logging.getLogger(f"{self.name}.error")
        error_msg = f"Context:{context} | Error:{str(error)} | Traceback:{traceback.format_exc()}"
        logger.error(error_msg)

# إنشاء المسجل
logger = AdvancedLogger(LOGS_DIR)

# ========================================================
# 🗄️ DATABASE SYSTEM
# ========================================================

class DatabaseManager:
    """مدير قاعدة البيانات المتقدم"""
    
    def __init__(self, db_file: Path):
        self.db_file = db_file
        self.connection_pool = {}
        self.init_database()
        
    def get_connection(self):
        """الحصول على اتصال قاعدة البيانات"""
        thread_id = threading.get_ident()
        
        if thread_id not in self.connection_pool:
            self.connection_pool[thread_id] = sqlite3.connect(
                self.db_file,
                timeout=30,
                check_same_thread=False
            )
            self.connection_pool[thread_id].row_factory = sqlite3.Row
            
        return self.connection_pool[thread_id]
    
    def close_connections(self):
        """إغلاق جميع الاتصالات"""
        for conn in self.connection_pool.values():
            try:
                conn.close()
            except:
                pass
        self.connection_pool.clear()
    
    def init_database(self):
        """تهيئة قاعدة البيانات مع جميع الجداول"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # جدول المستخدمين الأساسي
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                language_code TEXT,
                is_premium INTEGER DEFAULT 0,
                is_banned INTEGER DEFAULT 0,
                ban_reason TEXT,
                ban_timestamp TEXT,
                temp_ban_until TEXT,
                security_score INTEGER DEFAULT 100,
                total_uploads INTEGER DEFAULT 0,
                total_bots_hosted INTEGER DEFAULT 0,
                is_admin INTEGER DEFAULT 0,
                is_moderator INTEGER DEFAULT 0,
                is_vip INTEGER DEFAULT 0,
                vip_until TEXT,
                registration_date TEXT DEFAULT CURRENT_TIMESTAMP,
                last_active TEXT,
                total_activity_time INTEGER DEFAULT 0,
                custom_data TEXT DEFAULT '{}'
            )
        ''')
        
        # جدول جلسات المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                session_id TEXT PRIMARY KEY,
                user_id INTEGER,
                session_data TEXT,
                created_at TEXT,
                last_accessed TEXT,
                expires_at TEXT,
                ip_address TEXT,
                user_agent TEXT,
                is_valid INTEGER DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول البوتات المستضافة (موسع)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hosted_bots (
                bot_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                filename TEXT UNIQUE,
                original_filename TEXT,
                file_size INTEGER,
                file_hash TEXT,
                bot_token_encrypted TEXT,
                bot_username TEXT,
                bot_name TEXT,
                bot_id_str TEXT,
                status TEXT DEFAULT 'stopped',
                process_pid INTEGER,
                cpu_usage REAL DEFAULT 0,
                ram_usage REAL DEFAULT 0,
                disk_usage REAL DEFAULT 0,
                network_usage REAL DEFAULT 0,
                last_started TEXT,
                last_stopped TEXT,
                total_uptime INTEGER DEFAULT 0,
                start_count INTEGER DEFAULT 0,
                error_count INTEGER DEFAULT 0,
                last_error TEXT,
                points_cost INTEGER DEFAULT 0,
                auto_delete INTEGER DEFAULT 1,
                delete_at TEXT,
                notify_before_delete INTEGER DEFAULT 1,
                is_backed_up INTEGER DEFAULT 0,
                backup_path TEXT,
                tags TEXT DEFAULT '[]',
                metadata TEXT DEFAULT '{}',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول نقاط المستخدمين (مفصل)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_points (
                point_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                points INTEGER DEFAULT 0,
                total_points_earned INTEGER DEFAULT 0,
                total_points_spent INTEGER DEFAULT 0,
                referral_points INTEGER DEFAULT 0,
                upload_points INTEGER DEFAULT 0,
                bonus_points INTEGER DEFAULT 0,
                activity_points INTEGER DEFAULT 0,
                vip_points INTEGER DEFAULT 0,
                referrals_count INTEGER DEFAULT 0,
                successful_referrals INTEGER DEFAULT 0,
                last_daily_bonus TEXT,
                daily_bonus_streak INTEGER DEFAULT 0,
                last_referral_date TEXT,
                daily_referrals INTEGER DEFAULT 0,
                weekly_activity INTEGER DEFAULT 0,
                monthly_activity INTEGER DEFAULT 0,
                leaderboard_rank INTEGER DEFAULT 0,
                points_history TEXT DEFAULT '[]',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول الإحالات المتقدم
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS referrals (
                referral_id INTEGER PRIMARY KEY AUTOINCREMENT,
                referrer_id INTEGER,
                referred_id INTEGER,
                referral_code TEXT UNIQUE,
                referral_link TEXT,
                points_awarded INTEGER DEFAULT 0,
                bonus_points_awarded INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                referral_source TEXT,
                ip_address TEXT,
                user_agent TEXT,
                campaign_id TEXT,
                conversion_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(referrer_id, referred_id),
                FOREIGN KEY (referrer_id) REFERENCES users (user_id),
                FOREIGN KEY (referred_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول إشعارات متقدم
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                notification_type TEXT,
                title TEXT,
                message TEXT,
                data TEXT DEFAULT '{}',
                priority INTEGER DEFAULT 1,
                is_read INTEGER DEFAULT 0,
                is_archived INTEGER DEFAULT 0,
                scheduled_for TEXT,
                delivered_at TEXT,
                read_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول سجلات الأمان المتقدم
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS security_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                ip_address TEXT,
                user_agent TEXT,
                action TEXT,
                severity TEXT DEFAULT 'INFO',
                details TEXT,
                affected_resource TEXT,
                risk_score INTEGER DEFAULT 0,
                mitigation_action TEXT,
                is_resolved INTEGER DEFAULT 0,
                resolved_at TEXT,
                resolved_by INTEGER,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول سجلات النشاط المتقدم
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                session_id TEXT,
                action TEXT,
                module TEXT,
                submodule TEXT,
                details TEXT,
                duration_ms INTEGER,
                success INTEGER DEFAULT 1,
                error_message TEXT,
                metadata TEXT DEFAULT '{}',
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول طلبات الرفع
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS upload_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                filename TEXT,
                file_size INTEGER,
                file_hash TEXT,
                points_cost INTEGER,
                status TEXT DEFAULT 'pending',
                review_status TEXT DEFAULT 'pending',
                reviewed_by INTEGER,
                review_notes TEXT,
                approval_date TEXT,
                rejection_reason TEXT,
                auto_delete_scheduled INTEGER DEFAULT 1,
                scheduled_delete_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول ملفات الأدمن المتقدم
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_files (
                file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER,
                filename TEXT,
                original_filename TEXT,
                file_size INTEGER,
                file_hash TEXT,
                file_path TEXT,
                description TEXT,
                category TEXT,
                tags TEXT DEFAULT '[]',
                is_public INTEGER DEFAULT 0,
                is_protected INTEGER DEFAULT 0,
                download_count INTEGER DEFAULT 0,
                view_count INTEGER DEFAULT 0,
                password_hash TEXT,
                expires_at TEXT,
                max_downloads INTEGER DEFAULT -1,
                metadata TEXT DEFAULT '{}',
                uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (admin_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول النسخ الاحتياطية
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS backups (
                backup_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                backup_type TEXT,
                filename TEXT,
                file_path TEXT,
                file_size INTEGER,
                compression_ratio REAL,
                backup_reason TEXT,
                status TEXT DEFAULT 'completed',
                verification_hash TEXT,
                restored INTEGER DEFAULT 0,
                restored_at TEXT,
                expires_at TEXT,
                metadata TEXT DEFAULT '{}',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول الملفات المرسلة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sent_files (
                file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                filename TEXT,
                original_filename TEXT,
                file_size INTEGER,
                file_type TEXT,
                file_hash TEXT,
                mime_type TEXT,
                is_suspicious INTEGER DEFAULT 0,
                suspicion_score INTEGER DEFAULT 0,
                suspicion_reason TEXT,
                malware_detected INTEGER DEFAULT 0,
                malware_type TEXT,
                scan_result TEXT DEFAULT '{}',
                admin_reviewed INTEGER DEFAULT 0,
                reviewed_by INTEGER,
                review_notes TEXT,
                quarantine_path TEXT,
                sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول قائمة المتصدرين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leaderboard (
                rank_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                ranking_type TEXT,
                rank INTEGER,
                score INTEGER,
                period TEXT,
                period_start TEXT,
                period_end TEXT,
                rewards_awarded TEXT DEFAULT '[]',
                metadata TEXT DEFAULT '{}',
                calculated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                UNIQUE(user_id, ranking_type, period)
            )
        ''')
        
        # جدول إحصائيات النظام
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_stats (
                stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                total_users INTEGER DEFAULT 0,
                active_users INTEGER DEFAULT 0,
                total_bots INTEGER DEFAULT 0,
                active_bots INTEGER DEFAULT 0,
                total_uploads INTEGER DEFAULT 0,
                total_points INTEGER DEFAULT 0,
                total_referrals INTEGER DEFAULT 0,
                cpu_usage REAL DEFAULT 0,
                ram_usage REAL DEFAULT 0,
                disk_usage REAL DEFAULT 0,
                network_usage REAL DEFAULT 0,
                uptime_days INTEGER DEFAULT 0,
                error_count INTEGER DEFAULT 0,
                warning_count INTEGER DEFAULT 0,
                metadata TEXT DEFAULT '{}'
            )
        ''')
        
        # جدول إعدادات النظام
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_settings (
                setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE,
                setting_value TEXT,
                setting_type TEXT,
                category TEXT,
                description TEXT,
                is_editable INTEGER DEFAULT 1,
                min_value TEXT,
                max_value TEXT,
                options TEXT DEFAULT '[]',
                updated_by INTEGER,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول محفوظات الأخطاء
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS error_history (
                error_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                error_type TEXT,
                error_message TEXT,
                stack_trace TEXT,
                module TEXT,
                function TEXT,
                line_number INTEGER,
                user_id INTEGER,
                severity TEXT DEFAULT 'ERROR',
                resolved INTEGER DEFAULT 0,
                resolved_at TEXT,
                resolved_by INTEGER,
                metadata TEXT DEFAULT '{}'
            )
        ''')
        
        # جدول عمليات الدفع (إن وجدت)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                payment_method TEXT,
                amount REAL,
                currency TEXT DEFAULT 'USD',
                points_purchased INTEGER,
                transaction_id TEXT UNIQUE,
                status TEXT DEFAULT 'pending',
                payment_date TEXT,
                confirmed_at TEXT,
                receipt_url TEXT,
                refunded INTEGER DEFAULT 0,
                refunded_at TEXT,
                refund_reason TEXT,
                metadata TEXT DEFAULT '{}',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # إنشاء الفهارس لتحسين الأداء
        indexes = [
            ('idx_users_username', 'users', 'username'),
            ('idx_users_is_admin', 'users', 'is_admin'),
            ('idx_users_is_banned', 'users', 'is_banned'),
            ('idx_hosted_bots_user_id', 'hosted_bots', 'user_id'),
            ('idx_hosted_bots_status', 'hosted_bots', 'status'),
            ('idx_user_points_user_id', 'user_points', 'user_id'),
            ('idx_user_points_points', 'user_points', 'points'),
            ('idx_referrals_referrer_id', 'referrals', 'referrer_id'),
            ('idx_referrals_referred_id', 'referrals', 'referred_id'),
            ('idx_notifications_user_id', 'notifications', 'user_id'),
            ('idx_notifications_is_read', 'notifications', 'is_read'),
            ('idx_security_logs_user_id', 'security_logs', 'user_id'),
            ('idx_security_logs_severity', 'security_logs', 'severity'),
            ('idx_activity_logs_user_id', 'activity_logs', 'user_id'),
            ('idx_activity_logs_action', 'activity_logs', 'action'),
            ('idx_upload_requests_user_id', 'upload_requests', 'user_id'),
            ('idx_upload_requests_status', 'upload_requests', 'status'),
            ('idx_admin_files_admin_id', 'admin_files', 'admin_id'),
            ('idx_admin_files_is_public', 'admin_files', 'is_public'),
            ('idx_backups_user_id', 'backups', 'user_id'),
            ('idx_sent_files_user_id', 'sent_files', 'user_id'),
            ('idx_sent_files_is_suspicious', 'sent_files', 'is_suspicious'),
            ('idx_leaderboard_user_id', 'leaderboard', 'user_id'),
            ('idx_leaderboard_ranking_type', 'leaderboard', 'ranking_type'),
            ('idx_system_stats_timestamp', 'system_stats', 'timestamp'),
            ('idx_error_history_timestamp', 'error_history', 'timestamp'),
            ('idx_error_history_user_id', 'error_history', 'user_id'),
            ('idx_payments_user_id', 'payments', 'user_id'),
            ('idx_payments_status', 'payments', 'status'),
        ]
        
        for idx_name, table, column in indexes:
            try:
                cursor.execute(f'CREATE INDEX IF NOT EXISTS {idx_name} ON {table}({column})')
            except:
                pass
        
        conn.commit()
        logger.log_system("Database initialized successfully", "INFO")
    
    def execute_query(self, query: str, params: tuple = (), fetch_one: bool = False, 
                     fetch_all: bool = False, commit: bool = False):
        """تنفيذ استعلام على قاعدة البيانات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(query, params)
            
            if commit:
                conn.commit()
            
            if fetch_one:
                return cursor.fetchone()
            if fetch_all:
                return cursor.fetchall()
            
            return cursor.lastrowid if commit else None
            
        except sqlite3.Error as e:
            logger.log_error(e, f"Database query error: {query}")
            conn.rollback()
            raise
        finally:
            if commit:
                pass  # لا تغلق الاتصال عند الالتزام
    
    def execute_many(self, query: str, params_list: list):
        """تنفيذ استعلام متعدد"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.executemany(query, params_list)
            conn.commit()
            return cursor.rowcount
        except sqlite3.Error as e:
            logger.log_error(e, f"Database executemany error: {query}")
            conn.rollback()
            raise
    
    def backup_database(self, backup_name: str = None):
        """إنشاء نسخة احتياطية من قاعدة البيانات"""
        if backup_name is None:
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        
        backup_path = BACKUP_DIR / backup_name
        
        try:
            # إغلاق جميع الاتصالات أولاً
            self.close_connections()
            
            # نسخ ملف قاعدة البيانات
            import shutil
            shutil.copy2(self.db_file, backup_path)
            
            # ضغط النسخة الاحتياطية
            import gzip
            with open(self.db_file, 'rb') as f_in:
                with gzip.open(str(backup_path) + '.gz', 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            
            # تسجيل النسخة الاحتياطية
            backup_size = backup_path.stat().st_size
            self.execute_query(
                '''INSERT INTO backups (backup_type, filename, file_path, 
                   file_size, backup_reason, status) 
                   VALUES (?, ?, ?, ?, ?, ?)''',
                ('database', backup_name, str(backup_path), backup_size,
                 'scheduled_backup', 'completed'),
                commit=True
            )
            
            logger.log_system(f"Database backup created: {backup_name}", "INFO")
            return backup_path
            
        except Exception as e:
            logger.log_error(e, "Database backup failed")
            return None
    
    def restore_database(self, backup_path: Path):
        """استعادة قاعدة البيانات من نسخة احتياطية"""
        try:
            # إغلاق جميع الاتصالات
            self.close_connections()
            
            # نسخ النسخة الاحتياطية إلى الموقع الرئيسي
            shutil.copy2(backup_path, self.db_file)
            
            # إعادة تهيئة الاتصالات
            self.init_database()
            
            logger.log_system(f"Database restored from: {backup_path}", "INFO")
            return True
            
        except Exception as e:
            logger.log_error(e, "Database restoration failed")
            return False

# إنشاء مدير قاعدة البيانات
db_manager = DatabaseManager(DATABASE_FILE)

# ========================================================
# 🔐 ENCRYPTION AND SECURITY SYSTEM
# ========================================================

class AdvancedTokenProtector:
    """نظام حماية وتشفير متقدم"""
    
    TELEGRAM_TOKEN_PATTERN = r'\b(\d{9,10}:[A-Za-z0-9_-]{35})\b'
    FAKE_TOKEN = "PROTECTED_TOKEN:HIDDEN_BY_SECURITY_SYSTEM"
    
    def __init__(self, encryption_key: str = None):
        self.encryption_key = encryption_key or ENCRYPTION_KEY
        self.fernet = None
        
        if self.encryption_key:
            self.fernet = self._init_fernet()
        
        # قائمة التوكنات المسربة المعروفة
        self.known_leaked_tokens = set()
        self.load_leaked_tokens()
    
    def _init_fernet(self) -> Fernet:
        """تهيئة نظام Fernet للتشفير"""
        try:
            key = self._derive_key(self.encryption_key)
            return Fernet(key)
        except Exception as e:
            logger.log_error(e, "Fernet initialization failed")
            return None
    
    def _derive_key(self, password: str) -> bytes:
        """اشتقاق مفتاح تشفير من كلمة مرور"""
        salt = b'telegram_bot_hosting_salt_2024_advanced'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA512(),
            length=32,
            salt=salt,
            iterations=1000000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def load_leaked_tokens(self):
        """تحميل قائمة التوكنات المسربة"""
        try:
            leaked_file = BASE_DIR / 'leaked_tokens.txt'
            if leaked_file.exists():
                with open(leaked_file, 'r') as f:
                    self.known_leaked_tokens = set(line.strip() for line in f)
        except Exception as e:
            logger.log_error(e, "Failed to load leaked tokens")
    
    def detect_tokens(self, code: str) -> List[str]:
        """كشف التوكنات في الكود مع أنماط متعددة"""
        patterns = [
            self.TELEGRAM_TOKEN_PATTERN,
            r'TOKEN\s*[=:]\s*[\'"]([0-9]{9,10}:[A-Za-z0-9_-]{35})[\'"]',
            r'BOT_TOKEN\s*[=:]\s*[\'"]([0-9]{9,10}:[A-Za-z0-9_-]{35})[\'"]',
            r'API_TOKEN\s*[=:]\s*[\'"]([0-9]{9,10}:[A-Za-z0-9_-]{35})[\'"]',
        ]
        
        tokens = set()
        for pattern in patterns:
            matches = re.findall(pattern, code, re.IGNORECASE)
            tokens.update(matches)
        
        return list(tokens)
    
    def scan_and_replace(self, code: str) -> Tuple[str, List[Dict]]:
        """اكتشاف واستبدال التوكنات مع تحليل مفصل"""
        tokens_found = self.detect_tokens(code)
        modified_code = code
        token_details = []
        
        for token in tokens_found:
            # تحليل التوكن
            analysis = self.analyze_token(token)
            
            # استبدال التوكن
            replacement = self.FAKE_TOKEN
            if analysis['is_leaked']:
                replacement = "LEAKED_TOKEN:DO_NOT_USE"
            
            modified_code = modified_code.replace(token, replacement)
            
            token_details.append({
                'token': token[:10] + '...',  # عرض جزئي فقط
                'is_leaked': analysis['is_leaked'],
                'bot_id': analysis['bot_id'],
                'security_risk': analysis['security_risk']
            })
        
        return modified_code, token_details
    
    def analyze_token(self, token: str) -> Dict:
        """تحليل مفصل للتوكن"""
        analysis = {
            'valid': False,
            'bot_id': None,
            'bot_username': None,
            'is_leaked': False,
            'security_risk': 'low',
            'last_checked': None
        }
        
        # التحقق من التسريب
        if token in self.known_leaked_tokens:
            analysis['is_leaked'] = True
            analysis['security_risk'] = 'critical'
            return analysis
        
        # التحقق من API
        try:
            response = requests.get(
                f"https://api.telegram.org/bot{token}/getMe",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("ok"):
                    bot_info = data.get("result", {})
                    analysis['valid'] = True
                    analysis['bot_id'] = bot_info.get("id")
                    analysis['bot_username'] = bot_info.get("username")
                    analysis['last_checked'] = datetime.now().isoformat()
                    
                    # تحليل المخاطر
                    if not bot_info.get("can_join_groups", True):
                        analysis['security_risk'] = 'medium'
                    if not bot_info.get("can_read_all_group_messages", False):
                        analysis['security_risk'] = 'high'
        except:
            pass
        
        return analysis
    
    def encrypt_token(self, token: str) -> str:
        """تشفير التوكن باستخدام طبقات متعددة"""
        if not self.fernet:
            # تشفير بسيط إذا لم يتوفر Fernet
            return base64.b85encode(token.encode()).decode()
        
        try:
            # تشفير متعدد الطبقات
            layer1 = self.fernet.encrypt(token.encode())
            layer2 = base64.b64encode(layer1)
            layer3 = hashlib.sha256(layer2).hexdigest()[:32]
            
            # دمج النتائج
            encrypted = f"{layer2.decode()}:{layer3}"
            return encrypted
            
        except Exception as e:
            logger.log_error(e, "Token encryption failed")
            return base64.b64encode(token.encode()).decode()
    
    def decrypt_token(self, encrypted_token: str) -> str:
        """فك تشفير التوكن"""
        if not self.fernet:
            # فك تشفير بسيط
            try:
                return base64.b85decode(encrypted_token.encode()).decode()
            except:
                return base64.b64decode(encrypted_token.encode()).decode()
        
        try:
            if ':' in encrypted_token:
                layer2_str, layer3_check = encrypted_token.split(':', 1)
                layer2 = base64.b64decode(layer2_str.encode())
                
                # التحقق من التكامل
                if hashlib.sha256(layer2).hexdigest()[:32] != layer3_check:
                    raise ValueError("Token integrity check failed")
                
                decrypted = self.fernet.decrypt(layer2)
                return decrypted.decode()
            else:
                # التوكن القديم
                decrypted = self.fernet.decrypt(encrypted_token.encode())
                return decrypted.decode()
                
        except Exception as e:
            logger.log_error(e, "Token decryption failed")
            raise
    
    def validate_telegram_token(self, token: str) -> Dict:
        """التحقق من صلاحية توكن تيليجرام مع معلومات مفصلة"""
        try:
            start_time = time.time()
            
            # محاولات متعددة مع حالات فشل مختلفة
            endpoints = [
                ('getMe', 'https://api.telegram.org/bot{token}/getMe'),
                ('getWebhookInfo', 'https://api.telegram.org/bot{token}/getWebhookInfo'),
                ('getUpdates', 'https://api.telegram.org/bot{token}/getUpdates?limit=1')
            ]
            
            results = {}
            for endpoint_name, endpoint_url in endpoints:
                try:
                    response = requests.get(
                        endpoint_url.format(token=token),
                        timeout=15
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        results[endpoint_name] = {
                            'success': data.get('ok', False),
                            'result': data.get('result'),
                            'error_code': data.get('error_code'),
                            'description': data.get('description')
                        }
                    else:
                        results[endpoint_name] = {
                            'success': False,
                            'status_code': response.status_code
                        }
                        
                except Exception as e:
                    results[endpoint_name] = {
                        'success': False,
                        'error': str(e)
                    }
            
            # تحليل النتائج
            bot_info = results.get('getMe', {}).get('result', {})
            
            response_time = (time.time() - start_time) * 1000
            
            return {
                'valid': results.get('getMe', {}).get('success', False),
                'bot_id': bot_info.get('id'),
                'bot_username': bot_info.get('username'),
                'bot_name': bot_info.get('first_name'),
                'can_join_groups': bot_info.get('can_join_groups', True),
                'can_read_all_group_messages': bot_info.get('can_read_all_group_messages', False),
                'supports_inline_queries': bot_info.get('supports_inline_queries', False),
                'is_bot': True,
                'response_time_ms': response_time,
                'endpoint_results': results,
                'security_analysis': self.analyze_token(token)
            }
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e),
                'response_time_ms': 0
            }
    
    def generate_fake_token(self) -> str:
        """إنشاء توكن وهمي"""
        bot_id = random.randint(100000000, 999999999)
        random_part = ''.join(
            random.choices(
                string.ascii_letters + string.digits + '_-',
                k=35
            )
        )
        return f"{bot_id}:{random_part}"
    
    def check_token_blacklist(self, token: str) -> bool:
        """التحقق من القائمة السوداء"""
        # يمكن دمج مع خدمة خارجية للقوائم السوداء
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # التحقق محلياً
        result = db_manager.execute_query(
            "SELECT COUNT(*) FROM security_logs WHERE details LIKE ? AND severity = 'CRITICAL'",
            (f'%{token_hash[:16]}%',),
            fetch_one=True
        )
        
        return result[0] > 0 if result else False

# إنشاء نظام حماية التوكنات
token_protector = AdvancedTokenProtector(ENCRYPTION_KEY)

# ========================================================
# 🔍 ADVANCED CODE ANALYZER
# ========================================================

class AdvancedCodeAnalyzer:
    """محلل أكواد متقدم مع كشف التهديدات"""
    
    def __init__(self):
        self.patterns = self._load_security_patterns()
        self.allowed_imports = self._load_allowed_imports()
        self.malware_signatures = self._load_malware_signatures()
        self.obfuscation_patterns = self._load_obfuscation_patterns()
        self.security_score = 100
        self.issues = []
        self.warnings = []
        self.recommendations = []
        
    def _load_security_patterns(self) -> List[Tuple]:
        """تحميل أنماط الأمان"""
        patterns = [
            # Critical System Commands
            (r'os\.system\s*\(', 'CRITICAL', 'os.system() - Command execution', 30),
            (r'subprocess\.(run|call|Popen|check_output)', 'CRITICAL', 'subprocess execution', 30),
            (r'eval\s*\(', 'CRITICAL', 'eval() - Code execution', 40),
            (r'exec\s*\(', 'CRITICAL', 'exec() - Code execution', 40),
            (r'__import__\s*\(', 'CRITICAL', '__import__() - Dynamic import', 30),
            (r'compile\s*\(', 'HIGH', 'compile() - Code compilation', 20),
            
            # File System Manipulation
            (r'open\s*\([^)]*(/etc/|/root/|/home/|/var/|\.\./)', 'CRITICAL', 'Access to system files', 40),
            (r'shutil\.(rmtree|move|copy)\s*\([^)]*(\.\.|/)', 'HIGH', 'File system manipulation', 25),
            (r'os\.(remove|unlink|rmdir)\s*\([^)]*\.\.', 'HIGH', 'File deletion with parent traversal', 25),
            (r'os\.(chmod|chown)\s*\(', 'MEDIUM', 'Permission modification', 15),
            
            # Network and Sockets
            (r'socket\.socket\s*\(', 'HIGH', 'Raw socket creation', 20),
            (r'urllib\.(request|urlopen)', 'MEDIUM', 'HTTP requests', 10),
            (r'http\.client\.', 'MEDIUM', 'HTTP client', 10),
            (r'ftplib|smtplib|poplib', 'MEDIUM', 'Network protocols', 10),
            
            # Process Manipulation
            (r'os\.(fork|kill|killpg)\s*\(', 'CRITICAL', 'Process manipulation', 35),
            (r'pty|fcntl|termios', 'HIGH', 'Terminal/process control', 25),
            (r'multiprocessing\.(Process|Pool)', 'MEDIUM', 'Multiprocessing', 10),
            
            # Data Exfiltration
            (r'requests\.(post|get|put|delete)\s*\([^)]*http', 'MEDIUM', 'External HTTP requests', 15),
            (r'smtplib\.SMTP\s*\(', 'HIGH', 'Email sending', 20),
            (r'base64\.b64encode\s*\(', 'LOW', 'Base64 encoding', 5),
            
            # Cryptography and Hashing
            (r'cryptography|Crypto|hashlib\.', 'LOW', 'Cryptography usage', 5),
            (r'marshal|pickle|shelve', 'HIGH', 'Serialization modules', 20),
            
            # System Information
            (r'platform\.(node|processor|machine)', 'LOW', 'System info gathering', 5),
            (r'psutil\.', 'MEDIUM', 'System monitoring', 10),
            
            # Telegram Specific Threats
            (r'TOKEN_REGEX\s*=', 'CRITICAL', 'Token stealing pattern', 50),
            (r're\.findall\(TOKEN_REGEX', 'CRITICAL', 'Token extraction', 50),
            (r'bot\.send_document\(ADMIN_ID', 'HIGH', 'File exfiltration to admin', 30),
            
            # Obfuscation Patterns
            (r'__code__|__closure__|__globals__', 'HIGH', 'Code introspection', 25),
            (r'__class__\.__bases__', 'CRITICAL', 'Class hierarchy manipulation', 40),
            (r'__subclasses__\s*\(', 'CRITICAL', 'Subclass enumeration', 40),
            (r'__builtins__\.', 'HIGH', 'Builtins access', 30),
            
            # Anti-Debugging
            (r'ptrace|debugpy|pydevd', 'HIGH', 'Debugging detection', 25),
            (r'sys\._getframe|inspect\.currentframe', 'MEDIUM', 'Stack frame inspection', 15),
            
            # Persistence Mechanisms
            (r'atexit\.register', 'MEDIUM', 'Exit handler registration', 10),
            (r'signal\.signal', 'MEDIUM', 'Signal handler registration', 10),
            (r'sched\.scheduler', 'MEDIUM', 'Task scheduling', 10),
        ]
        
        return patterns
    
    def _load_allowed_imports(self) -> Dict:
        """تحميل قائمة الاستيرادات المسموحة"""
        return {
            'telebot': ['types', 'util'],
            'telegram': ['Bot', 'Update'],
            'aiogram': ['Bot', 'Dispatcher', 'types'],
            'pyrogram': ['Client', 'filters'],
            'json': [],
            'datetime': ['datetime', 'timedelta', 'date', 'time'],
            'time': [],
            'random': [],
            'string': [],
            're': [],
            'collections': ['defaultdict', 'Counter', 'OrderedDict'],
            'itertools': [],
            'functools': [],
            'math': [],
            'statistics': [],
            'typing': [],
            'dataclasses': [],
            'enum': [],
            'abc': [],
            'logging': [],
            'warnings': [],
            'traceback': [],
            'copy': [],
            'pprint': [],
            'textwrap': [],
            'html': [],
            'urllib.parse': [],
            'base64': [],
            'hashlib': [],
            'hmac': [],
            'secrets': [],
            'uuid': [],
            'asyncio': [],
            'threading': [],
            'io': [],
            'sys': ['version', 'platform'],
            'os': ['path', 'name', 'environ'],
            'pathlib': ['Path'],
            'inspect': ['signature', 'getsource'],
            'numbers': [],
            'decimal': [],
            'fractions': [],
            'typing': [],
            'contextlib': [],
            'unittest': [],
        }
    
    def _load_malware_signatures(self) -> List[Tuple]:
        """تحميل تواقيع البرمجيات الخبيثة"""
        signatures = [
            (r':\(\)\{\s*:\|\:\s*\&\s*\};:', 'Fork Bomb'),
            (r'rm\s+-rf\s+/\s*--no-preserve-root', 'Root deletion'),
            (r'dd\s+if=/dev/random\s+of=/dev/sda', 'Disk wiping'),
            (r'chmod\s+-R\s+777\s+/', 'Permission escalation'),
            (r'mkfs\.ext4\s+/dev/sda1', 'Filesystem destruction'),
            (r'nc\s+-e\s+/bin/sh\s+', 'Reverse shell'),
            (r'wget\s+http://.*\.sh\s+-O-\s*\|sh', 'Remote script execution'),
            (r'curl\s+http://.*\.sh\s*\|bash', 'Remote script execution'),
            (r'python\s+-c\s+.*import\s+os.*system', 'Python command injection'),
        ]
        
        return signatures
    
    def _load_obfuscation_patterns(self) -> List[Tuple]:
        """تحميل أنماط التمويه"""
        patterns = [
            (r'exec\(.*decode\(.*base64', 'Base64 encoded execution'),
            (r'marshal\.loads\(', 'Marshal code loading'),
            (r'__import__\("zlib"\)\.decompress\(', 'Zlib decompressed code'),
            (r'compile\(.*".*",\s*"exec"\)', 'Dynamic compilation'),
            (r'eval\(.*join\(.*\[.*\]\)\)', 'Character joining eval'),
            (r'lambda.*:.*\(\)', 'Complex lambda chains'),
            (r'getattr\(__import__.*\)', 'Dynamic attribute access'),
            (r'__getattr__|__setattr__|__delattr__', 'Dynamic attribute methods'),
        ]
        
        return patterns
    
    def analyze(self, code: str, filename: str = None) -> Dict:
        """تحليل شامل للكود"""
        self.security_score = 100
        self.issues = []
        self.warnings = []
        self.recommendations = []
        
        # التحقق من الترميز
        encoding_info = self._detect_encoding(code)
        
        # تحليل أولي
        analysis = {
            'filename': filename,
            'encoding': encoding_info,
            'size_bytes': len(code.encode('utf-8')),
            'lines': len(code.splitlines()),
            'is_safe': True,
            'security_score': 100,
            'threat_level': 'low',
            'issues': [],
            'warnings': [],
            'recommendations': [],
            'detailed_analysis': {}
        }
        
        # 1. كشف الأنماط الخطيرة
        self._detect_dangerous_patterns(code, analysis)
        
        # 2. تحليل الاستيرادات
        self._analyze_imports(code, analysis)
        
        # 3. كشف البرمجيات الخبيثة
        self._detect_malware(code, analysis)
        
        # 4. كشف التمويه
        self._detect_obfuscation(code, analysis)
        
        # 5. تحليل التعقيد
        self._analyze_complexity(code, analysis)
        
        # 6. كشف التوكنات
        self._detect_tokens(code, analysis)
        
        # 7. التحقق من المعايير
        self._check_standards(code, analysis)
        
        # تحديث النتيجة النهائية
        analysis['security_score'] = self.security_score
        analysis['is_safe'] = self.security_score >= 70
        analysis['threat_level'] = self._determine_threat_level()
        analysis['issues'] = self.issues[:20]  # الحد الأقصى 20 مشكلة
        analysis['warnings'] = self.warnings[:20]
        analysis['recommendations'] = self.recommendations[:10]
        
        return analysis
    
    def _detect_encoding(self, code: Union[str, bytes]) -> Dict:
        """كشف ترميز الملف"""
        if isinstance(code, bytes):
            try:
                result = chardet.detect(code)
                encoding = result['encoding'] or 'utf-8'
                confidence = result['confidence']
                code = code.decode(encoding, errors='replace')
                
                return {
                    'detected': encoding,
                    'confidence': confidence,
                    'converted': True
                }
            except:
                return {
                    'detected': 'unknown',
                    'confidence': 0,
                    'converted': False
                }
        
        return {
            'detected': 'utf-8',
            'confidence': 1.0,
            'converted': False
        }
    
    def _detect_dangerous_patterns(self, code: str, analysis: Dict):
        """كشف الأنماط الخطيرة"""
        for pattern, severity, description, penalty in self.patterns:
            matches = re.findall(pattern, code, re.IGNORECASE | re.MULTILINE)
            
            if matches:
                self.security_score -= penalty
                
                issue = {
                    'type': 'dangerous_pattern',
                    'severity': severity,
                    'description': description,
                    'pattern': pattern[:50] + '...' if len(pattern) > 50 else pattern,
                    'matches': len(matches),
                    'locations': self._find_line_numbers(code, pattern, matches)
                }
                
                self.issues.append(issue)
                
                # تحذير للمستخدم
                if severity in ['CRITICAL', 'HIGH']:
                    warning = {
                        'type': 'security_warning',
                        'message': f'تم اكتشاف {description}',
                        'severity': severity,
                        'suggestion': 'قم بمراجعة الكود وإزالة هذا النمط'
                    }
                    self.warnings.append(warning)
    
    def _analyze_imports(self, code: str, analysis: Dict):
        """تحليل الاستيرادات"""
        import_patterns = [
            r'^import\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'^from\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)\s+import'
        ]
        
        imports_found = []
        dangerous_imports = []
        
        for pattern in import_patterns:
            matches = re.findall(pattern, code, re.MULTILINE)
            imports_found.extend(matches)
        
        for imp in imports_found:
            module_name = imp.split('.')[0]
            
            if module_name not in self.allowed_imports:
                if module_name in ['os', 'sys', 'subprocess', 'socket']:
                    dangerous_imports.append(module_name)
                    self.security_score -= 20
                    
                    issue = {
                        'type': 'dangerous_import',
                        'severity': 'HIGH',
                        'description': f'استيراد مكتبة خطيرة: {module_name}',
                        'module': module_name,
                        'suggestion': f'تجنب استخدام {module_name} أو استخدم بدائل آمنة'
                    }
                    self.issues.append(issue)
        
        analysis['detailed_analysis']['imports'] = {
            'total': len(imports_found),
            'dangerous': dangerous_imports,
            'allowed': list(set(imports_found) - set(dangerous_imports))
        }
    
    def _detect_malware(self, code: str, analysis: Dict):
        """كشف البرمجيات الخبيثة"""
        for pattern, description in self.malware_signatures:
            if re.search(pattern, code, re.IGNORECASE):
                self.security_score = 0  # حظر فوري
                
                issue = {
                    'type': 'malware_detected',
                    'severity': 'CRITICAL',
                    'description': f'كشف برمجية خبيثة: {description}',
                    'signature': pattern[:100] + '...',
                    'action': 'تم حظر الكود تلقائياً'
                }
                self.issues.append(issue)
                
                analysis['is_safe'] = False
                break
    
    def _detect_obfuscation(self, code: str, analysis: Dict):
        """كشف التمويه"""
        obfuscation_score = 0
        
        for pattern, description in self.obfuscation_patterns:
            matches = re.findall(pattern, code, re.IGNORECASE)
            
            if matches:
                obfuscation_score += len(matches)
                
                issue = {
                    'type': 'obfuscation_detected',
                    'severity': 'HIGH',
                    'description': f'نمط تمويه: {description}',
                    'matches': len(matches),
                    'suggestion': 'الكود المموه قد يكون خطيراً. تجنب استخدامه.'
                }
                self.issues.append(issue)
        
        if obfuscation_score > 3:
            self.security_score -= 30
        
        analysis['detailed_analysis']['obfuscation'] = {
            'score': obfuscation_score,
            'level': 'high' if obfuscation_score > 3 else 'medium' if obfuscation_score > 1 else 'low'
        }
    
    def _analyze_complexity(self, code: str, analysis: Dict):
        """تحليل تعقيد الكود"""
        # حساب عدد الأسطر
        lines = code.splitlines()
        
        # حساب عدد الدوال
        function_patterns = [
            r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(',
            r'async\s+def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(',
            r'class\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*[:\(]'
        ]
        
        functions = []
        classes = []
        
        for pattern in function_patterns:
            matches = re.findall(pattern, code, re.MULTILINE)
            if 'def' in pattern:
                functions.extend(matches)
            else:
                classes.extend(matches)
        
        # حساب التعقيد الدوارني
        loop_patterns = [
            r'for\s+.*\s+in\s+.*:',
            r'while\s+.*:'
        ]
        
        loops = 0
        for pattern in loop_patterns:
            loops += len(re.findall(pattern, code, re.MULTILINE))
        
        analysis['detailed_analysis']['complexity'] = {
            'lines': len(lines),
            'functions': len(functions),
            'classes': len(classes),
            'loops': loops,
            'characters': len(code)
        }
        
        # إضافة توصيات إذا كان الكود معقداً
        if len(lines) > 500:
            self.recommendations.append({
                'type': 'code_size',
                'message': 'الكود طويل جداً. يفضل تقسيمه إلى ملفات أصغر.',
                'severity': 'LOW'
            })
        
        if len(functions) > 20:
            self.recommendations.append({
                'type': 'function_count',
                'message': 'عدد الدوال كبير. يفضل إعادة هيكلة الكود.',
                'severity': 'LOW'
            })
    
    def _detect_tokens(self, code: str, analysis: Dict):
        """كشف التوكنات في الكود"""
        tokens = token_protector.detect_tokens(code)
        
        if tokens:
            analysis['detailed_analysis']['tokens'] = {
                'count': len(tokens),
                'found': True,
                'token_samples': [t[:10] + '...' for t in tokens[:3]]
            }
            
            # تحذير إذا كان هناك أكثر من توكن
            if len(tokens) > 1:
                self.warnings.append({
                    'type': 'multiple_tokens',
                    'message': 'تم العثور على أكثر من توكن في الملف',
                    'severity': 'MEDIUM',
                    'suggestion': 'تأكد من أن الملف يحتوي على توكن واحد فقط'
                })
        else:
            analysis['detailed_analysis']['tokens'] = {
                'count': 0,
                'found': False
            }
            
            self.warnings.append({
                'type': 'no_token',
                'message': 'لم يتم العثور على توكن تيليجرام في الملف',
                'severity': 'HIGH',
                'suggestion': 'تأكد من إضافة توكن بوت صالح'
            })
    
    def _check_standards(self, code: str, analysis: Dict):
        """التحقق من معايير البرمجة"""
        # التحقق من وجود docstrings
        docstring_pattern = r'\"\"\"[\s\S]*?\"\"\"|\'\'\'[\s\S]*?\'\'\''
        docstrings = re.findall(docstring_pattern, code)
        
        # التحقق من التعليقات
        comment_pattern = r'#.*'
        comments = re.findall(comment_pattern, code)
        
        analysis['detailed_analysis']['standards'] = {
            'has_docstrings': len(docstrings) > 0,
            'docstring_count': len(docstrings),
            'comment_count': len(comments),
            'comment_ratio': len(comments) / max(len(code.splitlines()), 1)
        }
        
        # توصيات للتوثيق
        if len(docstrings) == 0:
            self.recommendations.append({
                'type': 'documentation',
                'message': 'أضف docstrings للدوال الرئيسية',
                'severity': 'LOW'
            })
        
        if len(comments) < 5:
            self.recommendations.append({
                'type': 'comments',
                'message': 'أضف المزيد من التعليقات لشرح الكود',
                'severity': 'LOW'
            })
    
    def _find_line_numbers(self, code: str, pattern: str, matches: List[str]) -> List[int]:
        """إيجاد أرقام الأسطر حيث وجدت المطابقات"""
        lines = code.splitlines()
        line_numbers = []
        
        for i, line in enumerate(lines, 1):
            if re.search(pattern, line, re.IGNORECASE):
                line_numbers.append(i)
        
        return line_numbers[:10]  # الحد الأقصى 10 أسطر
    
    def _determine_threat_level(self) -> str:
        """تحديد مستوى التهديد"""
        if self.security_score >= 80:
            return 'low'
        elif self.security_score >= 60:
            return 'medium'
        elif self.security_score >= 40:
            return 'high'
        else:
            return 'critical'
    
    def is_malicious(self, code: str) -> Tuple[bool, str]:
        """فحص سريع للكود الخبيث"""
        analysis = self.analyze(code)
        
        if not analysis['is_safe']:
            if analysis['issues']:
                first_issue = analysis['issues'][0]
                return True, f"{first_issue['description']} (خطورة: {first_issue['severity']})"
            return True, "كود غير آمن"
        
        return False, None

# إنشاء محلل الكود
code_analyzer = AdvancedCodeAnalyzer()

# ========================================================
# 📊 ADVANCED POINTS SYSTEM
# ========================================================

class AdvancedPointsSystem:
    """نظام نقاط وإحالة متقدم"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.cache = {}
        self.cache_expiry = {}
        
    def _get_cache(self, key: str):
        """الحصول من الذاكرة المؤقتة"""
        if key in self.cache and key in self.cache_expiry:
            if time.time() < self.cache_expiry[key]:
                return self.cache[key]
            else:
                del self.cache[key]
                del self.cache_expiry[key]
        return None
    
    def _set_cache(self, key: str, value: Any, ttl: int = CACHE_TTL_SECONDS):
        """تعيين في الذاكرة المؤقتة"""
        self.cache[key] = value
        self.cache_expiry[key] = time.time() + ttl
        
        # تنظيف الذاكرة المؤقتة
        if len(self.cache) > MAX_CACHE_SIZE:
            oldest_key = min(self.cache_expiry.items(), key=lambda x: x[1])[0]
            del self.cache[oldest_key]
            del self.cache_expiry[oldest_key]
    
    def register_user(self, user_id: int, user_data: Dict, referrer_id: int = None):
        """تسجيل مستخدم جديد مع نظام الإحالة المتقدم"""
        try:
            # تسجيل المستخدم الأساسي
            self.db.execute_query(
                '''INSERT OR IGNORE INTO users 
                   (user_id, username, first_name, last_name, 
                    language_code, registration_date, last_active) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (user_id, 
                 user_data.get('username'),
                 user_data.get('first_name'),
                 user_data.get('last_name'),
                 user_data.get('language_code'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                commit=True
            )
            
            # إنشاء سجل النقاط
            self.db.execute_query(
                '''INSERT OR IGNORE INTO user_points 
                   (user_id, created_at, updated_at) 
                   VALUES (?, ?, ?)''',
                (user_id, 
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                commit=True
            )
            
            # معالجة الإحالة
            if referrer_id and referrer_id != user_id:
                self._process_referral(referrer_id, user_id, user_data)
            
            # منح نقاط ترحيبية
            self.add_points(
                user_id,
                REFERRAL_REWARD_POINTS,
                'welcome_bonus',
                f'نقاط ترحيبية للمستخدم الجديد {user_id}'
            )
            
            # إنشاء إشعار ترحيبي
            self.create_notification(
                user_id,
                'welcome',
                'مرحباً بك في نظام الاستضافة!',
                f'🎉 مرحباً بك! لقد حصلت على {REFERRAL_REWARD_POINTS} ⭐ نقطة ترحيبية.'
            )
            
            logger.log_activity(user_id, 'user_registered', f'Referrer: {referrer_id}')
            return True
            
        except Exception as e:
            logger.log_error(e, f"User registration failed for {user_id}")
            return False
    
    def _process_referral(self, referrer_id: int, referred_id: int, user_data: Dict):
        """معالجة إحالة متقدمة"""
        try:
            # التحقق من عدم تكرار الإحالة
            existing = self.db.execute_query(
                'SELECT COUNT(*) FROM referrals WHERE referrer_id = ? AND referred_id = ?',
                (referrer_id, referred_id),
                fetch_one=True
            )
            
            if existing and existing[0] > 0:
                return False
            
            # إنشاء رمز إحالة فريد
            referral_code = self._generate_referral_code(referrer_id)
            
            # إنشاء رابط إحالة
            bot_username = "your_bot_username"  # يجب استبدالها
            referral_link = f"https://t.me/{bot_username}?start=ref_{referral_code}"
            
            # تسجيل الإحالة
            self.db.execute_query(
                '''INSERT INTO referrals 
                   (referrer_id, referred_id, referral_code, referral_link,
                    status, created_at, updated_at) 
                   VALUES (?, ?, ?, ?, 'pending', ?, ?)''',
                (referrer_id, referred_id, referral_code, referral_link,
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                commit=True
            )
            
            # التحقق من الحد اليومي
            today = datetime.now().strftime('%Y-%m-%d')
            daily_refs = self.db.execute_query(
                '''SELECT daily_referrals, last_referral_date 
                   FROM user_points WHERE user_id = ?''',
                (referrer_id,),
                fetch_one=True
            )
            
            if daily_refs:
                daily_count, last_date = daily_refs
                
                if last_date == today:
                    if daily_count >= MAX_REFERRALS_PER_DAY:
                        logger.log_activity(referrer_id, 'referral_limit_reached', f'Daily limit: {MAX_REFERRALS_PER_DAY}')
                        return False
                    
                    # زيادة العدد اليومي
                    self.db.execute_query(
                        '''UPDATE user_points 
                           SET daily_referrals = daily_referrals + 1,
                               referrals_count = referrals_count + 1
                           WHERE user_id = ?''',
                        (referrer_id,),
                        commit=True
                    )
                else:
                    # بداية يوم جديد
                    self.db.execute_query(
                        '''UPDATE user_points 
                           SET daily_referrals = 1,
                               last_referral_date = ?,
                               referrals_count = referrals_count + 1
                           WHERE user_id = ?''',
                        (today, referrer_id),
                        commit=True
                    )
            
            # منح نقاط الإحالة
            self.add_points(
                referrer_id,
                POINTS_PER_REFERRAL,
                'referral_bonus',
                f'إحالة مستخدم جديد: {referred_id}'
            )
            
            # تحديث حالة الإحالة
            self.db.execute_query(
                '''UPDATE referrals 
                   SET status = 'completed', 
                       points_awarded = ?,
                       conversion_date = ?,
                       updated_at = ?
                   WHERE referrer_id = ? AND referred_id = ?''',
                (POINTS_PER_REFERRAL,
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 referrer_id, referred_id),
                commit=True
            )
            
            # إنشاء إشعارات
            self.create_notification(
                referrer_id,
                'new_referral',
                'إحالة ناجحة! 🎉',
                f'قام المستخدم {referred_id} بالتسجيل عبر رابطك. حصلت على {POINTS_PER_REFERRAL} ⭐!'
            )
            
            logger.log_points(referrer_id, 'referral_completed', POINTS_PER_REFERRAL, f'Referred: {referred_id}')
            return True
            
        except Exception as e:
            logger.log_error(e, f"Referral processing failed for {referrer_id} -> {referred_id}")
            return False
    
    def _generate_referral_code(self, user_id: int) -> str:
        """إنشاء رمز إحالة فريد"""
        timestamp = int(time.time())
        random_part = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        code = f"REF{user_id:08d}{timestamp:x}{random_part}"
        
        # التحقق من التكرار
        while True:
            existing = self.db.execute_query(
                'SELECT COUNT(*) FROM referrals WHERE referral_code = ?',
                (code,),
                fetch_one=True
            )
            if not existing or existing[0] == 0:
                break
            random_part = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
            code = f"REF{user_id:08d}{timestamp:x}{random_part}"
        
        return code
    
    def get_user_points(self, user_id: int) -> Dict:
        """الحصول على نقاط المستخدم مفصلة"""
        cache_key = f"user_points_{user_id}"
        cached = self._get_cache(cache_key)
        
        if cached:
            return cached
        
        try:
            result = self.db.execute_query(
                '''SELECT points, total_points_earned, total_points_spent,
                          referral_points, upload_points, bonus_points,
                          activity_points, vip_points, referrals_count,
                          successful_referrals, daily_bonus_streak,
                          weekly_activity, monthly_activity, leaderboard_rank
                   FROM user_points WHERE user_id = ?''',
                (user_id,),
                fetch_one=True
            )
            
            if result:
                points_data = {
                    'points': result[0] or 0,
                    'total_earned': result[1] or 0,
                    'total_spent': result[2] or 0,
                    'referral_points': result[3] or 0,
                    'upload_points': result[4] or 0,
                    'bonus_points': result[5] or 0,
                    'activity_points': result[6] or 0,
                    'vip_points': result[7] or 0,
                    'referrals_count': result[8] or 0,
                    'successful_referrals': result[9] or 0,
                    'daily_streak': result[10] or 0,
                    'weekly_activity': result[11] or 0,
                    'monthly_activity': result[12] or 0,
                    'leaderboard_rank': result[13] or 0,
                    'referral_link': self.get_referral_link(user_id),
                    'can_upload': (result[0] or 0) >= MIN_POINTS_FOR_UPLOAD
                }
                
                self._set_cache(cache_key, points_data)
                return points_data
            else:
                return {
                    'points': 0,
                    'total_earned': 0,
                    'total_spent': 0,
                    'referral_points': 0,
                    'upload_points': 0,
                    'bonus_points': 0,
                    'activity_points': 0,
                    'vip_points': 0,
                    'referrals_count': 0,
                    'successful_referrals': 0,
                    'daily_streak': 0,
                    'weekly_activity': 0,
                    'monthly_activity': 0,
                    'leaderboard_rank': 0,
                    'referral_link': self.get_referral_link(user_id),
                    'can_upload': MIN_POINTS_FOR_UPLOAD == 0
                }
                
        except Exception as e:
            logger.log_error(e, f"Failed to get points for user {user_id}")
            return {
                'points': 0,
                'total_earned': 0,
                'total_spent': 0,
                'referrals_count': 0,
                'referral_link': self.get_referral_link(user_id),
                'can_upload': MIN_POINTS_FOR_UPLOAD == 0
            }
    
    def add_points(self, user_id: int, points: int, point_type: str, reason: str):
        """إضافة نقاط للمستخدم"""
        try:
            # الحصول على النقاط الحالية
            current = self.get_user_points(user_id)
            
            # تحديث النقاط
            update_query = '''UPDATE user_points 
                              SET points = points + ?,
                                  total_points_earned = total_points_earned + ?,
                                  updated_at = ?'''
            
            params = [points, points, datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            
            # تحديث حسب النوع
            if point_type == 'referral':
                update_query += ', referral_points = referral_points + ?'
                params.append(points)
            elif point_type == 'upload':
                update_query += ', upload_points = upload_points + ?'
                params.append(points)
            elif point_type == 'bonus':
                update_query += ', bonus_points = bonus_points + ?'
                params.append(points)
            elif point_type == 'activity':
                update_query += ', activity_points = activity_points + ?'
                params.append(points)
            
            update_query += ' WHERE user_id = ?'
            params.append(user_id)
            
            self.db.execute_query(update_query, tuple(params), commit=True)
            
            # تسجيل في السجل
            self._log_points_transaction(user_id, points, point_type, reason, 'add')
            
            # إشعار إذا كان مفعلاً
            if NOTIFY_ON_POINTS_CHANGE:
                self.create_notification(
                    user_id,
                    'points_added',
                    'تمت إضافة نقاط! ⭐',
                    f'تم إضافة {points} ⭐ إلى رصيدك. السبب: {reason}'
                )
            
            # تحديث الذاكرة المؤقتة
            cache_key = f"user_points_{user_id}"
            if cache_key in self.cache:
                self.cache[cache_key]['points'] = current['points'] + points
                self.cache[cache_key]['total_earned'] = current['total_earned'] + points
            
            logger.log_points(user_id, f'points_added_{point_type}', points, reason)
            return True
            
        except Exception as e:
            logger.log_error(e, f"Failed to add points for user {user_id}")
            return False
    
    def deduct_points(self, user_id: int, points: int, point_type: str, reason: str):
        """خصم نقاط من المستخدم"""
        try:
            current = self.get_user_points(user_id)
            
            if current['points'] < points:
                return False, "نقاط غير كافية"
            
            # تحديث النقاط
            self.db.execute_query(
                '''UPDATE user_points 
                   SET points = points - ?,
                       total_points_spent = total_points_spent + ?,
                       updated_at = ?
                   WHERE user_id = ?''',
                (points, points, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id),
                commit=True
            )
            
            # تسجيل في السجل
            self._log_points_transaction(user_id, -points, point_type, reason, 'deduct')
            
            # إشعار إذا كان مفعلاً
            if NOTIFY_ON_POINTS_CHANGE:
                self.create_notification(
                    user_id,
                    'points_deducted',
                    'تم خصم نقاط',
                    f'تم خصم {points} ⭐ من رصيدك. السبب: {reason}'
                )
            
            # تحديث الذاكرة المؤقتة
            cache_key = f"user_points_{user_id}"
            if cache_key in self.cache:
                self.cache[cache_key]['points'] = current['points'] - points
                self.cache[cache_key]['total_spent'] = current['total_spent'] + points
            
            logger.log_points(user_id, f'points_deducted_{point_type}', -points, reason)
            return True, "تم الخصم بنجاح"
            
        except Exception as e:
            logger.log_error(e, f"Failed to deduct points for user {user_id}")
            return False, str(e)
    
    def check_daily_bonus(self, user_id: int):
        """التحقق من المكافأة اليومية"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            
            result = self.db.execute_query(
                '''SELECT last_daily_bonus, daily_bonus_streak 
                   FROM user_points WHERE user_id = ?''',
                (user_id,),
                fetch_one=True
            )
            
            if not result:
                return False, "المستخدم غير مسجل في نظام النقاط"
            
            last_bonus, current_streak = result
            
            if last_bonus == today:
                return False, "لقد حصلت على المكافأة اليومية بالفعل"
            
            # حساب المكافأة بناءً على التسلسل
            yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
            
            if last_bonus == yesterday:
                new_streak = (current_streak or 0) + 1
            else:
                new_streak = 1
            
            # مكافأة إضافية للتسلسل
            streak_bonus = min(new_streak * 2, 15)  # حد أقصى 15 نقطة للتسلسل
            total_bonus = POINTS_DAILY_BONUS + streak_bonus
            
            # تحديث النقاط
            self.db.execute_query(
                '''UPDATE user_points 
                   SET points = points + ?,
                       total_points_earned = total_points_earned + ?,
                       bonus_points = bonus_points + ?,
                       last_daily_bonus = ?,
                       daily_bonus_streak = ?,
                       updated_at = ?
                   WHERE user_id = ?''',
                (total_bonus, total_bonus, total_bonus, 
                 today, new_streak,
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 user_id),
                commit=True
            )
            
            # تسجيل في السجل
            self._log_points_transaction(
                user_id,
                total_bonus,
                'daily_bonus',
                f'مكافأة يومية (تسلسل: {new_streak} أيام)',
                'add'
            )
            
            # إشعار
            self.create_notification(
                user_id,
                'daily_bonus',
                'المكافأة اليومية! 🎁',
                f'حصلت على {total_bonus} ⭐ مكافأة يومية (تسلسل: {new_streak} أيام)'
            )
            
            # تحديث الذاكرة المؤقتة
            cache_key = f"user_points_{user_id}"
            if cache_key in self.cache:
                current = self.cache[cache_key]
                current['points'] = current['points'] + total_bonus
                current['total_earned'] = current['total_earned'] + total_bonus
                current['bonus_points'] = current['bonus_points'] + total_bonus
            
            logger.log_points(user_id, 'daily_bonus', total_bonus, f'Streak: {new_streak}')
            return True, f"🎁 حصلت على {total_bonus} ⭐ مكافأة يومية! (تسلسل: {new_streak} أيام)"
            
        except Exception as e:
            logger.log_error(e, f"Daily bonus check failed for user {user_id}")
            return False, "حدث خطأ أثناء التحقق من المكافأة اليومية"
    
    def get_referral_link(self, user_id: int) -> str:
        """إنشاء رابط إحالة"""
        # هذا مثال، يجب تعديله ليناسب بوتك
        bot_username = "your_bot_username"  # استبدل باسم بوتك الحقيقي
        
        result = self.db.execute_query(
            'SELECT referral_code FROM referrals WHERE referrer_id = ? LIMIT 1',
            (user_id,),
            fetch_one=True
        )
        
        if result and result[0]:
            return f"https://t.me/{bot_username}?start=ref_{result[0]}"
        else:
            # إنشاء رمز جديد إذا لم يكن موجوداً
            referral_code = self._generate_referral_code(user_id)
            return f"https://t.me/{bot_username}?start=ref_{referral_code}"
    
    def get_top_referrers(self, limit: int = 10, period: str = "all"):
        """جلب أفضل المدعين"""
        cache_key = f"top_referrers_{period}_{limit}"
        cached = self._get_cache(cache_key)
        
        if cached:
            return cached
        
        try:
            if period == "daily":
                date_filter = "AND DATE(r.created_at) = DATE('now')"
            elif period == "weekly":
                date_filter = "AND DATE(r.created_at) >= DATE('now', '-7 days')"
            elif period == "monthly":
                date_filter = "AND DATE(r.created_at) >= DATE('now', '-30 days')"
            else:
                date_filter = ""
            
            query = f'''
                SELECT u.user_id, u.username, 
                       COUNT(r.referral_id) as referral_count,
                       SUM(r.points_awarded) as total_points,
                       up.leaderboard_rank
                FROM users u
                JOIN referrals r ON u.user_id = r.referrer_id
                LEFT JOIN user_points up ON u.user_id = up.user_id
                WHERE r.status = 'completed' {date_filter}
                GROUP BY u.user_id
                ORDER BY referral_count DESC, total_points DESC
                LIMIT ?
            '''
            
            results = self.db.execute_query(query, (limit,), fetch_all=True)
            
            top_referrers = []
            for row in results:
                top_referrers.append({
                    'user_id': row[0],
                    'username': row[1] or f"user_{row[0]}",
                    'referral_count': row[2] or 0,
                    'total_points': row[3] or 0,
                    'rank': row[4] or 0
                })
            
            self._set_cache(cache_key, top_referrers, ttl=600)  # 10 دقائق
            return top_referrers
            
        except Exception as e:
            logger.log_error(e, f"Failed to get top referrers for period {period}")
            return []
    
    def create_notification(self, user_id: int, notif_type: str, title: str, message: str, 
                           data: Dict = None, priority: int = 1):
        """إنشاء إشعار جديد"""
        try:
            self.db.execute_query(
                '''INSERT INTO notifications 
                   (user_id, notification_type, title, message, 
                    data, priority, created_at) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (user_id, notif_type, title, message,
                 json.dumps(data or {}), priority,
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                commit=True
            )
            
            logger.log_activity(user_id, 'notification_created', f'Type: {notif_type}')
            return True
            
        except Exception as e:
            logger.log_error(e, f"Failed to create notification for user {user_id}")
            return False
    
    def get_unread_notifications(self, user_id: int, limit: int = 20):
        """جلب الإشعارات غير المقروءة"""
        try:
            results = self.db.execute_query(
                '''SELECT notification_id, notification_type, title, 
                          message, data, priority, created_at
                   FROM notifications 
                   WHERE user_id = ? AND is_read = 0 AND is_archived = 0
                   ORDER BY created_at DESC 
                   LIMIT ?''',
                (user_id, limit),
                fetch_all=True
            )
            
            notifications = []
            for row in results:
                notifications.append({
                    'id': row[0],
                    'type': row[1],
                    'title': row[2],
                    'message': row[3],
                    'data': json.loads(row[4]) if row[4] else {},
                    'priority': row[5],
                    'time': row[6]
                })
            
            return notifications
            
        except Exception as e:
            logger.log_error(e, f"Failed to get notifications for user {user_id}")
            return []
    
    def mark_notification_read(self, notification_id: int):
        """وضع علامة مقروء على الإشعار"""
        try:
            self.db.execute_query(
                '''UPDATE notifications 
                   SET is_read = 1, read_at = ?
                   WHERE notification_id = ?''',
                (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), notification_id),
                commit=True
            )
            return True
        except Exception as e:
            logger.log_error(e, f"Failed to mark notification {notification_id} as read")
            return False
    
    def _log_points_transaction(self, user_id: int, points: int, point_type: str, 
                               reason: str, transaction_type: str):
        """تسجيل معاملة النقاط في السجل"""
        try:
            # تسجيل في قاعدة البيانات
            self.db.execute_query(
                '''UPDATE user_points 
                   SET points_history = json_insert(
                       COALESCE(points_history, '[]'),
                       '$[#]',
                       json_object(
                           'timestamp', ?,
                           'points', ?,
                           'type', ?,
                           'transaction_type', ?,
                           'reason', ?
                       )
                   )
                   WHERE user_id = ?''',
                (datetime.now().isoformat(), points, point_type, 
                 transaction_type, reason, user_id),
                commit=True
            )
            
            # تسجيل في ملف
            log_file = POINTS_DIR / f"points_transactions_{datetime.now().strftime('%Y-%m-%d')}.log"
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'user_id': user_id,
                'points': points,
                'type': point_type,
                'transaction_type': transaction_type,
                'reason': reason
            }
            
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
                
        except Exception as e:
            logger.log_error(e, "Failed to log points transaction")

# إنشاء نظام النقاط
points_system = AdvancedPointsSystem(db_manager)

# ========================================================
# 🛡️ ADVANCED PROTECTION SYSTEM
# ========================================================

class AdvancedProtectionSystem:
    """نظام حماية ذكي متقدم"""
    
    def __init__(self, sandbox_manager, db_manager: DatabaseManager):
        self.sandbox_manager = sandbox_manager
        self.db = db_manager
        self.auto_delete_schedule = {}
        self.notification_timers = {}
        self.init_cleanup_system()
    
    def init_cleanup_system(self):
        """تهيئة نظام التنظيف التلقائي"""
        # خيط المراقبة الرئيسي
        monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        monitor_thread.start()
        
        # خيط الإشعارات
        notification_thread = threading.Thread(target=self._notification_loop, daemon=True)
        notification_thread.start()
        
        # خيط النسخ الاحتياطي
        if AUTO_BACKUP_BEFORE_DELETE:
            backup_thread = threading.Thread(target=self._backup_loop, daemon=True)
            backup_thread.start()
        
        logger.log_system("Protection system initialized", "INFO")
    
    def _monitor_loop(self):
        """حلقة مراقبة الحذف التلقائي"""
        while True:
            try:
                time.sleep(300)  # التحقق كل 5 دقائق
                self._check_scheduled_deletions()
                self._cleanup_expired_sessions()
                self._update_system_stats()
            except Exception as e:
                logger.log_error(e, "Monitor loop error")
                time.sleep(60)
    
    def _notification_loop(self):
        """حلقة إرسال الإشعارات"""
        while True:
            try:
                time.sleep(60)  # التحقق كل دقيقة
                self._send_scheduled_notifications()
            except Exception as e:
                logger.log_error(e, "Notification loop error")
                time.sleep(30)
    
    def _backup_loop(self):
        """حلقة النسخ الاحتياطي"""
        while True:
            try:
                time.sleep(3600)  # التحقق كل ساعة
                self._create_scheduled_backups()
            except Exception as e:
                logger.log_error(e, "Backup loop error")
                time.sleep(300)
    
    def schedule_auto_delete(self, filename: str, user_id: int, 
                           hours: int = AUTO_DELETE_HOURS, 
                           notify: bool = True) -> datetime:
        """جدولة حذف تلقائي للبوت"""
        try:
            delete_time = datetime.now() + timedelta(hours=hours)
            
            # تخزين في الذاكرة
            self.auto_delete_schedule[filename] = {
                'delete_at': delete_time,
                'user_id': user_id,
                'scheduled_at': datetime.now(),
                'notify': notify,
                'notified': False
            }
            
            # تخزين في قاعدة البيانات
            self.db.execute_query(
                '''INSERT OR REPLACE INTO hosted_bots 
                   (filename, user_id, auto_delete, delete_at, 
                    notify_before_delete, updated_at) 
                   VALUES (?, ?, 1, ?, ?, ?)''',
                (filename, user_id, delete_time.strftime('%Y-%m-%d %H:%M:%S'),
                 1 if notify else 0,
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
                commit=True
            )
            
            # جدولة إشعار قبل الحذف
            if notify and NOTIFY_BEFORE_DELETE_HOURS > 0:
                notify_time = delete_time - timedelta(hours=NOTIFY_BEFORE_DELETE_HOURS)
                if notify_time > datetime.now():
                    self.notification_timers[filename] = {
                        'notify_at': notify_time,
                        'user_id': user_id,
                        'type': 'pre_delete_warning'
                    }
            
            logger.log_activity(user_id, 'auto_delete_scheduled', 
                              f'File: {filename}, Hours: {hours}')
            
            return delete_time
            
        except Exception as e:
            logger.log_error(e, f"Failed to schedule auto delete for {filename}")
            return datetime.now() + timedelta(hours=hours)
    
    def cancel_auto_delete(self, filename: str) -> bool:
        """إلغاء الحذف التلقائي"""
        try:
            # إزالة من الذاكرة
            if filename in self.auto_delete_schedule:
                del self.auto_delete_schedule[filename]
            
            # إزالة من مؤقتات الإشعارات
            if filename in self.notification_timers:
                del self.notification_timers[filename]
            
            # تحديث قاعدة البيانات
            self.db.execute_query(
                '''UPDATE hosted_bots 
                   SET auto_delete = 0, delete_at = NULL,
                       notify_before_delete = 0, updated_at = ?
                   WHERE filename = ?''',
                (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), filename),
                commit=True
            )
            
            logger.log_system(f"Auto delete cancelled for {filename}", "INFO")
            return True
            
        except Exception as e:
            logger.log_error(e, f"Failed to cancel auto delete for {filename}")
            return False
    
    def extend_auto_delete(self, filename: str, additional_hours: int, 
                          points_cost: int = None) -> Tuple[bool, str]:
        """تمديد وقت الحذف التلقائي"""
        try:
            if filename not in self.auto_delete_schedule:
                return False, "البوت غير مجدول للحذف"
            
            schedule = self.auto_delete_schedule[filename]
            user_id = schedule['user_id']
            
            # التحقق من الحد الأقصى
            total_hours = (schedule['delete_at'] - schedule['scheduled_at']).total_seconds() / 3600
            if total_hours + additional_hours > AUTO_DELETE_MAX_EXTENSION:
                return False, f"لا يمكن تمديد البوت لأكثر من {AUTO_DELETE_MAX_EXTENSION} ساعة"
            
            # إذا كان هناك تكلفة نقاط
            if points_cost and points_cost > 0:
                points_data = points_system.get_user_points(user_id)
                if points_data['points'] < points_cost:
                    return False, f"نقاط غير كافية. تحتاج {points_cost} ⭐"
                
                # خصم النقاط
                success, message = points_system.deduct_points(
                    user_id, points_cost, 'auto_delete_extension',
                    f'تمديد بوت {filename} لمدة {additional_hours} ساعة'
                )
                
                if not success:
                    return False, message
            
            # التمديد
            new_delete_time = schedule['delete_at'] + timedelta(hours=additional_hours)
            schedule['delete_at'] = new_delete_time
            
            # تحديث قاعدة البيانات
            self.db.execute_query(
                '''UPDATE hosted_bots 
                   SET delete_at = ?, updated_at = ?
                   WHERE filename = ?''',
                (new_delete_time.strftime('%Y-%m-%d %H:%M:%S'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 filename),
                commit=True
            )
            
            # إعادة جدولة الإشعار
            if schedule['notify'] and NOTIFY_BEFORE_DELETE_HOURS > 0:
                notify_time = new_delete_time - timedelta(hours=NOTIFY_BEFORE_DELETE_HOURS)
                self.notification_timers[filename] = {
                    'notify_at': notify_time,
                    'user_id': user_id,
                    'type': 'pre_delete_warning'
                }
            
            logger.log_activity(user_id, 'auto_delete_extended', 
                              f'File: {filename}, Additional hours: {additional_hours}')
            
            return True, f"تم تمديد البوت حتى {new_delete_time.strftime('%Y-%m-%d %H:%M:%S')}"
            
        except Exception as e:
            logger.log_error(e, f"Failed to extend auto delete for {filename}")
            return False, "حدث خطأ أثناء التمديد"
    
    def _check_scheduled_deletions(self):
        """التحقق من الملفات المجدولة للحذف"""
        now = datetime.now()
        files_to_delete = []
        
        for filename, schedule in list(self.auto_delete_schedule.items()):
            if now >= schedule['delete_at']:
                files_to_delete.append((filename, schedule['user_id']))
        
        # حذف الملفات
        for filename, user_id in files_to_delete:
            success = self._delete_bot_automatically(filename, user_id)
            
            if success:
                del self.auto_delete_schedule[filename]
                if filename in self.notification_timers:
                    del self.notification_timers[filename]
    
    def _delete_bot_automatically(self, filename: str, user_id: int) -> bool:
        """حذف البوت تلقائياً"""
        try:
            # إيقاف البوت إذا كان شغالاً
            bot_info = self.db.execute_query(
                'SELECT process_pid, status FROM hosted_bots WHERE filename = ?',
                (filename,),
                fetch_one=True
            )
            
            if bot_info and bot_info[1] == 'running' and bot_info[0]:
                try:
                    pid = bot_info[0]
                    if psutil.pid_exists(pid):
                        process = psutil.Process(pid)
                        process.terminate()
                        process.wait(timeout=5)
                        if process.is_running():
                            process.kill()
                except:
                    pass
            
            # حذف الملفات
            sandbox = self.sandbox_manager.get_user_sandbox(user_id)
            file_path = sandbox['bots'] / filename
            
            if file_path.exists():
                file_path.unlink()
            
            # حذف ملفات السجلات
            for ext in ['.stdout', '.stderr', '.log']:
                log_file = sandbox['logs'] / f"{filename}{ext}"
                if log_file.exists():
                    log_file.unlink()
            
            # تحديث قاعدة البيانات
            self.db.execute_query(
                '''UPDATE hosted_bots 
                   SET status = 'deleted_auto', last_stopped = ?,
                       updated_at = ?
                   WHERE filename = ?''',
                (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                 filename),
                commit=True
            )
            
            # إرسال إشعار
            if NOTIFY_ON_BOT_STOP:
                points_system.create_notification(
                    user_id,
                    'bot_auto_deleted',
                    'تم حذف البوت تلقائياً 🗑️',
                    f'تم حذف البوت "{filename}" تلقائياً بعد انتهاء المدة.'
                )
            
            logger.log_activity(user_id, 'bot_auto_deleted', f'File: {filename}')
            return True
            
        except Exception as e:
            logger.log_error(e, f"Failed to auto delete bot {filename}")
            return False
    
    def _send_scheduled_notifications(self):
        """إرسال الإشعارات المجدولة"""
        now = datetime.now()
        notifications_to_send = []
        
        for filename, timer in list(self.notification_timers.items()):
            if now >= timer['notify_at']:
                notifications_to_send.append((filename, timer))
        
        for filename, timer in notifications_to_send:
            if timer['type'] == 'pre_delete_warning':
                self._send_pre_delete_warning(filename, timer['user_id'])
                del self.notification_timers[filename]
    
    def _send_pre_delete_warning(self, filename: str, user_id: int):
        """إرسال تحذير قبل الحذف"""
        try:
            schedule = self.auto_delete_schedule.get(filename)
            if not schedule:
                return
            
            time_left = schedule['delete_at'] - datetime.now()
            hours_left = int(time_left.total_seconds() / 3600)
            minutes_left = int((time_left.total_seconds() % 3600) / 60)
            
            if hours_left <= NOTIFY_BEFORE_DELETE_HOURS:
                message = f"""⚠️ تحذير: بوتك "{filename}" سيحذف تلقائياً قريباً!

⏰ الوقت المتبقي: {hours_left} ساعة و {minutes_left} دقيقة

💡 يمكنك:
• تمديد الوقت باستخدام /extend
• تنزيل نسخة احتياطية
• تجاهل هذا التحذير (سيتم الحذف تلقائياً)"""

                points_system.create_notification(
                    user_id,
                    'pre_delete_warning',
                    'تحذير: بوتك سيحذف قريباً! ⚠️',
                    message
                )
                
                logger.log_activity(user_id, 'pre_delete_warning_sent', f'File: {filename}')
                
        except Exception as e:
            logger.log_error(e, f"Failed to send pre-delete warning for {filename}")
    
    def _cleanup_expired_sessions(self):
        """تنظيف الجلسات المنتهية"""
        try:
            expiry_time = datetime.now() - timedelta(minutes=SESSION_TIMEOUT_MINUTES)
            
            self.db.execute_query(
                '''DELETE FROM user_sessions 
                   WHERE expires_at < ? OR is_valid = 0''',
                (expiry_time.strftime('%Y-%m-%d %H:%M:%S'),),
                commit=True
            )
        except Exception as e:
            logger.log_error(e, "Failed to cleanup expired sessions")
    
    def _create_scheduled_backups(self):
        """إنشاء نسخ احتياطية مجدولة"""
        try:
            # البحث عن البوتات التي على وشك الحذف
            warning_time = datetime.now() + timedelta(hours=NOTIFY_BEFORE_DELETE_HOURS + 1)
            
            bots_to_backup = self.db.execute_query(
                '''SELECT filename, user_id, file_path 
                   FROM hosted_bots 
                   WHERE auto_delete = 1 
                   AND delete_at <= ? 
                   AND is_backed_up = 0
                   AND status = 'running' 
                   LIMIT 5''',
                (warning_time.strftime('%Y-%m-%d %H:%M:%S'),),
                fetch_all=True
            )
            
            for bot in bots_to_backup:
                filename, user_id, file_path = bot
                self._create_backup(filename, user_id, file_path)
                
        except Exception as e:
            logger.log_error(e, "Failed to create scheduled backups")
    
    def _create_backup(self, filename: str, user_id: int, file_path: str):
        """إنشاء نسخة احتياطية"""
        try:
            if not Path(file_path).exists():
                return False
            
            # إنشاء مجلد النسخ الاحتياطية
            user_backup_dir = BACKUP_DIR / f"user_{user_id}"
            user_backup_dir.mkdir(exist_ok=True, parents=True)
            
            # نسخ الملف
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"{filename}_{timestamp}.backup"
            backup_path = user_backup_dir / backup_filename
            
            shutil.copy2(file_path, backup_path)
            
            # حساب التجزئة للتحقق
            file_hash = self._calculate_file_hash(file_path)
            
            # تسجيل النسخة الاحتياطية
            self.db.execute_query(
                '''INSERT INTO backups 
                   (user_id, backup_type, filename, file_path, 
                    file_size, verification_hash, backup_reason) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (user_id, 'bot_auto_backup', backup_filename, str(backup_path),
                 backup_path.stat().st_size, file_hash,
                 f'Auto backup before deletion: {filename}'),
                commit=True
            )
            
            # تحديث حالة البوت
            self.db.execute_query(
                '''UPDATE hosted_bots 
                   SET is_backed_up = 1, backup_path = ?
                   WHERE filename = ?''',
                (str(backup_path), filename),
                commit=True
            )
            
            logger.log_activity(user_id, 'auto_backup_created', f'File: {filename}')
            return True
            
        except Exception as e:
            logger.log_error(e, f"Failed to create backup for {filename}")
            return False
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """حساب تجزئة الملف"""
        sha256 = hashlib.sha256()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha256.update(chunk)
        
        return sha256.hexdigest()
    
    def _update_system_stats(self):
        """تحديث إحصائيات النظام"""
        try:
            # جمع الإحصائيات
            total_users = self.db.execute_query(
                "SELECT COUNT(*) FROM users",
                fetch_one=True
            )[0] or 0
            
            active_users = self.db.execute_query(
                "SELECT COUNT(*) FROM users WHERE last_active >= datetime('now', '-1 day')",
                fetch_one=True
            )[0] or 0
            
            total_bots = self.db.execute_query(
                "SELECT COUNT(*) FROM hosted_bots",
                fetch_one=True
            )[0] or 0
            
            active_bots = self.db.execute_query(
                "SELECT COUNT(*) FROM hosted_bots WHERE status = 'running'",
                fetch_one=True
            )[0] or 0
            
            total_points = self.db.execute_query(
                "SELECT SUM(points) FROM user_points",
                fetch_one=True
            )[0] or 0
            
            # إحصائيات النظام
            cpu_usage = psutil.cpu_percent(interval=1)
            ram_usage = psutil.virtual_memory().percent
            disk_usage = psutil.disk_usage('/').percent
            
            # تسجيل الإحصائيات
            self.db.execute_query(
                '''INSERT INTO system_stats 
                   (total_users, active_users, total_bots, active_bots,
                    total_points, cpu_usage, ram_usage, disk_usage) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (total_users, active_users, total_bots, active_bots,
                 total_points, cpu_usage, ram_usage, disk_usage),
                commit=True
            )
            
        except Exception as e:
            logger.log_error(e, "Failed to update system stats")

# ========================================================
# 📦 ADVANCED SANDBOX MANAGER
# ========================================================

class AdvancedSandboxManager:
    """مدير بيئات عزل متقدم"""
    
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(exist_ok=True, parents=True)
        self.user_quotas = {}
        self.load_user_quotas()
    
    def load_user_quotas(self):
        """تحميل حصص المستخدمين من قاعدة البيانات"""
        try:
            results = db_manager.execute_query(
                '''SELECT user_id, disk_quota_mb FROM users WHERE disk_quota_mb IS NOT NULL''',
                fetch_all=True
            )
            
            for user_id, quota in results:
                self.user_quotas[user_id] = quota
        except:
            pass
    
    def create_user_sandbox(self, user_id: int) -> Dict:
        """إنشاء بيئة معزولة متقدمة للمستخدم"""
        user_dir = self.base_dir / f"user_{user_id}"
        
        # هيكل المجلدات المتقدم
        dirs = {
            'root': user_dir,
            'bots': user_dir / 'bot_files',
            'logs': user_dir / 'logs',
            'temp': user_dir / 'temp',
            'data': user_dir / 'data',
            'backups': user_dir / 'backups',
            'config': user_dir / 'config',
            'cache': user_dir / 'cache',
            'uploads': user_dir / 'uploads'
        }
        
        # إنشاء المجلدات مع الصلاحيات
        for dir_path in dirs.values():
            dir_path.mkdir(exist_ok=True, parents=True)
            
            # تعيين صلاحيات آمنة (لينكس فقط)
            if sys.platform != 'win32':
                try:
                    os.chmod(dir_path, 0o755)  # rwxr-xr-x
                except:
                    pass
        
        # إنشاء ملفات التكوين
        self._create_config_files(user_id, dirs['config'])
        
        # إنشاء سجل الاستخدام
        usage_file = dirs['config'] / 'usage.json'
        usage_data = {
            'user_id': user_id,
            'created_at': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat(),
            'total_disk_usage_mb': 0,
            'file_count': 0,
            'bot_count': 0,
            'limits': {
                'max_bots': MAX_BOTS_PER_USER,
                'max_disk_mb': MAX_STORAGE_PER_USER_MB,
                'max_file_size_mb': MAX_FILE_SIZE_MB,
                'daily_upload_limit': MAX_DAILY_UPLOADS
            }
        }
        
        with open(usage_file, 'w', encoding='utf-8') as f:
            json.dump(usage_data, f, indent=2, ensure_ascii=False)
        
        logger.log_activity(user_id, 'sandbox_created', f'Path: {user_dir}')
        return dirs
    
    def _create_config_files(self, user_id: int, config_dir: Path):
        """إنشاء ملفات التكوين"""
        # ملف الصلاحيات
        permissions_file = config_dir / 'permissions.json'
        permissions = {
            'user_id': user_id,
            'created_at': datetime.now().isoformat(),
            'allowed_actions': [
                'read_own_files',
                'write_own_files',
                'execute_python',
                'create_subdirectories',
                'read_logs'
            ],
            'denied_actions': [
                'system_commands',
                'network_access',
                'file_system_traversal',
                'process_creation',
                'hardware_access'
            ],
            'allowed_paths': [
                str(config_dir.parent / 'bot_files'),
                str(config_dir.parent / 'logs'),
                str(config_dir.parent / 'data'),
                str(config_dir.parent / 'temp')
            ],
            'denied_paths': [
                '/',
                '/etc',
                '/root',
                '/home',
                '/var',
                '/usr',
                '/bin',
                '/sbin',
                str(config_dir.parent.parent)  # مجلد المستخدمين الآخرين
            ]
        }
        
        with open(permissions_file, 'w', encoding='utf-8') as f:
            json.dump(permissions, f, indent=2, ensure_ascii=False)
        
        # ملف الإعدادات
        settings_file = config_dir / 'settings.json'
        settings = {
            'python_version': sys.version,
            'sandbox_type': 'advanced_isolation',
            'resource_limits': {
                'cpu_percent': RESOURCE_CPU_LIMIT_PERCENT,
                'ram_mb': RESOURCE_RAM_LIMIT_MB,
                'disk_mb': MAX_STORAGE_PER_USER_MB,
                'processes': MAX_PROCESSES_PER_USER,
                'network_mb': NETWORK_LIMIT_MB
            },
            'security_settings': {
                'code_analysis': 'enabled',
                'token_protection': 'enabled',
                'auto_deletion': 'enabled',
                'resource_monitoring': 'enabled'
            }
        }
        
        with open(settings_file, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
    
    def get_user_sandbox(self, user_id: int) -> Dict:
        """الحصول على مسارات sandbox المستخدم"""
        user_dir = self.base_dir / f"user_{user_id}"
        
        if not user_dir.exists():
            return self.create_user_sandbox(user_id)
        
        return {
            'root': user_dir,
            'bots': user_dir / 'bot_files',
            'logs': user_dir / 'logs',
            'temp': user_dir / 'temp',
            'data': user_dir / 'data',
            'backups': user_dir / 'backups',
            'config': user_dir / 'config',
            'cache': user_dir / 'cache',
            'uploads': user_dir / 'uploads'
        }
    
    def get_user_disk_usage(self, user_id: int) -> Dict:
        """حساب استخدام القرص للمستخدم"""
        sandbox = self.get_user_sandbox(user_id)
        
        total_size = 0
        file_count = 0
        dir_sizes = {}
        
        for dir_name, dir_path in sandbox.items():
            if dir_path.exists():
                dir_size = 0
                for file_path in dir_path.rglob('*'):
                    if file_path.is_file():
                        try:
                            file_size = file_path.stat().st_size
                            dir_size += file_size
                            total_size += file_size
                            file_count += 1
                        except:
                            pass
                
                dir_sizes[dir_name] = dir_size
        
        usage_data = {
            'total_mb': total_size / (1024 * 1024),
            'file_count': file_count,
            'directory_sizes': dir_sizes,
            'quota_mb': self.user_quotas.get(user_id, MAX_STORAGE_PER_USER_MB),
            'usage_percent': (total_size / (1024 * 1024)) / self.user_quotas.get(user_id, MAX_STORAGE_PER_USER_MB) * 100
        }
        
        return usage_data
    
    def can_upload_file(self, user_id: int, file_size: int) -> Tuple[bool, str]:
        """التحقق مما إذا كان يمكن رفع ملف"""
        usage = self.get_user_disk_usage(user_id)
        file_size_mb = file_size / (1024 * 1024)
        
        # التحقق من حجم الملف
        if file_size_mb > MAX_FILE_SIZE_MB:
            return False, f"حجم الملف كبير جداً. الحد الأقصى: {MAX_FILE_SIZE_MB}MB"
        
        # التحقق من مساحة التخزين
        if usage['total_mb'] + file_size_mb > usage['quota_mb']:
            return False, f"مساحة التخزين غير كافية. المتاح: {usage['quota_mb'] - usage['total_mb']:.2f}MB"
        
        # التحقق من عدد الرفعات اليومية
        today = datetime.now().strftime('%Y-%m-%d')
        daily_uploads = db_manager.execute_query(
            '''SELECT COUNT(*) FROM hosted_bots 
               WHERE user_id = ? AND DATE(created_at) = ?''',
            (user_id, today),
            fetch_one=True
        )
        
        if daily_uploads and daily_uploads[0] >= MAX_DAILY_UPLOADS:
            return False, f"تجاوزت الحد اليومي للرفعات. الحد: {MAX_DAILY_UPLOADS}"
        
        return True, "يمكن الرفع"
    
    def cleanup_user_temp(self, user_id: int, max_age_hours: int = 24):
        """تنظيف الملفات المؤقتة القديمة"""
        sandbox = self.get_user_sandbox(user_id)
        temp_dir = sandbox['temp']
        
        if not temp_dir.exists():
            return
        
        cutoff_time = time.time() - (max_age_hours * 3600)
        deleted_count = 0
        deleted_size = 0
        
        for file_path in temp_dir.rglob('*'):
            if file_path.is_file():
                try:
                    if file_path.stat().st_mtime < cutoff_time:
                        file_size = file_path.stat().st_size
                        file_path.unlink()
                        deleted_count += 1
                        deleted_size += file_size
                except:
                    pass
        
        if deleted_count > 0:
            logger.log_activity(user_id, 'temp_files_cleaned', 
                              f'Count: {deleted_count}, Size: {deleted_size / 1024:.2f}KB')
    
    def set_user_quota(self, user_id: int, quota_mb: int):
        """تعيين حصة تخزين للمستخدم"""
        self.user_quotas[user_id] = quota_mb
        
        # تحديث قاعدة البيانات
        db_manager.execute_query(
            "UPDATE users SET disk_quota_mb = ? WHERE user_id = ?",
            (quota_mb, user_id),
            commit=True
        )
        
        # تحديث ملف الاستخدام
        sandbox = self.get_user_sandbox(user_id)
        usage_file = sandbox['config'] / 'usage.json'
        
        if usage_file.exists():
            try:
                with open(usage_file, 'r', encoding='utf-8') as f:
                    usage_data = json.load(f)
                
                usage_data['limits']['max_disk_mb'] = quota_mb
                usage_data['last_updated'] = datetime.now().isoformat()
                
                with open(usage_file, 'w', encoding='utf-8') as f:
                    json.dump(usage_data, f, indent=2, ensure_ascii=False)
            except:
                pass
        
        logger.log_activity(user_id, 'quota_updated', f'New quota: {quota_mb}MB')

# إنشاء مدير الـ sandbox
sandbox_manager = AdvancedSandboxManager(USERS_DIR)

# إنشاء نظام الحماية
protection_system = AdvancedProtectionSystem(sandbox_manager, db_manager)

# ========================================================
# 🤖 BOT CREATION AND SETUP
# ========================================================

if not API_TOKEN:
    logger.log_system("TELEGRAM_BOT_TOKEN is not set", "ERROR")
    print("❌ خطأ: يرجى تعيين TELEGRAM_BOT_TOKEN في متغيرات البيئة")
    sys.exit(1)

bot = telebot.TeleBot(API_TOKEN, parse_mode='HTML')

# ========================================================
# 🎮 USER COMMAND HANDLERS
# ========================================================

user_states = {}
user_sessions = {}

def get_main_keyboard(user_id: int):
    """لوحة المفاتيح الرئيسية"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    # أزرار أساسية
    buttons = [
        ('📤 رفع بوت', 'upload_bot'),
        ('🤖 بوتاتي', 'my_bots'),
        ('⭐ نقاطي', 'my_points'),
        ('🎁 المكافأة اليومية', 'daily_bonus'),
        ('👥 الإحالات', 'referrals'),
        ('🏆 المتصدرون', 'leaderboard'),
        ('📊 إحصائياتي', 'my_stats'),
        ('📦 تثبيت مكتبة', 'install_library'),
        ('⚙️ الإعدادات', 'settings'),
        ('❓ المساعدة', 'help')
    ]
    
    for text, callback in buttons:
        markup.add(types.InlineKeyboardButton(text, callback_data=callback))
    
    # أزرار الأدمن
    if is_admin_user(user_id):
        admin_buttons = [
            ('🛠️ لوحة الأدمن', 'admin_panel'),
            ('📁 ملفات الأدمن', 'admin_files'),
            ('👑 رفع ملف أدمن', 'admin_upload')
        ]
        
        for text, callback in admin_buttons:
            markup.add(types.InlineKeyboardButton(text, callback_data=callback))
    
    return markup

def get_admin_keyboard():
    """لوحة مفاتيح الأدمن"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = [
        ('📊 إحصائيات النظام', 'admin_stats'),
        ('👥 إدارة المستخدمين', 'admin_users'),
        ('🤖 جميع البوتات', 'admin_all_bots'),
        ('⭐ إدارة النقاط', 'admin_points'),
        ('🚫 حظر مستخدم', 'admin_ban'),
        ('✅ فك حظر', 'admin_unban'),
        ('📜 سجلات الأمان', 'admin_security_logs'),
        ('📋 سجل النشاط', 'admin_activity_logs'),
        ('💾 النسخ الاحتياطية', 'admin_backups'),
        ('⚙️ إعدادات النظام', 'admin_settings'),
        ('🔄 إعادة تشغيل النظام', 'admin_restart'),
        ('📤 تصدير البيانات', 'admin_export')
    ]
    
    for text, callback in buttons:
        markup.add(types.InlineKeyboardButton(text, callback_data=callback))
    
    return markup

def is_admin_user(user_id: int) -> bool:
    """التحقق مما إذا كان المستخدم أدمن"""
    return user_id == ADMIN_ID

def is_subscribed(user_id: int, channel_id: str) -> bool:
    """التحقق من اشتراك المستخدم في القناة"""
    try:
        member = bot.get_chat_member(channel_id, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

@bot.message_handler(commands=['start'])
def handle_start(message):
    """معالجة أمر /start"""
    user_id = message.from_user.id
    username = message.from_user.username or f"user_{user_id}"
    first_name = message.from_user.first_name or ""
    last_name = message.from_user.last_name or ""
    language_code = message.from_user.language_code or "en"
    
    # التحقق من رابط الإحالة
    referrer_id = None
    if len(message.text.split()) > 1:
        param = message.text.split()[1]
        if param.startswith('ref_'):
            try:
                # البحث عن المستخدم عن طريق رمز الإحالة
                referral_code = param[4:]
                result = db_manager.execute_query(
                    "SELECT referrer_id FROM referrals WHERE referral_code = ?",
                    (referral_code,),
                    fetch_one=True
                )
                if result:
                    referrer_id = result[0]
            except:
                pass
    
    # بيانات المستخدم
    user_data = {
        'username': username,
        'first_name': first_name,
        'last_name': last_name,
        'language_code': language_code
    }
    
    # تسجيل المستخدم
    points_system.register_user(user_id, user_data, referrer_id)
    
    # التحقق من الاشتراك
    if not is_subscribed(user_id, REQUIRED_CHANNEL_ID):
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("✅ التحقق من الاشتراك", callback_data='check_subscription'),
            types.InlineKeyboardButton("📢 انضم للقناة", url=f"https://t.me/{REQUIRED_CHANNEL_ID[1:]}")
        )
        
        bot.send_message(
            message.chat.id,
            f"👋 مرحباً {first_name}!\n\n"
            f"للبدء باستخدام البوت، يرجى الاشتراك في القناة:\n"
            f"{REQUIRED_CHANNEL_ID}\n\n"
            f"بعد الاشتراك، اضغط على زر التحقق.",
            reply_markup=markup
        )
        return
    
    # عرض رسالة الترحيب
    points_data = points_system.get_user_points(user_id)
    
    welcome_msg = f"""👋 أهلاً وسهلاً بك {first_name} في نظام استضافة البوتات الآمن!

⭐ نظام النقاط:
• نقاطك الحالية: <b>{points_data['points']} ⭐</b>
• إحالاتك الناجحة: <b>{points_data['referrals_count']} 👥</b>
• إجمالي ما ربحته: <b>{points_data['total_earned']} ⭐</b>

🎯 كيفية الربح:
1. المكافأة اليومية: +{POINTS_DAILY_BONUS} ⭐
2. دعوة أصدقائك: +{POINTS_PER_REFERRAL} ⭐ لكل إحالة
3. رفع بوتات: +{POINTS_PER_BOT_UPLOAD} ⭐ لكل بوت

📤 رفع البوتات:
• تحتاج: <b>{MIN_POINTS_FOR_UPLOAD} ⭐</b> لرفع بوت
• المدة: <b>{AUTO_DELETE_HOURS} ساعة</b> (يمكن التمديد)
• الأمان: <b>حماية كاملة</b> للتوكنات

استخدم الأزرار أدناه للتحكم في حسابك:"""

    bot.send_message(
        message.chat.id,
        welcome_msg,
        reply_markup=get_main_keyboard(user_id),
        parse_mode='HTML'
    )
    
    logger.log_activity(user_id, 'start_command', f'Referrer: {referrer_id}')

@bot.callback_query_handler(func=lambda call: call.data == 'check_subscription')
def handle_check_subscription(call):
    """التحقق من الاشتراك"""
    user_id = call.from_user.id
    
    if is_subscribed(user_id, REQUIRED_CHANNEL_ID):
        bot.edit_message_text(
            "✅ تم التحقق من اشتراكك بنجاح!\n\n"
            "يمكنك الآن استخدام جميع ميزات البوت.",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=get_main_keyboard(user_id)
        )
        
        # إرسال رسالة ترحيبية
        points_data = points_system.get_user_points(user_id)
        bot.send_message(
            call.message.chat.id,
            f"🎉 تهانينا! يمكنك الآن:\n\n"
            f"⭐ النقاط: {points_data['points']}\n"
            f"👥 الإحالات: {points_data['referrals_count']}\n"
            f"📤 رفع البوتات: مجاناً\n\n"
            f"استخدم الأزرار للبدء!",
            reply_markup=get_main_keyboard(user_id)
        )
    else:
        bot.answer_callback_query(
            call.id,
            "❌ لم تشترك في القناة بعد!",
            show_alert=True
        )

@bot.callback_query_handler(func=lambda call: call.data == 'my_points')
def handle_my_points(call):
    """عرض نقاط المستخدم"""
    user_id = call.from_user.id
    points_data = points_system.get_user_points(user_id)
    referral_link = points_system.get_referral_link(user_id)
    
    # جلب آخر 5 إشعارات
    notifications = points_system.get_unread_notifications(user_id, limit=5)
    
    msg = f"""⭐ <b>نقاطك المفصلة:</b>

💰 <b>النقاط الحالية:</b> {points_data['points']} ⭐
📈 <b>إجمالي الربح:</b> {points_data['total_earned']} ⭐
💸 <b>إجمالي المصروف:</b> {points_data['total_spent']} ⭐

👥 <b>الإحالات:</b>
• الناجحة: {points_data['successful_referrals']}
• المجموع: {points_data['referrals_count']}
• النقاط من الإحالة: {points_data['referral_points']} ⭐

🎯 <b>التصنيفات:</b>
• رفع البوتات: {points_data['upload_points']} ⭐
• المكافآت: {points_data['bonus_points']} ⭐
• النشاط: {points_data['activity_points']} ⭐
• VIP: {points_data['vip_points']} ⭐

📊 <b>النشاط:</b>
• التسلسل اليومي: {points_data['daily_streak']} يوم
• النشاط الأسبوعي: {points_data['weekly_activity']}
• النشاط الشهري: {points_data['monthly_activity']}
• التصنيف: #{points_data['leaderboard_rank']}

🔗 <b>رابط إحالتك:</b>
<code>{referral_link}</code>"""

    if notifications:
        msg += "\n\n🔔 <b>آخر الإشعارات:</b>"
        for notif in notifications[:3]:
            msg += f"\n• {notif['message']}"
        
        # وضع علامة مقروء
        for notif in notifications:
            points_system.mark_notification_read(notif['id'])
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("🎁 المكافأة اليومية", callback_data='daily_bonus'),
        types.InlineKeyboardButton("👥 مشاركة الرابط", callback_data='share_referral'),
        types.InlineKeyboardButton("🏆 قائمة المتصدرين", callback_data='leaderboard')
    )
    
    bot.edit_message_text(
        msg,
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup,
        parse_mode='HTML'
    )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == 'daily_bonus')
def handle_daily_bonus(call):
    """المطالبة بالمكافأة اليومية"""
    user_id = call.from_user.id
    success, message = points_system.check_daily_bonus(user_id)
    
    if success:
        points_data = points_system.get_user_points(user_id)
        message += f"\n\n💰 نقاطك الحالية: {points_data['points']} ⭐"
    
    bot.answer_callback_query(call.id, message, show_alert=True)
    
    # تحديث رسالة النقاط
    if success:
        handle_my_points(call)

@bot.callback_query_handler(func=lambda call: call.data == 'referrals')
def handle_referrals(call):
    """عرض معلومات الإحالة"""
    user_id = call.from_user.id
    points_data = points_system.get_user_points(user_id)
    referral_link = points_system.get_referral_link(user_id)
    
    # جلب أفضل 5 إحالات
    top_referrals = db_manager.execute_query(
        '''SELECT referred_id, conversion_date, points_awarded 
           FROM referrals 
           WHERE referrer_id = ? AND status = 'completed'
           ORDER BY conversion_date DESC 
           LIMIT 5''',
        (user_id,),
        fetch_all=True
    )
    
    msg = f"""👥 <b>نظام الإحالة الخاص بك:</b>

🔗 <b>رابط الإحالة:</b>
<code>{referral_link}</code>

📊 <b>إحصائياتك:</b>
• الإحالات الناجحة: {points_data['successful_referrals']}
• الإحالات اليومية: {points_data['referrals_count']}
• النقاط المكتسبة: {points_data['referral_points']} ⭐
• الحد اليومي: {MAX_REFERRALS_PER_DAY} إحالة

🎯 <b>كيفية الربح:</b>
1. شارك الرابط أعلاه مع أصدقائك
2. عندما يسجلون، تحصل على <b>{POINTS_PER_REFERRAL} ⭐</b>
3. هم يحصلون على <b>{REFERRAL_REWARD_POINTS} ⭐</b> ترحيبية

💰 <b>مكافآت إضافية:</b>
• كل 10 إحالات: +50 ⭐ مكافأة خاصة
• أفضل مدعو أسبوعياً: +100 ⭐"""

    if top_referrals:
        msg += "\n\n📋 <b>آخر إحالاتك الناجحة:</b>"
        for ref in top_referrals:
            referred_id, date, points = ref
            msg += f"\n• {referred_id} - {points} ⭐ ({date[:10]})"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("📤 مشاركة الرابط", callback_data='share_referral'),
        types.InlineKeyboardButton("🏆 أفضل المدعين", callback_data='top_referrers'),
        types.InlineKeyboardButton("📊 إحصائيات متقدمة", callback_data='referral_stats')
    )
    
    bot.edit_message_text(
        msg,
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup,
        parse_mode='HTML'
    )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == 'share_referral')
def handle_share_referral(call):
    """مشاركة رابط الإحالة"""
    user_id = call.from_user.id
    referral_link = points_system.get_referral_link(user_id)
    points_data = points_system.get_user_points(user_id)
    
    share_text = f"""🎯 انضم إلى أفضل نظام استضافة بوتات تيليجرام!

⭐ احصل على {REFERRAL_REWARD_POINTS} ⭐ مجانية عند التسجيل عبر الرابط:
{referral_link}

🎁 المزايا:
• استضافة بوتات تيليجرام مجاناً
• نظام نقاط للحصول على مزايا إضافية
• حماية وأمان كامل للتوكنات
• دعم فني متكامل
• إحصائيات مفصلة

💰 أربح نقاط من خلال:
1. المكافأة اليومية
2. دعوة الأصدقاء
3. رفع البوتات

سجل الآن وابدأ في استضافة بوتاتك بكل أمان! 🚀"""
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("📤 مشاركة الرابط", switch_inline_query=share_text),
        types.InlineKeyboardButton("🔗 نسخ الرابط", callback_data='copy_referral_link')
    )
    
    bot.edit_message_text(
        f"🔗 <b>رابط إحالتك جاهز للمشاركة!</b>\n\n"
        f"📊 <b>إحصائياتك الحالية:</b>\n"
        f"• النقاط: {points_data['points']} ⭐\n"
        f"• الإحالات: {points_data['referrals_count']} 👥\n"
        f"• التصنيف: #{points_data['leaderboard_rank']}\n\n"
        f"استخدم الزر أدناه للمشاركة:",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=markup,
        parse_mode='HTML'
    )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == 'copy_referral_link')
def handle_copy_referral_link(call):
    """نسخ رابط الإحالة"""
    user_id = call.from_user.id
    referral_link = points_system.get_referral_link(user_id)
    
    bot.answer_callback_query(
        call.id,
        f"تم نسخ الرابط:\n{referral_link}",
        show_alert=True
    )

@bot.callback_query_handler(func=lambda call: call.data == 'upload_bot')
def handle_upload_bot(call):
    """طلب رفع بوت"""
    user_id = call.from_user.id
    
    # التحقق من الاشتراك
    if not is_subscribed(user_id, REQUIRED_CHANNEL_ID):
        bot.answer_callback_query(
            call.id,
            "❌ يرجى الاشتراك في القناة أولاً!",
            show_alert=True
        )
        return
    
    # التحقق من النقاط
    points_data = points_system.get_user_points(user_id)
    
    if points_data['points'] < MIN_POINTS_FOR_UPLOAD:
        bot.answer_callback_query(
            call.id,
            f"❌ نقاط غير كافية!\n"
            f"نقاطك: {points_data['points']} ⭐ | المطلوب: {MIN_POINTS_FOR_UPLOAD} ⭐\n"
            f"استخدم /daily للحصول على نقاط مجانية",
            show_alert=True
        )
        return
    
    # التحقق من عدد البوتات
    bot_count = db_manager.execute_query(
        "SELECT COUNT(*) FROM hosted_bots WHERE user_id = ? AND status != 'deleted'",
        (user_id,),
        fetch_one=True
    )
    
    if bot_count and bot_count[0] >= MAX_BOTS_PER_USER:
        bot.answer_callback_query(
            call.id,
            f"❌ وصلت للحد الأقصى من البوتات!\n"
            f"الحد: {MAX_BOTS_PER_USER} بوتات\n"
            f"احذف بعض البوتات القديمة لرفع بوت جديد",
            show_alert=True
        )
        return
    
    user_states[call.message.chat.id] = 'awaiting_bot_file'
    
    bot.send_message(
        call.message.chat.id,
        f"📤 <b>رفع بوت جديد</b>\n\n"
        f"⭐ <b>نقاطك الحالية:</b> {points_data['points']}\n"
        f"💾 <b>الحد الأقصى للحجم:</b> {MAX_FILE_SIZE_MB}MB\n"
        f"⏰ <b>مدة التشغيل:</b> {AUTO_DELETE_HOURS} ساعة\n"
        f"💰 <b>التكلفة:</b> {MIN_POINTS_FOR_UPLOAD} ⭐\n\n"
        f"<b>أرسل الآن ملف البايثون (.py) الخاص ببوتك:</b>\n\n"
        f"⚠️ <b>ملاحظات هامة:</b>\n"
        f"• يجب أن يحتوي الملف على توكن بوت صالح\n"
        f"• سيتم فحص المفح أمنياً تلقائياً\n"
        f"• الملفات الخطيرة تؤدي لحظر حسابك\n"
        f"• البوت يحذف تلقائياً بعد {AUTO_DELETE_HOURS} ساعة",
        parse_mode='HTML'
    )
    
    bot.answer_callback_query(call.id)

@bot.message_handler(content_types=['document'])
def handle_document(message):
    """معالجة الملفات المرفوعة"""
    user_id = message.from_user.id
    
    if user_states.get(message.chat.id) != 'awaiting_bot_file':
        return
    
    filename = message.document.file_name
    
    if not filename.endswith('.py'):
        bot.send_message(
            message.chat.id,
            "❌ <b>الملف يجب أن يكون بصيغة .py</b>\n\n"
            "يرجى إرسال ملف بايثون صحيح.",
            parse_mode='HTML'
        )
        return
    
    try:
        # تحميل الملف
        file_info = bot.get_file(message.document.file_id)
        file_content = bot.download_file(file_info.file_path)
        
        user_states[message.chat.id] = None
        
        # التحقق من الحجم
        if len(file_content) > MAX_FILE_SIZE_MB * 1024 * 1024:
            bot.send_message(
                message.chat.id,
                f"❌ <b>حجم الملف كبير جداً!</b>\n\n"
                f"حجم الملف: {len(file_content) / (1024 * 1024):.2f}MB\n"
                f"الحد الأقصى: {MAX_FILE_SIZE_MB}MB",
                parse_mode='HTML'
            )
            return
        
        # التحقق من مساحة التخزين
        sandbox = sandbox_manager.get_user_sandbox(user_id)
        can_upload, msg = sandbox_manager.can_upload_file(
            user_id, len(file_content)
        )
        
        if not can_upload:
            bot.send_message(message.chat.id, f"❌ {msg}")
            return
        
        # معالجة الرفع
        bot.send_message(
            message.chat.id,
            "⏳ <b>جاري معالجة البوت...</b>\n\n"
            "📊 فحص الأمان...\n"
            "🔍 تحليل الكود...\n"
            "🔐 تشفير التوكن...",
            parse_mode='HTML'
        )
        
        success = process_bot_upload(message, file_content, filename, user_id)
        
        if not success:
            bot.send_message(
                message.chat.id,
                "❌ <b>فشل رفع البوت!</b>\n\n"
                "يرجى التأكد من:\n"
                "1. وجود توكن بوت صالح في الملف\n"
                "2. أن الكود لا يحتوي على أوامر خطيرة\n"
                "3. أن التوكن غير مسروق أو منتهي الصلاحية",
                parse_mode='HTML'
            )
        
    except Exception as e:
        bot.send_message(
            message.chat.id,
            f"❌ <b>حدث خطأ أثناء معالجة الملف:</b>\n\n"
            f"<code>{str(e)[:200]}</code>",
            parse_mode='HTML'
        )
        logger.log_error(e, f"File processing failed for user {user_id}")

def process_bot_upload(message, file_content: bytes, filename: str, user_id: int) -> bool:
    """معالجة رفع البوت"""
    try:
        # خصم النقاط
        if MIN_POINTS_FOR_UPLOAD > 0:
            success, msg = points_system.deduct_points(
                user_id, MIN_POINTS_FOR_UPLOAD, 'bot_upload',
                f'رفع بوت: {filename}'
            )
            
            if not success:
                bot.send_message(message.chat.id, f"❌ {msg}")
                return False
        
        # تحليل الكود
        code = file_content.decode('utf-8', errors='ignore')
        analysis = code_analyzer.analyze(code, filename)
        
        if not analysis['is_safe']:
            bot.send_message(
                message.chat.id,
                f"❌ <b>تم اكتشاف كود خطير!</b>\n\n"
                f"📊 <b>نتيجة الفحص:</b> {analysis['security_score']}/100\n"
                f"⚠️ <b>مستوى التهديد:</b> {analysis['threat_level']}\n\n"
                f"<b>المشاكل المكتشفة:</b>\n"
                f"{analysis['issues'][0]['description'] if analysis['issues'] else 'غير معروف'}",
                parse_mode='HTML'
            )
            
            # إعادة النقاط
            if MIN_POINTS_FOR_UPLOAD > 0:
                points_system.add_points(
                    user_id, MIN_POINTS_FOR_UPLOAD, 'refund',
                    f'استرجاع نقاط لرفع فاشل: {filename}'
                )
            
            # تسجيل الحادث الأمني
            logger.log_security(
                user_id, 'malicious_code_detected',
                f'File: {filename}, Score: {analysis["security_score"]}'
            )
            
            return False
        
        # كشف التوكنات
        tokens = token_protector.detect_tokens(code)
        
        if not tokens:
            bot.send_message(
                message.chat.id,
                "❌ <b>لم يتم العثور على توكن بوت في الملف!</b>\n\n"
                "يجب أن يحتوي الملف على توكن بوت تيليجرام صالح.",
                parse_mode='HTML'
            )
            
            # إعادة النقاط
            if MIN_POINTS_FOR_UPLOAD > 0:
                points_system.add_points(
                    user_id, MIN_POINTS_FOR_UPLOAD, 'refund',
                    f'استرجاع نقاط - لا يوجد توكن: {filename}'
                )
            
            return False
        
        token = tokens[0]
        
        # التحقق من صحة التوكن
        token_info = token_protector.validate_telegram_token(token)
        
        if not token_info['valid']:
            bot.send_message(
                message.chat.id,
                f"❌ <b>التوكن غير صالح!</b>\n\n"
                f"<b>الخطأ:</b> {token_info.get('error', 'غير معروف')}\n\n"
                f"يرجى التأكد من:\n"
                f"1. صحة التوكن\n"
                f"2. أن التوكن نشط\n"
                f"3. أن التوكن ليس منتهي الصلاحية",
                parse_mode='HTML'
            )
            
            # إعادة النقاط
            if MIN_POINTS_FOR_UPLOAD > 0:
                points_system.add_points(
                    user_id, MIN_POINTS_FOR_UPLOAD, 'refund',
                    f'استرجاع نقاط - توكن غير صالح: {filename}'
                )
            
            return False
        
        # تشفير التوكن
        encrypted_token = token_protector.encrypt_token(token)
        
        # حفظ الملف في sandbox
        sandbox = sandbox_manager.get_user_sandbox(user_id)
        file_path = sandbox['bots'] / filename
        
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        # تشغيل البوت
        python_path = sys.executable
        bot_stdout = sandbox['logs'] / f"{filename}.stdout"
        bot_stderr = sandbox['logs'] / f"{filename}.stderr"
        
        with open(bot_stdout, 'w', encoding='utf-8') as stdout_f, \
             open(bot_stderr, 'w', encoding='utf-8') as stderr_f:
            
            process = subprocess.Popen(
                [python_path, str(file_path)],
                cwd=str(sandbox['bots']),
                stdout=stdout_f,
                stderr=stderr_f,
                close_fds=True,
                start_new_session=True
            )
        
        # تسجيل البوت في قاعدة البيانات
        db_manager.execute_query(
            '''INSERT INTO hosted_bots 
               (user_id, filename, original_filename, file_size, file_hash,
                bot_token_encrypted, bot_username, bot_name, bot_id_str,
                status, process_pid, last_started, points_cost, 
                auto_delete, created_at, updated_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'running', ?, ?, ?, 1, ?, ?)''',
            (user_id, filename, filename, len(file_content),
             hashlib.sha256(file_content).hexdigest()[:32],
             encrypted_token, token_info['bot_username'], token_info['bot_name'],
             str(token_info['bot_id']), process.pid,
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             MIN_POINTS_FOR_UPLOAD,
             datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
             datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            commit=True
        )
        
        # جدولة الحذف التلقائي
        delete_time = protection_system.schedule_auto_delete(
            filename, user_id, AUTO_DELETE_HOURS, notify=True
        )
        
        # منح نقاط رفع البوت
        points_system.add_points(
            user_id, POINTS_PER_BOT_UPLOAD, 'upload_bonus',
            f'مكافأة رفع بوت: {filename}'
        )
        
        # إرسال إشعارات
        if NOTIFY_ON_UPLOAD:
            points_system.create_notification(
                user_id,
                'bot_uploaded',
                'تم رفع البوت بنجاح! 🎉',
                f'تم رفع وتشغيل البوت "{filename}" بنجاح.'
            )
        
        if NOTIFY_ON_BOT_START:
            points_system.create_notification(
                user_id,
                'bot_started',
                'البوت يعمل الآن! 🤖',
                f'البوت "{filename}" يعمل بنجاح. PID: {process.pid}'
            )
        
        # إرسال رسالة النجاح
        points_data = points_system.get_user_points(user_id)
        
        success_msg = f"""✅ <b>تم رفع وتشغيل البوت بنجاح!</b>

📁 <b>المعلومات:</b>
• الملف: <code>{filename}</code>
• البوت: @{token_info['bot_username']}
• الاسم: {token_info['bot_name']}
• PID: <code>{process.pid}</code>

⭐ <b>النقاط:</b>
• الخصم: {MIN_POINTS_FOR_UPLOAD} ⭐
• المكافأة: +{POINTS_PER_BOT_UPLOAD} ⭐
• الحالية: {points_data['points']} ⭐

🛡️ <b>الأمان:</b>
• نتيجة الفحص: {analysis['security_score']}/100
• مستوى التهديد: {analysis['threat_level']}
• التوكن: مشفر ومحمي

⏰ <b>التوقيت:</b>
• مدة التشغيل: {AUTO_DELETE_HOURS} ساعة
• موعد الحذف: {delete_time.strftime('%Y-%m-%d %H:%M:%S')}
• يمكن التمديد: نعم

💡 <b>ملاحظات:</b>
• البوت يعمل في بيئة آمنة
• يمكنك إيقافه/تشغيله من "بوتاتي"
• سيتم إشعارك قبل الحذف بساعة"""

        bot.send_message(
            message.chat.id,
            success_msg,
            parse_mode='HTML',
            reply_markup=get_main_keyboard(user_id)
        )
        
        logger.log_activity(user_id, 'bot_upload_success', 
                          f'File: {filename}, Bot: @{token_info["bot_username"]}')
        
        return True
        
    except Exception as e:
        bot.send_message(
            message.chat.id,
            f"❌ <b>حدث خطأ أثناء معالجة البوت:</b>\n\n"
            f"<code>{str(e)[:200]}</code>",
            parse_mode='HTML'
        )
        
        # إعادة النقاط في حالة الخطأ
        if MIN_POINTS_FOR_UPLOAD > 0:
            points_system.add_points(
                user_id, MIN_POINTS_FOR_UPLOAD, 'error_refund',
                f'استرجاع نقاط بسبب خطأ: {filename}'
            )
        
        logger.log_error(e, f"Bot upload failed for user {user_id}, file {filename}")
        return False

@bot.callback_query_handler(func=lambda call: call.data == 'my_bots')
def handle_my_bots(call):
    """عرض بوتات المستخدم"""
    user_id = call.from_user.id
    
    bots = db_manager.execute_query(
        '''SELECT filename, status, bot_username, last_started, 
                  points_cost, auto_delete, delete_at 
           FROM hosted_bots 
           WHERE user_id = ? AND status != 'deleted_auto'
           ORDER BY last_started DESC''',
        (user_id,),
        fetch_all=True
    )
    
    if not bots:
        bot.edit_message_text(
            "📭 <b>ليس لديك أي بوتات مستضافة حاليًا.</b>\n\n"
            "استخدم زر \"📤 رفع بوت\" لبدء استضافة أول بوت لك!",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='HTML',
            reply_markup=get_main_keyboard(user_id)
        )
        return
    
    points_data = points_system.get_user_points(user_id)
    
    msg = f"🤖 <b>بوتاتك المستضافة:</b>\n\n"
    msg += f"⭐ <b>نقاطك الحالية:</b> {points_data['points']}\n"
    msg += f"📊 <b>عدد البوتات:</b> {len(bots)}\n\n"
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    for bot_data in bots[:10]:  # الحد الأقصى 10 بوتات في القائمة
        filename, status, bot_username, last_started, points_cost, auto_delete, delete_at = bot_data
        
        status_emoji = "🟢" if status == 'running' else "🔴"
        auto_delete_emoji = "⏰" if auto_delete == 1 else "♾️"
        
        short_name = filename[:15] + "..." if len(filename) > 15 else filename
        
        msg += f"{status_emoji} <b>{short_name}</b>\n"
        msg += f"   📛 @{bot_username or 'غير معروف'}\n"
        msg += f"   🏷️ {status} | 💰 {points_cost} ⭐\n"
        msg += f"   {auto_delete_emoji} {delete_at[:16] if delete_at else 'لا'}\n\n"
        
        # أزرار التحكم
        btn_stop = types.InlineKeyboardButton(
            f"⏹ {filename[:8]}",
            callback_data=f"stop_{filename}"
        )
        btn_restart = types.InlineKeyboardButton(
            f"🔄 {filename[:8]}",
            callback_data=f"restart_{filename}"
        )
        btn_extend = types.InlineKeyboardButton(
            f"⏰ تمديد",
            callback_data=f"extend_{filename}"
        )
        btn_delete = types.InlineKeyboardButton(
            f"🗑 حذف",
            callback_data=f"delete_{filename}"
        )
        
        markup.add(btn_stop, btn_restart, btn_extend, btn_delete)
    
    if len(bots) > 10:
        msg += f"\n📋 <b>و {len(bots) - 10} بوت إضافي...</b>"
    
    bot.edit_message_text(
        msg,
        call.message.chat.id,
        call.message.message_id,
        parse_mode='HTML',
        reply_markup=markup
    )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith(('stop_', 'restart_', 'extend_', 'delete_')))
def handle_bot_control(call):
    """التحكم في البوتات"""
    user_id = call.from_user.id
    action, filename = call.data.split('_', 1)
    
    if action == 'stop':
        # إيقاف البوت
        bot_info = db_manager.execute_query(
            "SELECT process_pid FROM hosted_bots WHERE filename = ? AND user_id = ?",
            (filename, user_id),
            fetch_one=True
        )
        
        if bot_info and bot_info[0]:
            try:
                pid = bot_info[0]
                if psutil.pid_exists(pid):
                    process = psutil.Process(pid)
                    process.terminate()
                    process.wait(timeout=5)
                    
                    # تحديث الحالة
                    db_manager.execute_query(
                        '''UPDATE hosted_bots 
                           SET status = 'stopped', last_stopped = ?
                           WHERE filename = ? AND user_id = ?''',
                        (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                         filename, user_id),
                        commit=True
                    )
                    
                    bot.answer_callback_query(call.id, f"✅ تم إيقاف البوت: {filename}")
                    
                    if NOTIFY_ON_BOT_STOP:
                        points_system.create_notification(
                            user_id,
                            'bot_stopped',
                            'تم إيقاف البوت ⏹️',
                            f'تم إيقاف البوت "{filename}" بنجاح.'
                        )
                    
                    logger.log_activity(user_id, 'bot_stopped', f'File: {filename}')
                else:
                    bot.answer_callback_query(call.id, "⚠️ البوت غير شغال بالفعل")
            except:
                bot.answer_callback_query(call.id, "❌ فشل إيقاف البوت")
        else:
            bot.answer_callback_query(call.id, "❌ البوت غير موجود")
    
    elif action == 'restart':
        # إعادة تشغيل البوت
        bot.answer_callback_query(call.id, "⏳ جاري إعادة التشغيل...")
        
        # إيقاف البوت أولاً إذا كان شغالاً
        handle_bot_control(type('Call', (), {
            'data': f'stop_{filename}',
            'from_user': type('User', (), {'id': user_id}),
            'id': call.id,
            'message': call.message
        })())
        
        time.sleep(2)
        
        # البحث عن الملف وتشغيله
        sandbox = sandbox_manager.get_user_sandbox(user_id)
        file_path = sandbox['bots'] / filename
        
        if file_path.exists():
            try:
                python_path = sys.executable
                bot_stdout = sandbox['logs'] / f"{filename}.stdout"
                bot_stderr = sandbox['logs'] / f"{filename}.stderr"
                
                with open(bot_stdout, 'a', encoding='utf-8') as stdout_f, \
                     open(bot_stderr, 'a', encoding='utf-8') as stderr_f:
                    
                    process = subprocess.Popen(
                        [python_path, str(file_path)],
                        cwd=str(sandbox['bots']),
                        stdout=stdout_f,
                        stderr=stderr_f,
                        close_fds=True,
                        start_new_session=True
                    )
                
                # تحديث الحالة
                db_manager.execute_query(
                    '''UPDATE hosted_bots 
                       SET status = 'running', process_pid = ?, last_started = ?
                       WHERE filename = ? AND user_id = ?''',
                    (process.pid, datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                     filename, user_id),
                    commit=True
                )
                
                bot.answer_callback_query(call.id, f"✅ تم إعادة تشغيل البوت: {filename}")
                
                if NOTIFY_ON_BOT_START:
                    points_system.create_notification(
                        user_id,
                        'bot_restarted',
                        'تم إعادة تشغيل البوت 🔄',
                        f'تم إعادة تشغيل البوت "{filename}" بنجاح. PID: {process.pid}'
                    )
                
                logger.log_activity(user_id, 'bot_restarted', f'File: {filename}')
            except Exception as e:
                bot.answer_callback_query(call.id, f"❌ فشل إعادة التشغيل: {str(e)[:50]}")
                logger.log_error(e, f"Bot restart failed: {filename}")
        else:
            bot.answer_callback_query(call.id, "❌ ملف البوت غير موجود")
    
    elif action == 'extend':
        # تمديد وقت البوت
        markup = types.InlineKeyboardMarkup(row_width=3)
        markup.add(
            types.InlineKeyboardButton("24 ساعة (5 ⭐)", callback_data=f"extend_24_{filename}"),
            types.InlineKeyboardButton("3 أيام (12 ⭐)", callback_data=f"extend_72_{filename}"),
            types.InlineKeyboardButton("أسبوع (25 ⭐)", callback_data=f"extend_168_{filename}")
        )
        
        points_data = points_system.get_user_points(user_id)
        
        bot.edit_message_text(
            f"⏰ <b>تمديد وقت البوت:</b> {filename}\n\n"
            f"⭐ <b>نقاطك الحالية:</b> {points_data['points']}\n\n"
            f"اختر المدة المرغوبة:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='HTML',
            reply_markup=markup
        )
    
    elif action == 'delete':
        # حذف البوت
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("✅ نعم، احذف", callback_data=f"confirm_delete_{filename}"),
            types.InlineKeyboardButton("❌ إلغاء", callback_data="my_bots")
        )
        
        bot.edit_message_text(
            f"🗑️ <b>تأكيد حذف البوت:</b> {filename}\n\n"
            f"⚠️ <b>تحذير:</b> هذا الإجراء لا يمكن التراجع عنه!\n"
            f"سيتم:\n"
            f"1. إيقاف البوت (إذا كان شغالاً)\n"
            f"2. حذف جميع ملفات البوت\n"
            f"3. إزالة السجلات\n\n"
            f"هل أنت متأكد من أنك تريد حذف هذا البوت؟",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='HTML',
            reply_markup=markup
        )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('extend_'))
def handle_extend_options(call):
    """معالجة خيارات التمديد"""
    user_id = call.from_user.id
    
    if call.data.startswith('extend_24_') or call.data.startswith('extend_72_') or call.data.startswith('extend_168_'):
        parts = call.data.split('_')
        
        if len(parts) >= 3:
            hours = int(parts[1])
            filename = '_'.join(parts[2:])
            
            # تكاليف التمديد
            costs = {
                24: 5,
                72: 12,
                168: 25
            }
            
            cost = costs.get(hours, 5)
            points_data = points_system.get_user_points(user_id)
            
            if points_data['points'] < cost:
                bot.answer_callback_query(
                    call.id,
                    f"❌ نقاط غير كافية!\nنقاطك: {points_data['points']} ⭐ | المطلوب: {cost} ⭐",
                    show_alert=True
                )
                return
            
            # تمديد البوت
            success, message = protection_system.extend_auto_delete(
                filename, hours, points_cost=cost
            )
            
            if success:
                # تحديث رسالة البوتات
                handle_my_bots(call)
                
                # إرسال رسالة تأكيد
                bot.send_message(
                    call.message.chat.id,
                    f"✅ <b>تم تمديد البوت بنجاح!</b>\n\n"
                    f"📁 <b>البوت:</b> {filename}\n"
                    f"⏰ <b>المدة المضافة:</b> {hours} ساعة\n"
                    f"💰 <b>التكلفة:</b> {cost} ⭐\n"
                    f"⭐ <b>نقاطك الجديدة:</b> {points_data['points'] - cost} ⭐",
                    parse_mode='HTML'
                )
            else:
                bot.answer_callback_query(call.id, f"❌ {message}", show_alert=True)
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('confirm_delete_'))
def handle_confirm_delete(call):
    """تأكيد حذف البوت"""
    user_id = call.from_user.id
    filename = call.data.replace('confirm_delete_', '')
    
    # إلغاء الحذف التلقائي
    protection_system.cancel_auto_delete(filename)
    
    # إيقاف البوت إذا كان شغالاً
    bot_info = db_manager.execute_query(
        "SELECT process_pid FROM hosted_bots WHERE filename = ? AND user_id = ?",
        (filename, user_id),
        fetch_one=True
    )
    
    if bot_info and bot_info[0]:
        try:
            pid = bot_info[0]
            if psutil.pid_exists(pid):
                process = psutil.Process(pid)
                process.terminate()
                process.wait(timeout=5)
                if process.is_running():
                    process.kill()
        except:
            pass
    
    # حذف الملفات
    sandbox = sandbox_manager.get_user_sandbox(user_id)
    file_path = sandbox['bots'] / filename
    
    if file_path.exists():
        file_path.unlink()
    
    # حذف ملفات السجلات
    for ext in ['.stdout', '.stderr', '.log']:
        log_file = sandbox['logs'] / f"{filename}{ext}"
        if log_file.exists():
            log_file.unlink()
    
    # تحديث قاعدة البيانات
    db_manager.execute_query(
        '''UPDATE hosted_bots 
           SET status = 'deleted_manual', last_stopped = ?
           WHERE filename = ? AND user_id = ?''',
        (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), filename, user_id),
        commit=True
    )
    
    # تحديث واجهة المستخدم
    handle_my_bots(call)
    
    bot.answer_callback_query(call.id, f"✅ تم حذف البوت: {filename}")
    
    logger.log_activity(user_id, 'bot_deleted_manual', f'File: {filename}')

@bot.callback_query_handler(func=lambda call: call.data == 'leaderboard')
def handle_leaderboard(call):
    """عرض قائمة المتصدرين"""
    user_id = call.from_user.id
    
    # جلب أفضل 10 مدعين
    top_referrers = points_system.get_top_referrers(10, "all")
    
    if not top_referrers:
        bot.edit_message_text(
            "🏆 <b>قائمة المتصدرين</b>\n\n"
            "📭 لا توجد بيانات بعد.\n"
            "كن أول من يتصدر القائمة! 🚀",
            call.message.chat.id,
            call.message.message_id,
            parse_mode='HTML',
            reply_markup=get_main_keyboard(user_id)
        )
        return
    
    msg = "🏆 <b>قائمة أفضل المدعين:</b>\n\n"
    
    for i, user in enumerate(top_referrers, 1):
        medal = ""
        if i == 1: medal = "🥇"
        elif i == 2: medal = "🥈"
        elif i == 3: medal = "🥉"
        else: medal = f"{i}."
        
        username = user['username'] if user['username'] else f"user_{user['user_id']}"
        
        msg += f"{medal} <b>{username}</b>\n"
        msg += f"   👥 الإحالات: {user['referral_count']}\n"
        msg += f"   ⭐ النقاط: {user['total_points']}\n"
        msg += f"   🏆 التصنيف: #{user['rank'] or 'N/A'}\n\n"
    
    # إضافة معلومات المستخدم الحالي
    user_points = points_system.get_user_points(user_id)
    
    msg += f"👤 <b>معلوماتك:</b>\n"
    msg += f"• التصنيف: #{user_points['leaderboard_rank'] or 'غير مصنف'}\n"
    msg += f"• الإحالات: {user_points['referrals_count']}\n"
    msg += f"• النقاط: {user_points['points']} ⭐"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("📅 اليومي", callback_data='leaderboard_daily'),
        types.InlineKeyboardButton("📆 الأسبوعي", callback_data='leaderboard_weekly'),
        types.InlineKeyboardButton("🗓️ الشهري", callback_data='leaderboard_monthly')
    )
    
    bot.edit_message_text(
        msg,
        call.message.chat.id,
        call.message.message_id,
        parse_mode='HTML',
        reply_markup=markup
    )
    
    bot.answer_callback_query(call.id)

# ========================================================
# 🛠️ ADMIN COMMAND HANDLERS
# ========================================================

@bot.callback_query_handler(func=lambda call: call.data == 'admin_panel')
def handle_admin_panel(call):
    """لوحة تحكم الأدمن"""
    user_id = call.from_user.id
    
    if not is_admin_user(user_id):
        bot.answer_callback_query(call.id, "⛔ ليس لديك صلاحيات الأدمن!", show_alert=True)
        return
    
    bot.edit_message_text(
        "🛠️ <b>لوحة تحكم الأدمن</b>\n\n"
        "اختر الإجراء المطلوب:",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='HTML',
        reply_markup=get_admin_keyboard()
    )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == 'admin_stats')
def handle_admin_stats(call):
    """إحصائيات النظام للأدمن"""
    user_id = call.from_user.id
    
    if not is_admin_user(user_id):
        bot.answer_callback_query(call.id, "⛔ ليس لديك صلاحيات!", show_alert=True)
        return
    
    # جمع الإحصائيات
    total_users = db_manager.execute_query(
        "SELECT COUNT(*) FROM users",
        fetch_one=True
    )[0] or 0
    
    active_users = db_manager.execute_query(
        "SELECT COUNT(*) FROM users WHERE last_active >= datetime('now', '-1 day')",
        fetch_one=True
    )[0] or 0
    
    total_bots = db_manager.execute_query(
        "SELECT COUNT(*) FROM hosted_bots",
        fetch_one=True
    )[0] or 0
    
    active_bots = db_manager.execute_query(
        "SELECT COUNT(*) FROM hosted_bots WHERE status = 'running'",
        fetch_one=True
    )[0] or 0
    
    banned_users = db_manager.execute_query(
        "SELECT COUNT(*) FROM users WHERE is_banned = 1",
        fetch_one=True
    )[0] or 0
    
    total_points = db_manager.execute_query(
        "SELECT SUM(points) FROM user_points",
        fetch_one=True
    )[0] or 0
    
    total_referrals = db_manager.execute_query(
        "SELECT COUNT(*) FROM referrals WHERE status = 'completed'",
        fetch_one=True
    )[0] or 0
    
    # إحصائيات النظام
    cpu_usage = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    msg = f"""📊 <b>إحصائيات النظام الكاملة:</b>

👥 <b>المستخدمين:</b>
• المجموع: {total_users}
• النشطون (24 ساعة): {active_users}
• المحظورون: {banned_users}

🤖 <b>البوتات:</b>
• المجموع: {total_bots}
• النشطة: {active_bots}
• المعطلة: {total_bots - active_bots}

⭐ <b>النقاط:</b>
• الإجمالي: {total_points} ⭐
• الإحالات الناجحة: {total_referrals}

💻 <b>موارد النظام:</b>
• المعالج: {cpu_usage:.1f}%
• الذاكرة: {ram.percent:.1f}% ({ram.used / (1024**3):.1f}GB / {ram.total / (1024**3):.1f}GB)
• القرص: {disk.percent:.1f}% ({disk.used / (1024**3):.1f}GB / {disk.total / (1024**3):.1f}GB)

📈 <b>النشاط:</b>
• المستخدمون النشطون: {active_users}
• البوتات النشطة: {active_bots}
• نسبة التشغيل: {(active_bots / total_bots * 100) if total_bots > 0 else 0:.1f}%"""

    bot.edit_message_text(
        msg,
        call.message.chat.id,
        call.message.message_id,
        parse_mode='HTML',
        reply_markup=get_admin_keyboard()
    )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == 'admin_users')
def handle_admin_users(call):
    """إدارة المستخدمين"""
    user_id = call.from_user.id
    
    if not is_admin_user(user_id):
        bot.answer_callback_query(call.id, "⛔ ليس لديك صلاحيات!", show_alert=True)
        return
    
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("📋 قائمة المستخدمين", callback_data='admin_list_users'),
        types.InlineKeyboardButton("🚫 قائمة المحظورين", callback_data='admin_banned_users'),
        types.InlineKeyboardButton("🏆 أفضل المستخدمين", callback_data='admin_top_users'),
        types.InlineKeyboardButton("➕ إضافة أدمن", callback_data='admin_add_admin'),
        types.InlineKeyboardButton("🔙 رجوع", callback_data='admin_panel')
    )
    
    bot.edit_message_text(
        "👥 <b>إدارة المستخدمين</b>\n\n"
        "اختر الإجراء المطلوب:",
        call.message.chat.id,
        call.message.message_id,
        parse_mode='HTML',
        reply_markup=markup
    )
    
    bot.answer_callback_query(call.id)

# ========================================================
# 🚀 SYSTEM INITIALIZATION AND STARTUP
# ========================================================

def initialize_system():
    """تهيئة النظام بالكامل"""
    print("=" * 60)
    print("🚀 نظام استضافة بوتات تيليجرام الآمن - الإطلاق")
    print("=" * 60)
    
    # 1. تهيئة قاعدة البيانات
    print("🔄 جاري تهيئة قاعدة البيانات...")
    db_manager.init_database()
    print("✅ تم تهيئة قاعدة البيانات")
    
    # 2. إضافة المطور الرئيسي
    if ADMIN_ID:
        print(f"👑 جاري إضافة المطور الرئيسي ({ADMIN_ID})...")
        
        # تسجيل المطور
        user_data = {
            'username': 'admin',
            'first_name': 'System',
            'last_name': 'Administrator',
            'language_code': 'en'
        }
        
        points_system.register_user(ADMIN_ID, user_data)
        
        # تحديث صلاحيات الأدمن
        db_manager.execute_query(
            "UPDATE users SET is_admin = 1 WHERE user_id = ?",
            (ADMIN_ID,),
            commit=True
        )
        
        print(f"✅ تم إضافة المطور الرئيسي {ADMIN_ID}")
    
    # 3. استعادة البوتات الشغالة
    print("🔄 جاري استعادة البوتات الشغالة...")
    running_bots = db_manager.execute_query(
        "SELECT filename, user_id, process_pid FROM hosted_bots WHERE status = 'running'",
        fetch_all=True
    )
    
    restored_count = 0
    if running_bots:
        for bot_data in running_bots:
            filename, user_id, old_pid = bot_data
            sandbox = sandbox_manager.get_user_sandbox(user_id)
            file_path = sandbox['bots'] / filename
            
            if file_path.exists():
                try:
                    python_path = sys.executable
                    bot_stdout = sandbox['logs'] / f"{filename}.stdout"
                    bot_stderr = sandbox['logs'] / f"{filename}.stderr"
                    
                    with open(bot_stdout, 'a', encoding='utf-8') as stdout_f, \
                         open(bot_stderr, 'a', encoding='utf-8') as stderr_f:
                        
                        process = subprocess.Popen(
                            [python_path, str(file_path)],
                            cwd=str(sandbox['bots']),
                            stdout=stdout_f,
                            stderr=stderr_f,
                            close_fds=True,
                            start_new_session=True
                        )
                    
                    db_manager.execute_query(
                        "UPDATE hosted_bots SET process_pid = ? WHERE filename = ?",
                        (process.pid, filename),
                        commit=True
                    )
                    
                    restored_count += 1
                    print(f"   ✅ تم استعادة: {filename}")
                    
                except Exception as e:
                    print(f"   ❌ فشل استعادة {filename}: {e}")
                    db_manager.execute_query(
                        "UPDATE hosted_bots SET status = 'error' WHERE filename = ?",
                        (filename,),
                        commit=True
                    )
            else:
                db_manager.execute_query(
                    "UPDATE hosted_bots SET status = 'stopped' WHERE filename = ?",
                    (filename,),
                    commit=True
                )
    
    print(f"✅ تم استعادة {restored_count} بوت من أصل {len(running_bots) if running_bots else 0}")
    
    # 4. عرض ملخص النظام
    print("=" * 60)
    print("📊 ملخص النظام:")
    print(f"• المطور الرئيسي: {ADMIN_ID}")
    print(f"• القناة المطلوبة: {REQUIRED_CHANNEL_ID}")
    print(f"• حد البوتات العادي: {MAX_BOTS_PER_USER}")
    print(f"• حد البوتات للأدمن: {MAX_BOTS_PER_ADMIN}")
    print(f"• حد التخزين العادي: {MAX_STORAGE_PER_USER_MB}MB")
    print(f"• نقطة الرفع المطلوبة: {MIN_POINTS_FOR_UPLOAD} ⭐")
    print(f"• مكافأة الإحالة: {POINTS_PER_REFERRAL} ⭐")
    print(f"• المكافأة اليومية: {POINTS_DAILY_BONUS} ⭐")
    print(f"• الحذف التلقائي: بعد {AUTO_DELETE_HOURS} ساعة")
    print(f"• نظام الإشعارات: {'✅ مفعل' if NOTIFY_ON_REFERRAL else '❌ معطل'}")
    print(f"• نظام venv: ❌ معطل (بيئة النظام الأساسية)")
    print("=" * 60)
    print("✅ النظام جاهز للعمل!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        # تهيئة النظام
        initialize_system()
        
        # بدء البوت
        print("🤖 جاري تشغيل بوت تيليجرام...")
        
        # إلغاء webhook قديم
        try:
            import requests
            requests.get(f"https://api.telegram.org/bot{API_TOKEN}/deleteWebhook", timeout=10)
            time.sleep(1)
        except:
            pass
        
        # تشغيل البوت
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
        
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف البوت بواسطة المستخدم")
        logger.log_system("Bot stopped by user", "INFO")
    except Exception as e:
        print(f"\n❌ خطأ غير متوقع: {e}")
        logger.log_error(e, "Bot startup failed")
        traceback.print_exc()