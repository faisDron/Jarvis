import speech_recognition as sr
import pygetwindow as gw
import pyttsx3
import datetime
import webbrowser
import os
import time
import threading
import queue
import pyautogui
import urllib.parse
import subprocess


PYCHARM_PATH = r"C:\Program Files\JetBrains\PyCharm 2025.1.1.1\bin\pycharm64.exe"
# =======================
# Очередь и поток для речи
# =======================
speech_queue = queue.Queue()

engine = pyttsx3.init('sapi5')
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

def speech_worker():
    """Поток для последовательной озвучки всех команд"""
    while True:
        text = speech_queue.get()
        if text == "__exit__":
            break
        engine.say(text)
        engine.runAndWait()
        speech_queue.task_done()

# запускаем поток речи
threading.Thread(target=speech_worker, daemon=True).start()

def speak(text):
    """Добавляем текст в очередь для озвучки"""
    print("Джарвис:", text)
    speech_queue.put(text)

# =======================
# Приветствие
# =======================
def wish_me():
    hour = datetime.datetime.now().hour
    if 6 <= hour < 12:
        speak("Доброе утро")
    elif 12 <= hour < 18:
        speak("Добрый день")
    elif 18 <= hour < 23 or 0 <= hour < 6:
        speak("Добрый вечер")
    else:
        speak("Доброй ночи")
    speak("Я ваш голосовой помощник Джарвис. Чем могу помочь?")

# =======================
# Слушаем микрофон
# =======================
def take_command():
    r = sr.Recognizer()
    device_index = 2  # твой рабочий микрофон

    while True:
        try:
            with sr.Microphone(device_index=device_index) as source:
                print("Слушаю...")
                r.adjust_for_ambient_noise(source, duration=0.5)
                audio = r.listen(source, timeout=5, phrase_time_limit=5)
            try:
                query = r.recognize_google(audio, language='ru-RU')
                print("Вы сказали:", query)
                return query.lower()
            except:
                speak("Не понял, повторите")
                return ""
        except:
            print("Микрофон временно недоступен...")
            time.sleep(1)

# =======================
# Управление VPN через bat
# =======================
VPN_BAT_PATH = r"C:\Users\Admin\Desktop\DiscordFix\pre-configs\general v9.2 (SIMPLE FAKE).bat"

def enable_vpn():
    if os.path.exists(VPN_BAT_PATH):
        os.system(f'start "" "{VPN_BAT_PATH}"')
        speak("VPN включен")
    else:
        speak("Файл VPN не найден")

def disable_vpn():
    # Если есть отдельный bat для выключения, укажи путь
    speak("VPN выключить пока нельзя")

