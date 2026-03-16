"""
Запуск Streamlit с исправлением проблемы SSL на OneDrive
"""
import os
import sys
import subprocess

# Отключаем logkey для избежания проблем с правами доступа на OneDrive
os.environ['SSLKEYLOGFILE'] = ''

# Запускаем Streamlit
if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], cwd=os.path.dirname(os.path.abspath(__file__)))

