from flask import Flask, jsonify
import threading
import time  # Добавлено
import requests  # Добавлено
import json

app = Flask(__name__)

# Добавлены настройки
API_URL = "https://api.hive.blog"
UPDATE_INTERVAL = 3

latest_data = {
    "block": None,
    "transactions": [],
    "stats": {}
}

def get_latest_block():
    """Получение последнего блока"""
    try:
        response = requests.post(
            API_URL,
            json={
                "jsonrpc": "2.0",
                "method": "condenser_api.get_dynamic_global_properties",
                "id": 1
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        
        if "result" not in data:
            return None
            
        last_block_num = data["result"]["last_irreversible_block_num"]
        
        # Теперь получаем сам блок
        response = requests.post(
            API_URL,
            json={
                "jsonrpc": "2.0",
                "method": "condenser_api.get_block",
                "params": [last_block_num],
                "id": 1
            },
            timeout=10
        )
        return response.json().get("result")
        
    except Exception as e:
        print(f"Error getting block: {e}")
        return None

def analyze_block(block):
    if not block:
        return {}
    
    op_stats = {}
    for tx in block.get("transactions", []):
        for op in tx.get("operations", []):
            op_type = op[0]  # В Hive операции в формате ["type", {data}]
            op_stats[op_type] = op_stats.get(op_type, 0) + 1
    
    return {
        "block_num": block.get("block_id", "N/A"),  # Изменено с block_num на block_id
        "witness": block.get("witness", "N/A"),
        "tx_count": len(block.get("transactions", [])),
        "op_stats": op_stats
    }

def background_monitor():
    """Фоновая задача для обновления данных"""
    while True:
        block = get_latest_block()
        if block:
            latest_data["block"] = {
                "number": block.get("block_id", "N/A"),  # Используем block_id
                "witness": block.get("witness", "N/A"),
                "timestamp": block.get("timestamp", "N/A")
            }
            
            # Анализ транзакций
            ops = []
            for tx in block.get("transactions", []):
                for op in tx.get("operations", []):
                    ops.append(op)
            
            latest_data["transactions"] = ops
            latest_data["stats"] = analyze_block(block)
        
        time.sleep(UPDATE_INTERVAL)

@app.route('/api/latest')
def get_latest():
    return jsonify(latest_data)

if __name__ == "__main__":
    # Запуск фонового потока
    monitor_thread = threading.Thread(target=background_monitor)
    monitor_thread.daemon = True
    monitor_thread.start()
    
    # Запуск веб-сервера
    app.run(port=5000, debug=True)  # Добавлен debug=True для отладки