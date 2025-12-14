from flask import Flask, jsonify
import requests
import time
from threading import Thread

app = Flask(__name__)

# Кешированные данные
cached_data = {
    "current_block": None,
    "latest_blocks": [],
    "transactions": []
}

def fetch_data():
    while True:
        try:
            # 1. Получаем номер последнего блока
            head_block = requests.get("https://api.hivexplorer.com/get_dynamic_global_properties").json()
            block_num = head_block["head_block_number"]

            # 2. Данные текущего блока
            current_block = requests.get(f"https://api.hivexplorer.com/get_block?block_num={block_num}").json()
            
            # 3. Последние 5 блоков
            latest_blocks = requests.get(
                f"https://api.hivexplorer.com/get_block_range?starting_block_num={block_num-5}&count=5"
            ).json()

            # 4. Транзакции в текущем блоке
            transactions = requests.get(
                f"https://api.hivexplorer.com/get_ops_in_block?block_num={block_num}"
            ).json()

            # Обновляем кеш
            cached_data.update({
                "current_block": current_block,
                "latest_blocks": latest_blocks,
                "transactions": transactions["ops"]
            })

        except Exception as e:
            print(f"Ошибка: {e}")
        
        time.sleep(5)  # Обновляем каждые 5 секунд

# Запускаем фоновый поток для обновления данных
Thread(target=fetch_data, daemon=True).start()

@app.route("/api/block_data")
def block_data():
    return jsonify(cached_data)

if __name__ == "__main__":
    app.run(port=5000)