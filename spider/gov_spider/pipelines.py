"""
Scrapy数据处理Pipeline
"""

import pymysql
import redis
import hashlib
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DataCleanPipeline:
    """数据清洗Pipeline"""
    
    def process_item(self, item, spider):
        """清洗数据"""
        
        # 清理标题
        if item.get('title'):
            item['title'] = item['title'].strip()
            # 限制长度
            if len(item['title']) > 500:
                item['title'] = item['title'][:500]
        
        # 清理内容
        if item.get('content'):
            item['content'] = item['content'].strip()
            # 移除多余空白
            import re
            item['content'] = re.sub(r'\s+', ' ', item['content'])
        
        # 确保URL存在
        if not item.get('url'):
            raise Exception(f'缺少URL: {item}')
        
        return item


class DuplicatesPipeline:
    """去重Pipeline - 使用Redis"""
    
    def __init__(self, redis_host, redis_port, redis_db):
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.redis_db = redis_db
        self.redis_client = None
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            redis_host=crawler.settings.get('REDIS_HOST', 'localhost'),
            redis_port=crawler.settings.get('REDIS_PORT', 6379),
            redis_db=crawler.settings.get('REDIS_DB', 2),
        )
    
    def open_spider(self, spider):
        """爬虫启动时连接Redis"""
        try:
            self.redis_client = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                db=self.redis_db,
                decode_responses=True
            )
            logger.info('Redis去重连接成功')
        except Exception as e:
            logger.warning(f'Redis连接失败，将不进行去重: {e}')
            self.redis_client = None
    
    def close_spider(self, spider):
        """爬虫关闭时断开连接"""
        if self.redis_client:
            self.redis_client.close()
    
    def process_item(self, item, spider):
        """检查并去重"""
        if not self.redis_client:
            return item
        
        # 使用URL的MD5作为唯一标识
        url_hash = hashlib.md5(item['url'].encode('utf-8')).hexdigest()
        key = f'scrapy:dupefilter:{url_hash}'
        
        # 检查是否已存在
        if self.redis_client.exists(key):
            logger.info(f'跳过重复项: {item["title"]}')
            raise Exception('重复项')
        
        # 标记为已爬取（保存30天）
        self.redis_client.setex(key, 30 * 24 * 3600, '1')
        
        return item


class MySQLPipeline:
    """MySQL存储Pipeline"""
    
    def __init__(self, host, port, user, password, db, charset):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.db = db
        self.charset = charset
        self.conn = None
        self.cursor = None
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            host=crawler.settings.get('MYSQL_HOST'),
            port=crawler.settings.get('MYSQL_PORT'),
            user=crawler.settings.get('MYSQL_USER'),
            password=crawler.settings.get('MYSQL_PASSWORD'),
            db=crawler.settings.get('MYSQL_DB'),
            charset=crawler.settings.get('MYSQL_CHARSET', 'utf8mb4'),
        )
    
    def open_spider(self, spider):
        """爬虫启动时连接数据库"""
        try:
            self.conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                db=self.db,
                charset=self.charset
            )
            self.cursor = self.conn.cursor()
            logger.info('MySQL连接成功')
        except Exception as e:
            logger.error(f'MySQL连接失败: {e}')
            raise
    
    def close_spider(self, spider):
        """爬虫关闭时断开连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            logger.info('MySQL连接已关闭')
    
    def process_item(self, item, spider):
        """保存到数据库"""
        try:
            sql = """
                INSERT INTO tb_announcement 
                (title, url, source, region, publish_time, content, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                content = VALUES(content),
                updated_at = VALUES(updated_at)
            """
            
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            self.cursor.execute(sql, (
                item['title'],
                item['url'],
                item['source'],
                item['region'],
                item['publish_time'],
                item['content'],
                now,
                now
            ))
            
            self.conn.commit()
            logger.info(f'保存成功: {item["title"]}')
            
        except Exception as e:
            logger.error(f'保存失败: {e}\n数据: {item}')
            self.conn.rollback()
        
        return item


class JsonPipeline:
    """JSON文件存储Pipeline（用于调试）"""
    
    def open_spider(self, spider):
        """打开文件"""
        import json
        self.file = open(f'{spider.name}_data.json', 'w', encoding='utf-8')
        self.file.write('[\n')
        self.first_item = True
    
    def close_spider(self, spider):
        """关闭文件"""
        self.file.write('\n]')
        self.file.close()
    
    def process_item(self, item, spider):
        """写入JSON"""
        import json
        
        if not self.first_item:
            self.file.write(',\n')
        else:
            self.first_item = False
        
        line = json.dumps(dict(item), ensure_ascii=False, indent=2)
        self.file.write(line)
        
        return item
