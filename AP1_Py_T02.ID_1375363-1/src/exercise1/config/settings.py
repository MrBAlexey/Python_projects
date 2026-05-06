# headers браузера
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
}

# Таймауты и лимиты
TIMEOUT_TOTAL = 30
CONNECTOR_LIMIT = 100
CONNECTOR_LIMIT_PER_HOST = 30
DNS_CACHE_TTL = 300

# Формат имени файла по умолчанию
DEFAULT_FILENAME_TEMPLATE = "image_{idx:03d}.jpg"
