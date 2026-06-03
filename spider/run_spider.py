#!/usr/bin/env python
"""
爬虫启动脚本
"""
print("--- 爬虫脚本开始启动了！ ---")

from scrapy.cmdline import execute
import sys
import os

# 1. 获取当前 run_spider.py 的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))

# 2. 将工作目录切换到 spider 文件夹（scrapy.cfg 所在的目录）
os.chdir(current_dir)

# 3. 将当前目录加入 Python 寻找模块的路径中
sys.path.append(current_dir)

if __name__ == '__main__':
    # 启动广东省政府采购网爬虫
    execute(['scrapy', 'crawl', 'gdgpo_v2'])

print("--- 爬虫脚本执行结束了！ ---")