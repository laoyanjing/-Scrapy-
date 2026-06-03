"""
Scrapy中间件
"""

import random
from scrapy import signals
from scrapy.downloadermiddlewares.retry import RetryMiddleware
from scrapy.utils.response import response_status_message
import logging

logger = logging.getLogger(__name__)


class RandomUserAgentMiddleware:
    """随机User-Agent中间件"""
    
    def __init__(self, user_agent_list):
        self.user_agent_list = user_agent_list
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            user_agent_list=crawler.settings.get('USER_AGENT_LIST')
        )
    
    def process_request(self, request, spider):
        """随机选择User-Agent"""
        user_agent = random.choice(self.user_agent_list)
        request.headers['User-Agent'] = user_agent
        logger.debug(f'使用User-Agent: {user_agent}')


class ProxyMiddleware:
    """代理IP中间件"""
    
    def __init__(self, proxy_pool):
        self.proxy_pool = proxy_pool
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            proxy_pool=crawler.settings.get('PROXY_POOL', [])
        )
    
    def process_request(self, request, spider):
        """设置代理IP"""
        if self.proxy_pool:
            proxy = random.choice(self.proxy_pool)
            request.meta['proxy'] = proxy
            logger.debug(f'使用代理: {proxy}')


class RetryMiddleware(RetryMiddleware):
    """自定义重试中间件"""
    
    def process_response(self, request, response, spider):
        """处理响应，判断是否需要重试"""
        
        # 检查状态码
        if response.status in self.retry_http_codes:
            reason = response_status_message(response.status)
            return self._retry(request, reason, spider) or response
        
        # 检查响应内容（反爬虫检测）
        if self._is_banned(response):
            logger.warning(f'检测到反爬虫机制: {request.url}')
            return self._retry(request, 'banned', spider) or response
        
        return response
    
    def _is_banned(self, response):
        """
        检测是否被反爬虫拦截
        可以根据实际情况添加检测逻辑
        """
        # 检查是否包含验证码页面
        if '验证码' in response.text or 'captcha' in response.text.lower():
            return True
        
        # 检查是否被重定向到登录页
        if '登录' in response.text and response.status == 200:
            return True
        
        return False


class SeleniumMiddleware:
    """Selenium中间件 - 处理动态页面"""
    
    def __init__(self):
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        self.driver = webdriver.Chrome(options=chrome_options)
    
    def process_request(self, request, spider):
        """使用Selenium处理动态页面"""
        
        # 只对特定URL使用Selenium
        if request.meta.get('use_selenium'):
            logger.info(f'使用Selenium处理: {request.url}')
            
            self.driver.get(request.url)
            
            # 等待页面加载
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.common.by import By
            
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "list-item"))
                )
            except:
                pass
            
            # 获取渲染后的HTML
            body = self.driver.page_source
            
            from scrapy.http import HtmlResponse
            return HtmlResponse(
                url=request.url,
                body=body.encode('utf-8'),
                encoding='utf-8',
                request=request
            )
    
    def __del__(self):
        """关闭浏览器"""
        if hasattr(self, 'driver'):
            self.driver.quit()
