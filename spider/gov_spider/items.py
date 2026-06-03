"""
Scrapy数据项定义
"""

import scrapy


class AnnouncementItem(scrapy.Item):
    """政府采购公告数据项"""
    
    # 基本信息
    title = scrapy.Field()          # 公告标题
    url = scrapy.Field()            # 公告链接
    source = scrapy.Field()         # 来源网站
    region = scrapy.Field()         # 所属地区
    publish_time = scrapy.Field()   # 发布时间
    content = scrapy.Field()        # 公告内容
    
    # 爬取信息
    crawl_time = scrapy.Field()     # 爬取时间
