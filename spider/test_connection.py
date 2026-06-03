"""
爬虫测试脚本 - 先测试能否连接网站
"""

import requests
from bs4 import BeautifulSoup
import time

def test_website_connection():
    """测试网站是否可以访问"""
    
    urls_to_test = [
        "http://gdgpo.czt.gd.gov.cn/",
        "http://www.gdgpo.gov.cn/",
        "http://gdgpo.czt.gd.gov.cn/freecms/site/1/33/list.html",
    ]
    
    print("=" * 60)
    print("开始测试政府采购网站连接...")
    print("=" * 60)
    
    for url in urls_to_test:
        print(f"\n正在测试: {url}")
        try:
            response = requests.get(url, timeout=10)
            print(f"✅ 状态码: {response.status_code}")
            print(f"✅ 响应大小: {len(response.content)} bytes")
            print(f"✅ 编码: {response.encoding}")
            
            # 保存HTML到文件
            filename = f"test_response_{int(time.time())}.html"
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"✅ 已保存HTML到: {filename}")
            
            # 简单分析页面
            soup = BeautifulSoup(response.content, 'html.parser')
            links = soup.find_all('a', href=True)
            print(f"✅ 找到 {len(links)} 个链接")
            
            # 显示前5个链接
            print("\n前5个链接:")
            for i, link in enumerate(links[:5], 1):
                text = link.get_text(strip=True)[:50]
                href = link['href'][:80]
                print(f"  {i}. {text} -> {href}")
            
            print(f"\n✅ {url} 测试成功！\n")
            return True
            
        except requests.exceptions.Timeout:
            print(f"❌ 超时：网站响应太慢")
        except requests.exceptions.ConnectionError:
            print(f"❌ 连接错误：无法连接到网站")
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
    
    print("\n" + "=" * 60)
    print("所有URL测试完成")
    print("=" * 60)
    return False

if __name__ == "__main__":
    test_website_connection()
