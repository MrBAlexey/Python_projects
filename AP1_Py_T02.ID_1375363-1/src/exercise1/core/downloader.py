import asyncio
import re
import ssl  # Для фикса SSL сертификатов
from urllib.parse import urlparse
from pathlib import Path
import aiohttp
from config.settings import (
    HEADERS, TIMEOUT_TOTAL, CONNECTOR_LIMIT, 
    CONNECTOR_LIMIT_PER_HOST, DNS_CACHE_TTL, DEFAULT_FILENAME_TEMPLATE
)


async def download_image(session, url, path, idx):
    try:
        # Парсим Markdown [text](url)
        markdown_match = re.search(r'\[(.*?)\]\((https?://[^\)]+)\)', url)
        if markdown_match:
            display_url = url
            clean_url = markdown_match.group(2)
        else:
            display_url = clean_url = url
        
        timeout = aiohttp.ClientTimeout(total=TIMEOUT_TOTAL)
        async with session.get(clean_url, headers=HEADERS, timeout=timeout) as response:
            if response.status == 200:
                # Имя файла из URL
                parsed = urlparse(clean_url)
                filename = Path(parsed.path).name  # Кроссплатформенный basename
                if not filename or '.' not in filename:
                    filename = DEFAULT_FILENAME_TEMPLATE.format(idx=idx)
                
                filepath = Path(path) / filename
                content = await response.read()
                
                with open(filepath, 'wb') as f:
                    f.write(content)
                return display_url, "Успех"
            else:
                print(f"HTTP {response.status}: {clean_url}")
                return display_url, f"HTTP {response.status}"
                
    except asyncio.TimeoutError:
        return url, "Таймаут"
    except Exception as e:
        print(f"{clean_url}: {type(e).__name__}")
        return url, str(type(e).__name__)


async def download_images_batch(urls, save_path):
    """Главная функция загрузки батча изображений"""
    # SSL фикс для Wikimedia и других сайтов с проблемными сертификатами
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    connector = aiohttp.TCPConnector(
        limit=CONNECTOR_LIMIT,
        limit_per_host=CONNECTOR_LIMIT_PER_HOST,
        ttl_dns_cache=DNS_CACHE_TTL,
        ssl=ssl_context
    )
    timeout = aiohttp.ClientTimeout(total=TIMEOUT_TOTAL)
    
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        tasks = [download_image(session, url, save_path, i) 
                for i, url in enumerate(urls, 1)]
        return await asyncio.gather(*tasks, return_exceptions=True)
