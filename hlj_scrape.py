import requests
import re
from bs4 import BeautifulSoup
import time
import json

#关注链接（黑龙江省教育厅）
hlj_url_dict = {'教育头条': {'base_url': 'https://jyt.hlj.gov.cn/jyt/c110475/public_list.shtml',
                'channel_id': 'ddc6764b160f4918b16c5b3357e38797'},
                '教育部': {'base_url': 'https://jyt.hlj.gov.cn/jyt/c110480/public_list.shtml',
                'channel_id': '93b32a52e3834d16912997147e8dccdb'},
                '教育厅': {'base_url': 'https://jyt.hlj.gov.cn/jyt/c110476/public_list.shtml',
                'channel_id': 'd9459b0a5b814070974bee87b113b6a1'},
                '通知公告': {'base_url': 'https://jyt.hlj.gov.cn/jyt/c110481/public_list.shtml',
                'channel_id': 'bffa5a0ba13c428bb95799f87aa2e9fe'},
                '市县区': {'base_url': 'https://jyt.hlj.gov.cn/jyt/c110477/public_list.shtml',
                'channel_id': '443c0ba9d1a74f709497959900a6025e'},
                '学校': {'base_url': 'https://jyt.hlj.gov.cn/jyt/c110483/public_list.shtml',
                'channel_id': 'e575055b2b3f4ef2ba1ee5c53e36475a'}}

#获取频道ID的函数
def get_channel_id_from_list_page(url):
    """
    从新闻列表页面提取频道ID
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # 方法1: 从meta标签中查找
        meta_tags = soup.find_all('meta')
        for meta in meta_tags:
            if meta.get('name') == 'channelId':
                return meta.get('content')

        # 方法2: 从script标签中查找
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                # 查找类似 channelId: 'xxx' 的模式
                match = re.search(r"channelId['\"]?\s*:\s*['\"]([^'\"]+)['\"]", script.string)
                if match:
                    return match.group(1)

                # 查找其他可能的模式
                match = re.search(r"channelId\s*=\s*['\"]([^'\"]+)['\"]", script.string)
                if match:
                    return match.group(1)

        # 方法3: 从URL参数中提取（如果有的话）
        if 'channelId' in response.text:
            match = re.search(r'channelId[=:][\'"]?([a-f0-9-]+)[\'"]?', response.text)
            if match:
                return match.group(1)

    except Exception as e:
        print(f"获取频道ID失败: {e}")

    return None

def get_news_data(base_url,channel_id,page=1, page_size=15):
    base_url = f"https://jyt.hlj.gov.cn/common/search/{channel_id}"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Connection': 'keep-alive',
        'Referer': base_url,
        'X-Requested-With': 'XMLHttpRequest',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
    }

    params = {
        '_isAgg': 'true',
        '_isJson': 'true',
        '_pageSize': page_size,
        '_template': 'index',
        '_rangeTimeGte': '',
        '_channelName': '',
        'page': page
    }

    try:
        response = requests.get(base_url, headers=headers, params=params)
        response.raise_for_status()

        # 解析JSON数据
        data = response.json()
        return data

    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        return None

def extract_news_from_api_data(api_data):
    """从API数据中提取新闻信息"""
    news_list = []

    if 'data' in api_data and 'results' in api_data['data']:
        for item in api_data['data']['results']:
            # 提取基本信息
            news = {
                'title': item.get('title', ''),
                'sub_title': item.get('subTitle', ''),
                'content': item.get('content', ''),
                'content_html': item.get('contentHtml', ''),
                'url': item.get('url', ''),
                'published_time': item.get('publishedTimeStr', ''),
                'channel_name': item.get('channelName', ''),
                'manuscript_id': item.get('manuscriptId', '')
            }

            # 提取元数据（责编、来源等）
            meta_data = {}
            if 'domainMetaList' in item:
                for meta in item['domainMetaList']:
                    if 'resultList' in meta:
                        for result in meta['resultList']:
                            key = result.get('key', '')
                            value = result.get('value', '')
                            if key and value:
                                meta_data[key] = value

            news['meta_data'] = meta_data

            # 处理URL
            if news['url'] and not news['url'].startswith(('http://', 'https://')):
                if news['url'].startswith('/'):
                    news['full_url'] = 'https://jyt.hlj.gov.cn' + news['url']
                else:
                    news['full_url'] = 'https://jyt.hlj.gov.cn/' + news['url']
            else:
                news['full_url'] = news['url']

            news_list.append(news)

    return news_list

result = []
for key in hlj_url_dict:
    data = get_news_data(hlj_url_dict[key]['base_url'],hlj_url_dict[key]['channel_id'],page=1,page_size=5)
    data_extract = extract_news_from_api_data(data)
    result += data_extract
    time.sleep(2)

print(result)