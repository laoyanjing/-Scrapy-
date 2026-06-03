"""
广东省政府采购网爬虫
目标: https://gdgpo.czt.gd.gov.cn/
"""

import scrapy
from datetime import datetime
import re
from gov_spider.items import AnnouncementItem


class GdgpoSpider(scrapy.Spider):
    name = "gdgpo"
    allowed_domains = ["gdgpo.gov.cn"]
    
    # 起始URL - 招标公告列表页
    start_urls = [
        "https://gdgpo.czt.gd.gov.cn/queryMoreInfoList.do?noticeType=00101",  # 招标公告
        "https://gdgpo.czt.gd.gov.cn/https://gdgpo.czt.gd.gov.cn/queryMoreInfoList.do?noticeType=00201",  # 中标公告
    ]
    
    custom_settings = {
        'DOWNLOAD_DELAY': 2,
    }
    
    def parse(self, response):
        """
        解析列表页，提取公告链接
        """
        self.logger.info(f'正在解析列表页: {response.url}')
        
        # 提取公告列表
        announcements = response.css('div.list-item')
        
        for item in announcements:
            # 提取标题和链接
            title = item.css('a.title::text').get()
            detail_url = item.css('a.title::attr(href)').get()
            publish_time_text = item.css('span.time::text').get()
            
            if title and detail_url:
                # 构造完整URL
                if not detail_url.startswith('http'):
                    detail_url = response.urljoin(detail_url)
                
                # 解析发布时间
                publish_time = self._parse_time(publish_time_text)
                
                # 请求详情页
                yield scrapy.Request(
                    url=detail_url,
                    callback=self.parse_detail,
                    meta={
                        'title': title.strip(),
                        'publish_time': publish_time,
                    }
                )
        
        # 翻页处理
        next_page = response.css('a.next-page::attr(href)').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)
    
    def parse_detail(self, response):
        """
        解析详情页，提取公告内容
        """
        self.logger.info(f'正在解析详情页: {response.url}')
        
        item = AnnouncementItem()
        
        # 从meta获取基本信息
        item['title'] = response.meta['title']
        item['publish_time'] = response.meta['publish_time']
        item['url'] = response.url
        item['source'] = '广东省政府采购网'
        item['region'] = self._extract_region(response.meta['title'])
        
        # 提取正文内容
        content = response.css('div.detail-content').get()
        if content:
            # 清理HTML标签，保留纯文本
            item['content'] = self._clean_html(content)
        else:
            # 备选方案
            item['content'] = ' '.join(response.css('div.detail-content *::text').getall())
        
        item['crawl_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        yield item
    
    def _parse_time(self, time_text):
        """
        解析时间字符串
        支持格式: 2025-03-15, 2025年03月15日
        """
        if not time_text:
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        time_text = time_text.strip()
        
        # 尝试多种格式
        patterns = [
            (r'(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{1,2}):(\d{1,2})', '%Y-%m-%d %H:%M:%S'),
            (r'(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{1,2})', '%Y-%m-%d %H:%M'),
            (r'(\d{4})-(\d{1,2})-(\d{1,2})', '%Y-%m-%d'),
            (r'(\d{4})年(\d{1,2})月(\d{1,2})日', '%Y年%m月%d日'),
        ]
        
        for pattern, fmt in patterns:
            match = re.search(pattern, time_text)
            if match:
                try:
                    dt = datetime.strptime(match.group(), fmt)
                    return dt.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    pass
        
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def _extract_region(self, title):
        """
        从标题中提取地区
        """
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
        """
        清理HTML标签，提取纯文本
        """
        from bs4 import BeautifulSoup
        
        soup = BeautifulSoup(html_content, 'lxml')
        
        # 移除script和style标签
        for tag in soup(['script', 'style']):
            tag.decompose()
        
        # 获取文本并清理空白
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
