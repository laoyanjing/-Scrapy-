"""
广东政府采购信息智能分析平台 - Django配置文件
作者：劳晏靖 (2420601305)
"""

import os
from pathlib import Path
from datetime import timedelta


# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 安全密钥（生产环境请使用环境变量）
SECRET_KEY = 'django-insecure-gov-procurement-platform-2025-change-in-production'

# 调试模式（生产环境设为False）
DEBUG = True
ALLOWED_HOSTS = ['*']

# =====================================================
# 应用配置
# =====================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # 第三方应用
    'rest_framework',
    'corsheaders',
    'django_filters',
    'drf_yasg',
    
    # 项目应用
    'apps.announcements',
    'apps.users',
    'apps.crawler',
    #'apps.alerts',
    #'apps.statistics',
]

# 自定义用户模型
AUTH_USER_MODEL = 'users.User'  # ← 添加这一行

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    #'django.middleware.csrf.CsrfViewMiddleware',  # 注释掉这行
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# =====================================================
# 数据库配置
# =====================================================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'gov_procurement',
        'USER': 'root',  # 修改为你的MySQL用户名
        'PASSWORD': '123456',  # 修改为你的MySQL密码
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# =====================================================
# Redis缓存配置
# =====================================================
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
        "KEY_PREFIX": "gov_procurement",
        "TIMEOUT": 300,  # 默认缓存5分钟
    }
}

# =====================================================
# Celery异步任务配置
# =====================================================
CELERY_BROKER_URL = 'redis://127.0.0.1:6379/0'
CELERY_RESULT_BACKEND = 'redis://127.0.0.1:6379/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Asia/Shanghai'
CELERY_ENABLE_UTC = False

# Celery定时任务
CELERY_BEAT_SCHEDULE = {
    # 每天凌晨2点自动爬取
    'auto-crawl-daily': {
        'task': 'apps.crawler.tasks.crawl_all_sources',
        'schedule': timedelta(hours=24),
    },
    # 每小时更新统计数据
    'update-statistics-hourly': {
        'task': 'apps.statistics.tasks.update_daily_statistics',
        'schedule': timedelta(hours=1),
    },
}

# =====================================================
# 密码验证
# =====================================================
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 6,}
    },
]

# =====================================================
# 国际化配置
# =====================================================
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = False  # 使用本地时间

# =====================================================
# 静态文件配置
# =====================================================
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# =====================================================
# Django REST Framework配置
# =====================================================
REST_FRAMEWORK = {
    # 分页配置
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    
    # 认证配置
    'DEFAULT_AUTHENTICATION_CLASSES': [
    'rest_framework.authentication.SessionAuthentication',
    'rest_framework.authentication.BasicAuthentication',
    ],
    
    # 权限配置
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # 开发阶段允许所有请求
    ],
    
    # 过滤器
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    
    # 异常处理
    'EXCEPTION_HANDLER': 'utils.exception_handler.custom_exception_handler',
    
    # 日期时间格式
    'DATETIME_FORMAT': '%Y-%m-%d %H:%M:%S',
    'DATE_FORMAT': '%Y-%m-%d',
}

# =====================================================
# CORS跨域配置
# =====================================================
CORS_ALLOW_ALL_ORIGINS = True  # 开发阶段允许所有来源
CORS_ALLOW_CREDENTIALS = True

# 生产环境使用白名单
# CORS_ALLOWED_ORIGINS = [
#     "http://localhost:3000",
#     "http://127.0.0.1:3000",
# ]
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
]
CSRF_COOKIE_HTTPONLY = False
CSRF_USE_SESSIONS = False
CSRF_COOKIE_SAMESITE = 'Lax'
# =====================================================
# 日志配置
# =====================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '[{levelname}] {asctime} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}

# 确保logs目录存在
os.makedirs(BASE_DIR / 'logs', exist_ok=True)

# =====================================================
# 智谱AI配置
# =====================================================
ZHIPU_API_KEY = "11f0ff10fd44425a8815459f966ce68a.8EbTAVnrWyCF1Mle"  # 请替换为实际的API Key
ZHIPU_MODEL = "glm-4-flash"  # 使用免费的Flash模型

# =====================================================
# 爬虫配置
# =====================================================
CRAWLER_CONFIG = {
    # 目标网站列表
    'SOURCES': [
        {
            'name': '广东省政府采购网',
            'url': 'http://www.gdgpo.gov.cn',
            'spider': 'gdgpo_spider',
        },
        # 可以添加更多数据源
    ],
    
    # 反爬虫配置
    'USER_AGENTS': [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    ],
    
    # 请求延迟（秒）
    'DOWNLOAD_DELAY': 3,
    
    # 并发请求数
    'CONCURRENT_REQUESTS': 8,
}

# =====================================================
# 业务配置
# =====================================================
# LLM解析批次大小
LLM_BATCH_SIZE = 10

# 公告保留天数（超过会被软删除）
ANNOUNCEMENT_RETENTION_DAYS = 365

# 预警检查频率（分钟）
ALERT_CHECK_INTERVAL = 60


CSRF_COOKIE_SAMESITE = None
CSRF_COOKIE_SECURE = False
SESSION_COOKIE_SAMESITE = None
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_HTTPONLY = False