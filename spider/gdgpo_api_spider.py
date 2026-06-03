"""
广东省政府采购网 API 爬虫
直接调用官网后端API获取公告数据，存入Django数据库
使用方法：在 backend 目录下激活 venv 后运行
  python ../spider/gdgpo_api_spider.py
"""

import requests
import os
import sys
import django
import time
from datetime import datetime

# ========== Django 环境初始化 ==========
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(current_dir, '..', 'backend')
sys.path.insert(0, os.path.abspath(backend_dir))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

try:
    django.setup()
    from apps.announcements.models import Announcement
    USE_DB = True
    print("✅ Django数据库连接成功")
except Exception as e:
    print(f"⚠️  Django连接失败，将只打印数据不存库: {e}")
    USE_DB = False

# ========== API 配置 ==========
API_URL = "https://gdgpo.czt.gd.gov.cn/gpcms/rest/web/v2/info/selectInfoForIndex"
SITE_ID = "cd64e06a-21a7-4620-aebc-0576bab7e07a"
CHANNEL = "fca71be5-fc0c-45db-96af-f513e9abda9d,95ff31f3-a1af-4bc4-b1a2-54c894476193"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://gdgpo.czt.gd.gov.cn/maincms-web/noticeInformationGd",
    "Accept": "application/json, text/plain, */*",
}

PURCHASE_NATURE_MAP = {
    "1": "货物",
    "2": "服务",
    "3": "工程",
}


def parse_budget(budget_val):
    if not budget_val:
        return None
    try:
        amount = float(str(budget_val).replace(',', ''))
        return round(amount / 10000, 2)
    except:
        return None


def parse_region(region_name):
    if not region_name:
        return "广东省"
    region = region_name.replace("市本级", "市").replace("省本级", "省").replace("县本级", "县")
    region = region.replace("市市", "市").replace("省省", "省").replace("县县", "县")
    return region


def fetch_page(page, page_size=20, start_date="2026-01-01 00:00:00", end_date=None):
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    params = {
        "title": "",
        "region": "",
        "siteId": SITE_ID,
        "channel": CHANNEL,
        "currPage": page,
        "pageSize": page_size,
        "noticeType": "",
        "regionCode": "",
        "cityOrArea": "",
        "purchaseManner": "!9",
        "openTenderCode": "",
        "purchaser": "",
        "agency": "",
        "purchaseNature": "",
        "operationStartTime": start_date,
        "operationEndTime": end_date,
        "verifyCode": "",
        "subChannel": "false",
        "_t": int(time.time() * 1000),
    }

    try:
        resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()

        data = resp.json()

        if data.get('code') != '200':
            print(f"❌ API返回错误: {data.get('msg')}")
            return [], 0

        total = int(data.get('data', {}).get('total', 0))
        items_raw = data.get('data', {}).get('rows', [])

        result = []
        for item in items_raw:
            result.append({
                'id': item.get('id'),
                'title': item.get('title') or '',
                'region': parse_region(item.get('regionName')),
                'budget_amount': parse_budget(item.get('budget')),
                'procurement_type': PURCHASE_NATURE_MAP.get(str(item.get('purchaseNature', '')), ''),
                'publish_time': item.get('noticeTime') or '',
                'content': item.get('description') or '',
                'source': '广东省政府采购网',
                'bidding_deadline': item.get('expireTime') or '',
                'contact_phone': item.get('purchaserLinkPhone') or '',
                'notice_id': item.get('noticeId') or '',
                'purchaser': item.get('purchaser') or '',
                'agency': item.get('agency') or '',
                'url': f"https://gdgpo.czt.gd.gov.cn/maincms-web/noticeInformationGd#{item.get('noticeId')}",
            })

        return result, total

    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return [], 0


def save_to_db(items):
    saved = 0
    skipped = 0

    for item in items:
        try:
            exists = False
            if item['notice_id']:
                exists = Announcement.objects.filter(url__contains=item['notice_id']).exists()
            else:
                exists = Announcement.objects.filter(title=item['title']).exists()

            if exists:
                skipped += 1
                continue

            publish_time = None
            if item['publish_time']:
                try:
                    publish_time = datetime.strptime(item['publish_time'], '%Y-%m-%d %H:%M:%S')
                except:
                    pass

            ann = Announcement(
                title=item['title'][:500],
                url=item['url'],
                source=item['source'],
                region=item['region'],
                content=item['content'],
                procurement_type=item['procurement_type'],
                budget_amount=item['budget_amount'],
                contact_phone=item['contact_phone'],
                bidding_deadline=item['bidding_deadline'] or None,
            )
            if publish_time:
                ann.publish_time = publish_time

            ann.save()
            saved += 1

        except Exception as e:
            print(f"  ⚠️  保存失败 [{item['title'][:30]}]: {e}")

    return saved, skipped


def run_spider(max_pages=15, page_size=20, start_date="2026-01-01 00:00:00"):
    print("=" * 60)
    print("🕷️  广东省政府采购网 API 爬虫启动")
    print(f"📅 抓取时间范围: {start_date} 至今")
    print(f"📄 最大页数: {max_pages}，每页 {page_size} 条")
    print("=" * 60)

    total_saved = 0
    total_skipped = 0
    total_fetched = 0

    for page in range(1, max_pages + 1):
        print(f"\n📥 正在抓取第 {page}/{max_pages} 页...")

        items, total = fetch_page(page, page_size, start_date)

        if not items:
            print("  ⚠️  本页无数据，停止抓取")
            break

        total_fetched += len(items)
        print(f"  ✅ 获取到 {len(items)} 条，总计 {total} 条")

        if USE_DB:
            saved, skipped = save_to_db(items)
            total_saved += saved
            total_skipped += skipped
            print(f"  💾 新增 {saved} 条，跳过重复 {skipped} 条")
        else:
            for item in items[:3]:
                print(f"  📌 {item['title'][:50]}...")
                print(f"     地区: {item['region']} | 预算: {item['budget_amount']}万元 | 类型: {item['procurement_type']}")

        if page < max_pages:
            time.sleep(1.5)

    print("\n" + "=" * 60)
    print("🎉 爬虫执行完成！")
    print(f"  📊 共抓取: {total_fetched} 条")
    if USE_DB:
        print(f"  💾 新增入库: {total_saved} 条")
        print(f"  ⏭️  跳过重复: {total_skipped} 条")
    print("=" * 60)


if __name__ == '__main__':
    run_spider(
        max_pages=15,
        page_size=20,
        start_date="2026-01-01 00:00:00"
    )
