"""
广东省政府采购网爬虫 - 改进版
增强的调试功能和错误处理
"""

import scrapy
from datetime import datetime
import re
import os


class GdgpoSpiderV2(scrapy.Spider):
    name = "gdgpo_v2"
    allowed_domains = ["gdgpo.czt.gd.gov.cn", "gdgpo.gov.cn"]
    
    # 更新URL - 使用实际的政府采购网地址
    start_urls = [
        "http://gdgpo.czt.gd.gov.cn/freecms/site/1/33/list.html",  # 招标公告
    ]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 2,
        'ROBOTSTXT_OBEY': False,  # 暂时禁用robots.txt检查
        'LOG_LEVEL': 'INFO',
        'CONCURRENT_REQUESTS': 1,  # 降低并发，避免被封
    }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 创建调试目录
        self.debug_dir = 'debug_output'
        if not os.path.exists(self.debug_dir):
            os.makedirs(self.debug_dir)
    
    def parse(self, response):
        """
        解析列表页
        """
        self.logger.info(f'========================================')
        self.logger.info(f'正在解析列表页: {response.url}')
        self.logger.info(f'响应状态码: {response.status}')
        self.logger.info(f'响应大小: {len(response.body)} bytes')
        self.logger.info(f'========================================')
        
        # 保存原始HTML用于调试
        debug_file = os.path.join(self.debug_dir, f'list_page_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html')
        with open(debug_file, 'wb') as f:
            f.write(response.body)
        self.logger.info(f'已保存HTML到: {debug_file}')
        
        # 尝试多种选择器
        self.logger.info('尝试提取公告列表...')
        
        # 方案1: 通用的列表项选择器
        announcements = response.css('li.list-item, tr.list-row, div.notice-item')
        self.logger.info(f'方案1找到 {len(announcements)} 个列表项')
        
        if not announcements:
            # 方案2: 查找所有包含链接的元素
            announcements = response.css('ul li, table tr')
            self.logger.info(f'方案2找到 {len(announcements)} 个列表项')
        
        if not announcements:
            # 方案3: 查找所有链接
            links = response.css('a[href*="show"], a[href*="detail"], a[href*="info"]')
            self.logger.info(f'方案3找到 {len(links)} 个可能的详情链接')
            
            for link in links[:5]:  # 限制前5个，避免过多
                title = link.css('::text').get()
                url = link.css('::attr(href)').get()
                if title and url:
                    self.logger.info(f'找到链接: {title.strip()[:30]}...')
                    yield scrapy.Request(
                        url=response.urljoin(url),
                        callback=self.parse_detail,
                        meta={'title': title.strip()}
                    )
            return
        
        # 解析列表项
        for idx, item in enumerate(announcements[:10]):  # 限制前10个
            self.logger.info(f'\n--- 处理第 {idx+1} 项 ---')
            
            # 尝试多种方式提取标题
            title = (
                item.css('a.title::text').get() or
                item.css('a::text').get() or
                item.css('td:nth-child(2)::text').get()
            )
            
            # 提取链接
            detail_url = (
                item.css('a.title::attr(href)').get() or
                item.css('a::attr(href)').get()
            )
            
            if title and detail_url:
                title = title.strip()
                detail_url = response.urljoin(detail_url)
                
                self.logger.info(f'标题: {title[:50]}...')
                self.logger.info(f'链接: {detail_url}')
                
                yield scrapy.Request(
                    url=detail_url,
                    callback=self.parse_detail,
                    meta={'title': title}
                )
            else:
                self.logger.warning(f'第{idx+1}项未能提取标题或链接')
    
    def parse_detail(self, response):
        """
        解析详情页
        """
        self.logger.info(f'========================================')
        self.logger.info(f'正在解析详情页: {response.url}')
        self.logger.info(f'========================================')
        
        # 保存详情页HTML
        debug_file = os.path.join(self.debug_dir, f'detail_page_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html')
        with open(debug_file, 'wb') as f:
            f.write(response.body)
        self.logger.info(f'已保存详情页HTML到: {debug_file}')
        
        # 提取内容
        content = (
            response.css('div.detail-content, div.content, div.main-content').get() or
            response.css('article, .article').get() or
            ' '.join(response.css('body *::text').getall()[:100])  # 备选方案：前100行文本
        )
        
        item = {
            'title': response.meta.get('title', '未知标题'),
            'url': response.url,
            'source': '广东省政府采购网',
            'region': self._extract_region(response.meta.get('title', '')),
            'content': self._clean_html(content) if content else '无内容',
            'publish_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
        
        self.logger.info(f'提取到公告: {item["title"][:50]}...')
        self.logger.info(f'内容长度: {len(item["content"])} 字符')
        
        yield item
    
    def _extract_region(self, title):
        """从标题中提取地区"""
        regions = [
            '广州', '深圳', '珠海', '汕头', '佛山', '韶关',
            '湛江', '肇庆', '江门', '茂名', '惠州', '梅州',
            '汕尾', '河源', '阳江', '清远', '东莞', '中山',
            '潮州', '揭阳', '云浮'
        ]
        
        for region in regions:
            if region in title:
                return region + '市'
        return '广东省'
    
    def _clean_html(self, html_content):
        """清理HTML标签"""
        if not html_content:
            return ''
        
        # 简单的HTML清理
        import re
        text = re.sub(r'<[^>]+>', ' ', str(html_content))
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
