"""
爬虫控制模块 - Celery异步任务
"""

from celery import shared_task
from django.utils import timezone
import logging
import traceback

from .models import CrawlTask
from apps.announcements.models import Announcement
from utils.llm_parser import parse_announcement_content

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def run_spider_task(self, task_id):
    """
    运行爬虫任务
    
    Args:
        task_id: 爬虫任务ID
    """
    try:
        task = CrawlTask.objects.get(id=task_id)
        task.mark_as_running()
        
        logger.info(f'开始执行爬虫任务: {task.task_name} (ID: {task_id})')
        
        # 这里应该调用实际的Scrapy爬虫
        # 由于Scrapy需要单独运行，这里暂时使用占位代码
        # 实际部署时需要通过scrapyd或其他方式调用
        
        # 示例：模拟爬虫执行
        from subprocess import run, PIPE
        result = run(
            ['scrapy', 'crawl', task.spider_name],
            cwd='/path/to/spider/project',  # 爬虫项目路径
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            task.mark_as_success()
            logger.info(f'爬虫任务完成: {task.task_name}')
        else:
            task.mark_as_failed(
                error_msg='爬虫执行失败',
                error_trace=result.stderr
            )
            logger.error(f'爬虫任务失败: {task.task_name}\n{result.stderr}')
        
    except CrawlTask.DoesNotExist:
        logger.error(f'爬虫任务不存在: {task_id}')
    except Exception as e:
        logger.error(f'爬虫任务异常: {str(e)}\n{traceback.format_exc()}')
        try:
            task.mark_as_failed(
                error_msg=str(e),
                error_trace=traceback.format_exc()
            )
        except:
            pass


@shared_task
def crawl_all_sources():
    """
    爬取所有数据源（定时任务）
    每天凌晨2点自动执行
    """
    from django.conf import settings
    
    sources = settings.CRAWLER_CONFIG.get('SOURCES', [])
    
    for source in sources:
        task = CrawlTask.objects.create(
            task_name=f"定时爬取 - {source['name']}",
            spider_name=source['spider'],
            task_params={'auto': True}
        )
        
        # 异步执行爬虫任务
        run_spider_task.delay(task.id)
    
    logger.info(f'已创建 {len(sources)} 个定时爬取任务')


@shared_task(bind=True)
def parse_announcement_with_llm(self, announcement_id):
    """
    使用LLM解析公告内容
    
    Args:
        announcement_id: 公告ID
    """
    try:
        announcement = Announcement.objects.get(id=announcement_id)
        
        if announcement.llm_parsed:
            logger.info(f'公告已解析，跳过: {announcement.title}')
            return
        
        logger.info(f'开始LLM解析: {announcement.title}')
        
        # 调用LLM解析工具
        parsed_data = parse_announcement_content(announcement.content)
        
        # 更新公告信息
        if parsed_data:
            announcement.procurement_type = parsed_data.get('procurement_type')
            announcement.budget_amount = parsed_data.get('budget_amount')
            announcement.qualification = parsed_data.get('qualification')
            announcement.bidding_deadline = parsed_data.get('bidding_deadline')
            announcement.contact_person = parsed_data.get('contact_person')
            announcement.contact_phone = parsed_data.get('contact_phone')
            announcement.contact_email = parsed_data.get('contact_email')
            announcement.mark_as_parsed()
            
            logger.info(f'LLM解析成功: {announcement.title}')
        else:
            logger.warning(f'LLM解析失败: {announcement.title}')
        
    except Announcement.DoesNotExist:
        logger.error(f'公告不存在: {announcement_id}')
    except Exception as e:
        logger.error(f'LLM解析异常: {str(e)}\n{traceback.format_exc()}')


@shared_task
def batch_parse_unparsed_announcements(limit=50):
    """
    批量解析未解析的公告
    
    Args:
        limit: 每次处理的数量
    """
    unparsed = Announcement.objects.filter(
        llm_parsed=False,
        is_deleted=False
    ).order_by('-publish_time')[:limit]
    
    count = 0
    for announcement in unparsed:
        parse_announcement_with_llm.delay(announcement.id)
        count += 1
    
    logger.info(f'已提交 {count} 个LLM解析任务')
    return count
