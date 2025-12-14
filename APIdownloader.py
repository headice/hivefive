import requests
import os
from datetime import datetime, timedelta

# --- Настройки ---
API_ENDPOINTS = [
    # CoinGecko API
    ("https://api.coingecko.com/api/v3/coins/hive/market_chart/range?vs_currency=usd&from=1751877667&to=1752050467", "hive_price.json"),
    ("https://api.coingecko.com/api/v3/coins/hive_dollar/market_chart/range?vs_currency=usd&from=1751877667&to=1752050467", "hive_dollar_price.json"),
    
    # Hive Explorer API
    ("https://hivexplorer.com/api/get_dynamic_global_properties", "global_properties.json"),
    ("https://hivexplorer.com/api/get_block_range?starting_block_num=97488695&count=15", "block_range.json"),
    ("https://hivexplorer.com/api/get_ops_in_block?block_num=97488858&only_virtual=false", "ops_in_block.json")
]

OUTPUT_DIR = "api_data"  # Папка для сохранения JSON

# --- Создаем папку для данных ---
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Функция для сохранения JSON ---
def save_api_data(url, filename):
    try:
        # Делаем запрос к API
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Проверяем ошибки

        # Сохраняем JSON
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(response.text)
        print(f"[✓] Успешно: {filename}")

    except Exception as e:
        print(f"[×] Ошибка при запросе {url}: {str(e)}")

# --- Запускаем сбор данных ---
if __name__ == "__main__":
    print("Старт сохранения API-данных...")
    for url, filename in API_ENDPOINTS:
        save_api_data(url, filename)
    print("Готово! Данные сохранены в папку:", os.path.abspath(OUTPUT_DIR))