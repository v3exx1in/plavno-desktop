"""Компилирует Telegram и следит за диском и памятью.

Потоков мало: иначе на машине GitHub кончается память, файл подкачки растёт
и занимает весь диск. Если ресурсов всё же не хватило, вторая попытка
продолжает с места остановки: готовые части MSBuild не пересобирает.
"""
import ctypes, os, re, shutil, subprocess, sys, threading, time
# На машине GitHub вывод по умолчанию в cp1252: русская строка роняла скрипт.
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
folder, log = sys.argv[1], sys.argv[2]
command = sys.argv[3:] or ['cmake', '--build', 'out', '--config', 'Release', '--target', 'Telegram', '--parallel', '2',
                           '--', '/v:minimal', '/flp1:errorsonly;logfile=' + log]
SCARCE = re.compile(r'C1060|C1076|C3859|C1085|C1088|D8040|C1002|LNK1102|LNK1180|No space left|not enough space')


class Memory(ctypes.Structure):
    _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in ('total', 'free', 'commit_total', 'commit_free', 'v1', 'v2', 'v3')]


def say(kind, title, text):
    text = text.replace('%', '%25').replace('\r', '').replace('\n', '%0A')
    sys.stdout.buffer.write(f'\n::{kind} title={title}::{text}\n'.encode('utf-8'))
    sys.stdout.buffer.flush()


samples = []


def sample():
    m = Memory(length=ctypes.sizeof(Memory))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    g = 2 ** 30
    samples.append((time.strftime('%H:%M'), shutil.disk_usage(folder).free / g, m.free / g, m.commit_total / g))


def watch():
    while True:
        sample()
        time.sleep(60)


def usage():
    rows = samples[::max(1, len(samples) // 12)] + samples[-1:]
    return '\n'.join('%s диск %.1f, память %.1f, память с подкачкой %.1f ГБ' % r for r in rows)


threading.Thread(target=watch, daemon=True).start()
first = ''
for attempt in (1, 2):
    code = subprocess.call(command, cwd=folder, stdin=subprocess.DEVNULL)
    sample()
    errors = open(log, encoding='utf-8', errors='replace').read() if os.path.exists(log) else ''
    if code == 0 or not SCARCE.search(errors):
        break
    print('Не хватило памяти или диска, попытка', attempt, flush=True)
    first = errors
    os.environ['_CL_'] = '/MP1'  # Дописывается в конец команды cl и отменяет /MP2.
    time.sleep(20)
size, objects, count = 0, 0, 0
for base, _, files in os.walk(os.path.join(folder, 'out')):
    for f in files:
        try:
            n = os.path.getsize(os.path.join(base, f))
        except OSError:
            continue
        size += n
        if f.endswith('.obj'):
            objects += n
            count += 1
say('notice', 'Расход', usage() + '\nПапка out без сжатия: %.1f ГБ, из них .obj %.1f ГБ (%d шт.), попыток %d' % (size / 2 ** 30, objects / 2 ** 30, count, attempt))
if code:
    lines = list(dict.fromkeys(l.strip()[:500] for l in (errors + '\n' + first).splitlines() if l.strip()))
    say('error', 'Ошибки компиляции', '\n'.join(lines[:50]) or 'в журнале ошибок пусто')
sys.stdout.flush()
os._exit(1 if code else 0)
