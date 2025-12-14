from flask import Flask, render_template
import json
from datetime import datetime
import os
import threading
import time

app = Flask(__name__)

# Конфигурация
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hive_blocks.log")
REFRESH_INTERVAL = 10  # секунд

class BlockData:
    def __init__(self):
        self.blocks = []
        self.stats = {
            'total_blocks': 0,
            'active_witnesses': set(),
            'total_txs': 0,
            'op_types': {}
        }
        self.last_update = None

    def update(self):
        """Обновление данных из лог-файла"""
        try:
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                new_blocks = []
                for line in f:
                    try:
                        block = json.loads(line.strip())
                        new_blocks.append(block)
                        
                        # Обновляем статистику
                        self.stats['active_witnesses'].add(block.get('witness'))
                        self.stats['total_txs'] += block.get('tx_count', 0)
                        
                        # Анализ операций (если есть в логе)
                        if 'op_stats' in block:
                            for op_type, count in block['op_stats'].items():
                                self.stats['op_types'][op_type] = self.stats['op_types'].get(op_type, 0) + count
                    
                    except json.JSONDecodeError:
                        continue
                
                self.blocks = new_blocks[-100:][::-1]  # Последние 100 блоков
                self.stats['total_blocks'] = len(self.blocks)
                self.stats['active_witnesses'] = len(self.stats['active_witnesses'])
                self.last_update = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
        except FileNotFoundError:
            print("Лог-файл не найден, создаем новый...")
            open(LOG_FILE, 'w').close()

# Глобальный объект данных
block_data = BlockData()

def background_updater():
    """Фоновая задача для обновления данных"""
    while True:
        block_data.update()
        time.sleep(REFRESH_INTERVAL)

@app.route('/')
def dashboard():
    return render_template('dashboard.html',
                         blocks=block_data.blocks,
                         stats=block_data.stats,
                         last_update=block_data.last_update)

@app.route('/data')
def json_data():
    """JSON API для AJAX-запросов"""
    return {
        'blocks': block_data.blocks[:20],  # Только последние 20 для производительности
        'stats': block_data.stats,
        'last_update': block_data.last_update
    }
@app.route('/')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    monitor_thread = threading.Thread(target=background_updater)
    monitor_thread.daemon = True
    monitor_thread.start()
    app.run(port=5000, debug=True)