"""
Scrapy爬虫项目配置
"""

import os

if not os.path.exists('logs'):
    os.makedirs('logs')

BOT_NAME = "gov_spider"

SPIDER_MODULES = ["gov_spider.spiders"]
NEWSPIDER_MODULE = "gov_spider.spiders"

# =====================================================
# 爬虫标识
# =====================================================
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# 遵守robots.txt规则（开发阶段可设为False）
ROBOTSTXT_OBEY = False

# =====================================================
# 并发设置
# =====================================================
CONCURRENT_REQUESTS = 8
CONCURRENT_REQUESTS_PER_DOMAIN = 4
# CONCURRENT_REQUESTS_PER_IP = 4

# 下载延迟（秒） - 防止被封
DOWNLOAD_DELAY = 3
# 随机延迟范围 (0.5*DOWNLOAD_DELAY 到 1.5*DOWNLOAD_DELAY)
RANDOMIZE_DOWNLOAD_DELAY = True

# =====================================================
# 超时设置
# =====================================================
DOWNLOAD_TIMEOUT = 30
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# =====================================================
# Cookie设置
# =====================================================
COOKIES_ENABLED = True
COOKIES_DEBUG = False

# =====================================================
# 中间件配置
# =====================================================
DOWNLOADER_MIDDLEWARES = {
    'gov_spider.middlewares.RandomUserAgentMiddleware': 400,
    # 'gov_spider.middlewares.ProxyMiddleware': 410,
    'gov_spider.middlewares.RetryMiddleware': 550,
}

# =====================================================
# Pipeline配置
# =====================================================
ITEM_PIPELINES = {
    'gov_spider.pipelines.DataCleanPipeline': 100,
    'gov_spider.pipelines.DuplicatesPipeline': 200,
    'gov_spider.pipelines.MySQLPipeline': 300,
}

# =====================================================
# MySQL数据库配置
# =====================================================
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'
MYSQL_PASSWORD = '123456'  # 修改为实际密码
MYSQL_DB = 'gov_procurement'
MYSQL_CHARSET = 'utf8mb4'

# =====================================================
# Redis配置（用于去重）
# =====================================================
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 2

# =====================================================
# User-Agent池
# =====================================================
USER_AGENT_LIST = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
]

# =====================================================
# 代理IP池（可选，推荐使用付费代理）
# =====================================================
PROXY_POOL = [
    # 'http://user:pass@proxy1.example.com:8080',
    # 'http://user:pass@proxy2.example.com:8080',
]

# =====================================================
# 日志配置
# =====================================================
LOG_LEVEL = 'INFO'
LOG_FILE = 'logs/scrapy.log'
LOG_ENCODING = 'utf-8'
LOG_STDOUT = False

# =====================================================
# AutoThrottle扩展（自动限速）
# =====================================================
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 3
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
AUTOTHROTTLE_DEBUG = False

# =====================================================
# HTTP缓存（开发阶段启用）
# =====================================================
HTTPCACHE_ENABLED = False
# HTTPCACHE_EXPIRATION_SECS = 3600
# HTTPCACHE_DIR = "httpcache"
# HTTPCACHE_IGNORE_HTTP_CODES = [500, 502, 503, 504]

# =====================================================
# Scrapy-Selenium配置（处理动态页面）
# =====================================================
SELENIUM_DRIVER_NAME = 'chrome'
SELENIUM_DRIVER_EXECUTABLE_PATH = None  # 自动检测
SELENIUM_DRIVER_ARGUMENTS = [
    '--headless',
    '--disable-gpu',
    '--no-sandbox',
    '--disable-dev-shm-usage',
]

# =====================================================
# 其他设置
# =====================================================
# 请求指纹过滤器
DUPEFILTER_CLASS = 'scrapy.dupefilters.RFPDupeFilter'

# 允许重定向
REDIRECT_ENABLED = True
REDIRECT_MAX_TIMES = 3

# Telnet控制台（调试用）
TELNETCONSOLE_ENABLED = False

# 启用扩展
EXTENSIONS = {
    'scrapy.extensions.telnet.TelnetConsole': None,
}

# 设置请求指纹
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
