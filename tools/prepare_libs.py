"""Собирает библиотеки, но не дольше заданного времени.

На всё сразу может не хватить лимита GitHub в 6 часов. Готовые библиотеки
prepare.py помечает сам, поэтому следующее задание продолжит с места остановки.
При ошибке конец журнала выводится пометкой: её видно без входа в GitHub.
"""
import collections, os, re, shutil, subprocess, sys, threading
script, minutes = sys.argv[1], int(sys.argv[2])
process = subprocess.Popen(
    ['cmd', '/c', script, 'silent'],
    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
tail = collections.deque(maxlen=60)
errors = collections.deque(maxlen=25)
BAD = re.compile(r'\berror\b|fatal|FAILED|not found|No such file', re.I)


def pump():
    for raw in process.stdout:
        sys.stdout.buffer.write(raw)
        sys.stdout.buffer.flush()
        line = raw.decode('utf-8', 'replace').rstrip()[:300]
        if line:
            tail.append(line)
            if BAD.search(line):
                errors.append(line)


def annotate(title, lines):
    text = '\n'.join(lines).replace('%', '%25').replace('\r', '').replace('\n', '%0A')
    sys.stdout.buffer.write(f'\n::error title={title}::{text}\n'.encode('utf-8'))
    sys.stdout.buffer.flush()


reader = threading.Thread(target=pump, daemon=True)
reader.start()
try:
    code = process.wait(timeout=minutes * 60)
except subprocess.TimeoutExpired:
    subprocess.run(['taskkill', '/F', '/T', '/PID', str(process.pid)])
    code = None
reader.join(30)
if code is None:
    sys.stdout.buffer.write('Время вышло, продолжит следующее задание.\n'.encode('utf-8'))
elif code:
    tail.append('Свободно на диске: %.1f ГБ' % (shutil.disk_usage(os.path.dirname(script)).free / 2**30))
    annotate('Строки с ошибками', errors)
    annotate('Конец журнала', tail)
with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
    f.write('done=%s\n' % ('true' if code == 0 else 'false'))
sys.stdout.flush()
os._exit(code or 0)
