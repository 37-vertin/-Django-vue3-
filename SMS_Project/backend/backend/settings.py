import os
from dotenv import load_dotenv

# 加载 .env 文件（存储敏感信息，避免硬编码）
load_dotenv()

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 密钥（从环境变量读取）
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')

# 【修复点1】Session Cookie 配置 - 支持跨域和非 HTTPS
SESSION_COOKIE_SAMESITE = 'Lax'  # 改为 'Lax'，允许跨站请求发送 Cookie
SESSION_COOKIE_SECURE = False  # HTTP 环境下必须为 False
SESSION_COOKIE_HTTPONLY = False  # 允许 JavaScript 访问（前端需要读取）
SESSION_COOKIE_AGE = 3600  # Session 过期时间（秒）
SESSION_COOKIE_NAME = 'sessionid'

# 【修复点2】CSRF 配置
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_HTTPONLY = False
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:8000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:8000",
    "http://192.168.85.27:5173",
    "http://192.168.85.27:8000",
    "http://192.168.85.172:5173",
    "http://192.168.85.172:8000",
    "http://192.168.85.172:8080",
]

# 调试模式
DEBUG = False

ALLOWED_HOSTS = ['*']
# settings.py
SESSION_COOKIE_SECURE = False  # 确保在 HTTP 环境下是 False
CSRF_COOKIE_SECURE = False     # 确保在 HTTP 环境下是 False
# 注册应用
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # 第三方应用
    'rest_framework',
    'rest_framework.authtoken',  # 【修改点1】使用 Token 认证
    'corsheaders',
    'composite_field',
    # 'rest_framework_simplejwt', # 【修改点1】注释掉 JWT
    # 自定义应用
    'main_app.apps.MainAppConfig',
   
]

# 中间件
MIDDLEWARE = [
    
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# 主路由配置
ROOT_URLCONF = 'backend.urls'

# 模板配置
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

WSGI_APPLICATION = 'backend.wsgi.application'

# 数据库配置
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': os.getenv('ORACLE_SERVICE_NAME', 'xjm'),
        'USER': os.getenv('ORACLE_USER', 'scott'),
        'PASSWORD': os.getenv('ORACLE_PASSWORD', 'tiger'),
        'HOST': os.getenv('ORACLE_HOST', '192.168.85.27'),
        'PORT': os.getenv('ORACLE_PORT', '1521'),
        #'OPTIONS': {'driver_name': 'oracledb'}, # 只保留连接需要的参数
    }
}

# 密码验证
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
    
]


AUTHENTICATION_BACKENDS = [
    'main_app.auth_backends.MultiRolePlainTextBackend', # 你的自定义明文后端
    'django.contrib.auth.backends.ModelBackend', # 默认后端（如果 Students 继承自 AbstractUser 也要保留）
]

# 语言和时区
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# 【修复点3】CORS 配置 - 必须在所有其他之前
CORS_ALLOW_CREDENTIALS = True  # 🚨 关键：允许跨域请求发送凭证
CORS_ALLOW_ALL_ORIGINS = True  # 改为 False，使用白名单
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:8000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:8000",
    "http://192.168.85.27:5173",
    "http://192.168.85.27:8000",
    "http://192.168.85.172:5173",
    "http://192.168.85.172:8000",
    "http://192.168.85.172:8080",
]
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]
CORS_EXPOSE_HEADERS = [
    'content-type',
    'x-csrftoken',
]

# 静态文件
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# 默认主键
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# DRF 配置
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',  # Session 优先
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # 默认允许，由各视图自己控制
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day'
    }
}
#AUTH_USER_MODEL = 'main_app.SuperTeacher'
# 【修改点4】删除或注释掉整个 SIMPLE_JWT 配置块
# SIMPLE_JWT = {
#     ...
# }

# 【修改点5】删除或注释掉 AUTH_USER_MODEL
# AUTH_USER_MODEL = 'main_app.User'
# ==================== 强制日志配置 ====================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,  # 不要禁用现有的日志器
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',  # 打印所有 DEBUG 级别及以上的日志
            'class': 'logging.StreamHandler',
            'formatter': 'verbose'  # 使用详细的格式
        },
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'django_debug.log'),  # 同时写入日志文件
            'formatter': 'verbose',
        },
    },
    'loggers': {
        # 捕获所有 Django 相关的日志
        'django': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': True,
        },
        # 捕获你自己的应用 'main_app' 的日志
        'main_app': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,  # 不要向上传播，避免重复打印
        },
        # 捕获 DRF (Django REST Framework) 的日志
        'rest_framework': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'django.db.backends': {
            # ⬇️ 关键：将级别设置为 DEBUG，打印所有 SQL 查询
            'level': 'DEBUG', 
            'handlers': ['console'],
        },
    },
}
# ======================================================