# =======================
# Основной цикл
# =======================
def run_jarvis():
    active = True  # Джарвис активен по умолчанию
    speak("Команды: стоп код - остановить, пуск код - продолжить")
    while True:
        query = take_command()
        if not query:
            continue

        # ===== Стоп / Пуск =====
        if any(word in query for word in ["стоп код", "стоп кот", "stopcode"]):
            active = False
            speak("Джарвис остановлен. Говорите 'пуск код' чтобы возобновить")
            continue

        elif any(word in query for word in ["пуск код", "пуск кот"]):
            active = True
            speak("Джарвис снова активен")
            continue

        if not active:
            continue

        # ===== Время =====
        if "время" in query:
            now = datetime.datetime.now()
            hour = now.hour
            minute = now.minute
            speak(f"Сейчас {hour} часов {minute} минут")

        # ===== YouTube =====
        elif "открой youtube" in query:
            webbrowser.open("https://www.youtube.com")
            speak("Открываю YouTube")

        # ===== ВК =====
        elif "открой вк" in query:
            webbrowser.open("https://vk.com/al_feed.php")
            speak("Открываю ВК")

        # ===== ТГ =====
        elif "открой тг" in query:
            webbrowser.open("https://web.telegram.org/k/")
            speak("Открываю ТГ")

        # ===== GPT =====
        elif "открой чат" in query:
            webbrowser.open("https://chatgpt.com/c/69985b43-c694-832a-9f90-1786820eaf3d")
            webbrowser.open("https://chat.deepseek.com/")
            speak("Открываю GPT")

        # ===== Google =====
        elif any(word in query for word in ["открой google", "открой Гугл", "открыть google", "открыть Гугл"]):
            webbrowser.open("https://www.google.com")
            speak("Открываю Google")

        elif "сверни google" in query:
            windows = [w for w in gw.getWindowsWithTitle("Google") if "Google" in w.title]
            if windows:
                windows[0].minimize()
                speak("Google свернут")
            else:
                speak("Окно Google не найдено")

        elif "разверни google" in query:
            windows = [w for w in gw.getWindowsWithTitle("Google") if "Google" in w.title]
            if windows:
                windows[0].maximize()
                speak("Google развернут")
            else:
                speak("Окно Google не найдено")

        elif "закрой google" in query:
            os.system("taskkill /f /im chrome.exe")
            speak("Google закрыт")

        # ===== Перемещение Google =====
        elif ("влево" in query) and ("google" in query or "гугл" in query):
            windows = gw.getWindowsWithTitle("Chrome")
            if windows:
                windows[0].activate()
                time.sleep(0.3)
                pyautogui.hotkey("win", "left")
                speak("Перемещаю Google влево")
            else:
                speak("Chrome не найден")

        elif ("вправо" in query) and ("google" in query or "гугл" in query):
            windows = gw.getWindowsWithTitle("Chrome")
            if windows:
                windows[0].activate()
                time.sleep(0.3)
                pyautogui.hotkey("win", "right")
                speak("Перемещаю Google вправо")
            else:
                speak("Chrome не найден")

        # ===== Поиск =====
        elif "найди" in query:
            search = query.replace("найди", "").strip()
            if search:
                webbrowser.open(f"https://www.google.com/search?q={search}")
                speak(f"Ищу {search}")
            else:
                speak("Что искать?")

        # ===== Блокнот =====
        elif any(word in query for word in ["открой блокнот", "открой блок", "открой бло", "открыть блокнот", "открыть блок", "открыть бло", "Открой Block", "Открыть Block"]):
            os.system("notepad")
            speak("Открываю блокнот")

        elif any(word in query for word in ["сверни блокнот", "сверни блок", "сверни бло", "свернуть блокнот", "свернуть блок", "свернуть бло", "свернуть Block", "сверни Block"]):
            windows = gw.getWindowsWithTitle("Блокнот")
            if windows:
                windows[0].minimize()
                speak("Блокнот свернут")
            else:
                speak("Блокнот не найден")

        elif any(word in query for word in ["разверни блокнот", "разверни блок", "разверни бло", "развернуть блокнот", "развернуть блок", "развернуть бло", "развернуть Block", "разверни Block"]):
            windows = gw.getWindowsWithTitle("Блокнот")
            if windows:
                windows[0].maximize()
                speak("Блокнот развернут")
            else:
                speak("Блокнот не найден")

        elif any(word in query for word in ["закрой блокнот", "закрой блок", "закрой бло", "закрыть блокнот", "закрыть блок", "закрыть бло", "закрыть Block", "закрой Block"]):
            os.system("taskkill /f /im notepad.exe")
            speak("Блокнот закрыт")

        # ===== Перемещение Блокнота =====
        elif ("влево" in query or "влева" in query or "Лего" in query) and ("блокнот" in query or "блок" in query or "Block" in query):
            windows = gw.getWindowsWithTitle("Блокнот")
            if windows:
                windows[0].activate()
                time.sleep(0.3)
                pyautogui.hotkey("win", "left")
                speak("Перемещаю блокнот влево")
            else:
                speak("Блокнот не найден")

        elif ("права" in query or "право" in query) and ("блокнот" in query or "блок" in query or "Block" in query):
            windows = gw.getWindowsWithTitle("Блокнот")
            if windows:
                windows[0].activate()
                time.sleep(0.3)
                pyautogui.hotkey("win", "right")
                speak("Перемещаю блокнот вправо")
            else:
                speak("Блокнот не найден")

        # ===== VPN =====
        elif "включи vpn" in query:
            enable_vpn()

        # ======================
        # Работа с файлами
        # ======================
        elif any(word in query for word in ["открой загрузки", "открыть загрузки", "открой загрузка"]):
            os.startfile("C:\\Users\\Admin\\Downloads")
            speak("Открываю загрузки")

        elif any(word in query for word in ["сверни загрузки", "свернуть загрузки"]):
            windows = [w for w in gw.getAllWindows() if "загруз" in w.title.lower()]
            if windows:
                windows[0].minimize()
                speak("Загрузки свернуты")
            else:
                speak("Папка загрузки не найдена")

        elif any(word in query for word in ["разверни загрузки", "развернуть загрузки"]):
            windows = [w for w in gw.getAllWindows() if "загруз" in w.title.lower()]
            if windows:
                windows[0].maximize()
                speak("Загрузки развернуты")
            else:
                speak("Папка загрузки не найдена")

        elif any(word in query for word in ["закрой загрузки", "закрыть загрузки"]):
            windows = [w for w in gw.getAllWindows() if "загруз" in w.title.lower()]
            if windows:
                windows[0].close()
                speak("Загрузки закрыты")
            else:
                speak("Папка загрузки не найдена")

        # ===== Перемещение папки Загрузки =====
        elif ("влево" in query or "влева" in query or "Лего" in query) and ("загруз" in query or "груз" in query):
            windows = [w for w in gw.getAllWindows() if "загруз" in w.title.lower()]
            if windows:
                windows[0].activate()
                time.sleep(0.3)
                pyautogui.hotkey("win", "left")
                speak("Перемещаю загрузки влево")
            else:
                speak("Папка загрузки не найдена")

        elif ("права" in query or "право" in query) and ("загруз" in query):
            windows = [w for w in gw.getAllWindows() if "загруз" in w.title.lower()]
            if windows:
                windows[0].activate()
                time.sleep(0.3)
                pyautogui.hotkey("win", "right")
                speak("Перемещаю загрузки вправо")
            else:
                speak("Папка загрузки не найдена")

        # ======================
        # Музыка
        # ======================
        # ===== Запуск всей музыки корректно =====
        elif any(word in query for word in ["включи музыку", "запусти музыку", "открой музыку", "включить музыку"]):
            import os

            music_path = "C:\\Users\\Admin\\Music"
            files = []

            for file in os.listdir(music_path):
                if file.lower().endswith((".mp3", ".m4a", ".wav")):
                    files.append(f'"{os.path.join(music_path, file)}"')

            if files:
                os.system("start wmplayer " + " ".join(files))
                speak("Запускаю музыку")
            else:
                speak("В папке нет музыки")

        elif "пауза" in query:
            pyautogui.press("playpause")
            speak("Музыка на паузе")

        elif "далее" in query:
            pyautogui.press("nexttrack")
            speak("Следующий трек")

        elif "закрой музыку" in query:
            os.system("taskkill /f /im wmplayer.exe")
            speak("Музыка закрыта")

        elif "воспроизведи" in query or "продолжи" in query:
            pyautogui.press("playpause")
            speak("Продолжаю воспроизведение")

        # ======================
        # Расширенный поиск
        # ======================
        elif any(word in query for word in ["ютуб", "YouTube"]):

            # Убираем ключевые фразы
            search = query.lower()
            search = search.replace("найди на ютубе", "")
            search = search.replace("включи на ютубе", "")
            search = search.replace("найди в ютубе", "")
            search = search.replace("ютуб", "")
            search = search.strip()

            if search:
                encoded = urllib.parse.quote(search)
                webbrowser.open(f"https://www.youtube.com/results?search_query={encoded}")
                speak(f"Ищу {search} на YouTube")
            else:
                webbrowser.open("https://www.youtube.com")
                speak("Открываю YouTube")

      # ======================
        # Управление громкостью
        # ======================
        elif "громче" in query:
            pyautogui.press("volumeup")
            speak("Делаю громче")

        elif "тише" in query:
            pyautogui.press("volumedown")
            speak("Делаю тише")

        # ======================
        # Калькулятор
        # ======================
        elif "калькулятор" in query.lower():
            subprocess.Popen(r"C:\Windows\System32\calc.exe")
            speak("Открываю калькулятор")

        # ======================
        # PyCharm
        # ======================
        elif any(word in query for word in ["pycharm", "пайчарм", "пичарм", "фарм", "hr", "hrm", "эйчар", "эй чар"]):
            # ===== ОТКРЫТИЕ PyCharm =====
            if any(word in query for word in ["открой", "запусти", "open", "start"]):
                if os.path.exists(PYCHARM_PATH):
                    try:
                        os.startfile(PYCHARM_PATH)
                        speak("Открываю PyCharm")
                    except Exception as e:
                        print("Ошибка запуска:", e)
                        speak("Не удалось открыть PyCharm")
                else:
                    print("Файл не найден:", PYCHARM_PATH)
                    speak("Путь к PyCharm указан неверно")

        # ===== ЗАКРЫТЬ PyCharm =====
        elif any(word in query for word in ["закрой", "закрыть", "выйди", "exit", "close", "kill"]):
            try:
                os.system("taskkill /f /im pycharm64.exe")
                os.system("taskkill /f /im pycharm.exe")
                speak("PyCharm закрыт")
            except:
                speak("Не удалось закрыть PyCharm")

        # ======================
        # Управление системой (Windows)
        # ======================
        elif "выключи компьютер" in query:
            speak("Выключаю компьютер")
            subprocess.run(["shutdown", "/s", "/t", "5"])

        elif "перезагрузи компьютер" in query:
            speak("Перезагружаю компьютер")
            subprocess.run(["shutdown", "/r", "/t", "5"])

        # ===== Выход =====
        elif "пока" in query or "выход" in query:
            speak("До свидания")
            speech_queue.put("__exit__")  # закрываем поток речи
            break

# =======================
# Запуск
# =======================
if __name__ == "__main__":
    wish_me()
    run_jarvis()
