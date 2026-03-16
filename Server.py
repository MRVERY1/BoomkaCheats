import threading
import io
import random
import string
from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
import colorama
from colorama import Fore, Style

# Инициализация цветной консоли
colorama.init()

app = Flask(__name__, template_folder='templates')

# Глобальное хранилище сообщений чата
chat_messages = [
    {"user": "System", "text": "Сервер BoomKa.QE успешно запущен.", "time": "00:00", "role": "sys"}
]

# Статистика проекта
STATUS_DATA = {
    "version": "2.1.0",
    "status": "Undetected",
    "users_online": 1247,
    "dev": "Kostyan"
}

def log_event(event_type, message):
    """Красивое логирование в консоль"""
    time_str = datetime.now().strftime("%H:%M:%S")
    print(f"{Fore.CYAN}[{time_str}]{Style.RESET_ALL} {Fore.MAGENTA}[{event_type}]{Style.RESET_ALL} {message}")

def console_listener():
    """Поток для чтения твоих сообщений из консоли"""
    while True:
        try:
            text = input()
            if text:
                new_msg = {
                    "user": "DEVELOPER",
                    "text": text,
                    "time": datetime.now().strftime("%H:%M"),
                    "role": "admin"
                }
                chat_messages.append(new_msg)
                if len(chat_messages) > 20: chat_messages.pop(1)
                log_event("ADMIN_SEND", f"{Fore.RED}Сообщение отправлено в чат!{Style.RESET_ALL}")
        except EOFError:
            break

# Запуск фонового потока для админ-панели
threading.Thread(target=console_listener, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html', data=STATUS_DATA, messages=chat_messages)

@app.route('/download')
def download():
    """Генерация файла 1 КБ со случайным именем"""
    # Создаем случайное имя: BoomKa_XXXXXX.exe
    random_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    filename = f"BoomKa_Setup_{random_id}.exe"
    
    # Генерируем 1 КБ данных (пустые байты) в памяти
    buffer = io.BytesIO()
    buffer.write(b"\x00" * 1024) 
    buffer.seek(0)
    
    log_event("DOWNLOAD", f"{Fore.YELLOW}Пользователь {request.remote_addr} скачал {filename}{Style.RESET_ALL}")
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype='application/octet-stream'
    )

@app.route('/send_message', methods=['POST'])
def send_message():
    """Обработка сообщений от обычных пользователей"""
    data = request.json
    username = data.get('username', 'User')
    text = data.get('text', '')
    if text:
        new_msg = {
            "user": username,
            "text": text,
            "time": datetime.now().strftime("%H:%M"),
            "role": "user"
        }
        chat_messages.append(new_msg)
        if len(chat_messages) > 20: chat_messages.pop(1)
        log_event("CHAT", f"{Fore.YELLOW}{username}{Style.RESET_ALL}: {text}")
        return jsonify({"status": "ok"})
    return jsonify({"status": "error"}), 400

if __name__ == '__main__':
    print(f"{Fore.GREEN}========================================")
    print(f"   BOOMKA.QE ADMIN PANEL ACTIVE")
    print(f"   Адрес: http://127.0.0.1:5000")
    print(f"   Просто пиши в консоль, чтобы отправить в чат")
    print(f"========================================{Style.RESET_ALL}")
    app.run(debug=True, use_reloader=False, port=5000)