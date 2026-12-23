"""Собирает библиотеки, но не дольше заданного времени.

На всё сразу может не хватить лимита GitHub в 6 часов. Готовые библиотеки
prepare.py помечает сам, поэтому следующее задание продолжит с места остановки.
"""
import os, subprocess, sys
script, minutes = sys.argv[1], int(sys.argv[2])
process = subprocess.Popen(['cmd', '/c', script, 'silent'], stdin=subprocess.DEVNULL)
try:
    code = process.wait(timeout=minutes * 60)
except subprocess.TimeoutExpired:
    subprocess.run(['taskkill', '/F', '/T', '/PID', str(process.pid)])
    print('Время вышло, продолжит следующее задание.')
    code = None
with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
    f.write('done=%s\n' % ('true' if code == 0 else 'false'))
sys.exit(code or 0)
