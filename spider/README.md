# 爬虫调试指南

## 问题诊断步骤

### 第1步：测试网站连接（5分钟）

先测试能否访问目标网站：

```bash
cd D:\毕设\gov_procurement_platform\gov_procurement_platform\spider
python test_connection.py
```

**预期结果：**
- ✅ 如果显示"测试成功"，说明网站可以访问
- ❌ 如果显示"连接错误"，可能是网站改版或需要VPN
- ⚠️ 如果显示"超时"，可能需要增加延时

### 第2步：查看保存的HTML文件

test_connection.py 会保存一个 `test_response_xxxxx.html` 文件。

**用浏览器打开这个文件，检查：**
1. 是否能看到公告列表？
2. 公告标题在哪个HTML标签里？（比如 `<a class="title">`, `<td>` 等）
3. 详情链接的格式是什么？

**把这些信息告诉我，我会修改爬虫的CSS选择器！**

### 第3步：使用改进版爬虫（带详细日志）

```bash
# 1. 把 gdgpo_spider_v2.py 复制到爬虫目录
copy gdgpo_spider_v2.py D:\毕设\gov_procurement_platform\gov_procurement_platform\spider\gov_spider\spiders\

# 2. 运行改进版爬虫
cd D:\毕设\gov_procurement_platform\gov_procurement_platform\spider
scrapy crawl gdgpo_v2

# 3. 查看 debug_output 目录
# 会保存所有抓取的HTML页面
```

**改进版爬虫的特点：**
- ✅ 详细的日志输出
- ✅ 保存所有HTML到 debug_output 目录
- ✅ 尝试多种CSS选择器
- ✅ 限制爬取数量（前10条），避免被封

### 第4步：根据实际HTML调整选择器

打开 `debug_output/list_page_xxxxx.html`，找到：

1. **公告标题**在哪个标签？
   ```
   例如: <a class="notice-title">标题</a>
   那么CSS选择器就是: a.notice-title::text
   ```

2. **详情链接**在哪？
   ```
   例如: <a href="/detail/12345.html">
   那么CSS选择器就是: a::attr(href)
   ```

3. **发布时间**在哪？
   ```
   例如: <span class="date">2025-03-17</span>
   那么CSS选择器就是: span.date::text
   ```

**把这些信息截图或复制给我，我会帮你修改爬虫代码！**

---

## 常见问题解决

### 问题1：网站需要登录
**症状：** 返回登录页面或403错误
**解决：** 添加Cookie或Session

### 问题2：网站使用JavaScript动态加载
**症状：** HTML里没有公告数据
**解决：** 使用 Selenium + Scrapy

### 问题3：网站改版，URL变了
**症状：** 404错误
**解决：** 手动访问网站，找到新的URL

### 问题4：被网站封IP
**症状：** 返回空页面或验证码
**解决：** 增加延时，使用代理IP

---

## 备选方案：使用简单爬虫

如果政府采购网太难爬，可以先用这个简单的测试爬虫：

```python
# simple_spider.py
import requests
from bs4 import BeautifulSoup
import pymysql
from datetime import datetime

# 手动添加几条测试数据
def add_test_data():
    conn = pymysql.connect(
        host='localhost',
        user='root',
        password='你的MySQL密码',
        database='gov_procurement',
        charset='utf8mb4'
    )
    
    cursor = conn.cursor()
    
    # 插入测试数据
    sql = """
    INSERT INTO tb_announcement 
    (title, url, source, region, publish_time, content, procurement_type, budget_amount, view_count, llm_parsed, created_at, updated_at)
    VALUES 
    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    data = [
        ('广州市某单位办公设备采购项目', 'http://test.com/1', '广东省政府采购网', '广州市', 
         '2025-03-15 10:00:00', '采购办公设备包括电脑打印机等', '货物', 200, 0, 0, datetime.now(), datetime.now()),
        
        ('深圳市软件开发服务采购', 'http://test.com/2', '深圳市政府采购网', '深圳市',
         '2025-03-16 14:00:00', '软件系统开发及维护服务', '服务', 500, 0, 0, datetime.now(), datetime.now()),
    ]
    
    cursor.executemany(sql, data)
    conn.commit()
    print(f"成功添加 {cursor.rowcount} 条数据")
    
    cursor.close()
    conn.close()

if __name__ == "__main__":
    add_test_data()
```

---

## 下一步

**请按顺序执行：**

1. ✅ 运行 `test_connection.py` 测试连接
2. ✅ 截图输出结果给我
3. ✅ 用浏览器打开保存的HTML文件
4. ✅ 截图HTML里的公告列表结构给我

我会根据实际情况帮你修复爬虫！
