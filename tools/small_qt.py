"""Оставляет в сборке Qt для Windows только обычную версию без отладочных данных.

Вместе с отладочной Qt не помещается на диск машины GitHub, а моду она не нужна.
"""
import sys
path = sys.argv[1]
text = open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
start = text.index("stage('qt_' + qt,")
end = text.index('\n""")\n', start)
part = text[start:end]
for old, new in (
        ('SET CONFIGURATIONS=-debug-and-release\n', 'SET CONFIGURATIONS=-release\n'),
        ('        -force-debug-info ^\n', ''),
        ('    cmake --build . --config Debug\n    cmake --install . --config Debug\n', '')):
    if part.count(old) != 1:
        sys.exit('prepare.py изменился, не нашёл: ' + old)
    part = part.replace(old, new)
open(path, 'w', encoding='utf-8', newline='\n').write(text[:start] + part + text[end:])
