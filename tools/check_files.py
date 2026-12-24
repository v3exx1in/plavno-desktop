"""Компилирует только файлы, которых касаются правки: ошибки видны за минуты.

Сначала запускаются генераторы (стили, языки, схема), потом каждый проект
компилирует свои изменённые .cpp без сборки зависимостей и без компоновки.
"""
import glob, os, re, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
root, mod = sys.argv[1], sys.argv[2]
out = os.path.join(root, 'out')
changed = []
for patch, prefix in (('plavno-desktop.patch', ''), ('plavno-lib_ui.patch', 'Telegram/lib_ui/')):
    text = open(os.path.join(mod, patch), encoding='utf-8', errors='replace').read()
    changed += [prefix + p for p in re.findall(r'^\+\+\+ b/(\S+\.cpp)', text, re.M)]
print(len(changed), 'файлов', flush=True)


def norm(p):
    return os.path.normcase(os.path.normpath(p))


wanted = {norm(os.path.join(root, p)) for p in changed}
projects, utility = {}, []
for path in glob.glob(os.path.join(out, '**', '*.vcxproj'), recursive=True):
    text = open(path, encoding='utf-8-sig', errors='replace').read()
    name = os.path.splitext(os.path.basename(path))[0]
    if '<ConfigurationType>Utility' in text:
        if re.search(r'_(lang|scheme|styles|palette|emoji|numbers|midl)$', name):
            utility.append(path)
        continue
    if name.startswith('test_'):
        continue
    files = [f for f in re.findall(r'<ClCompile Include="([^"]+)"', text)]
    mine = [f for f in files if norm(os.path.join(os.path.dirname(path), f)) in wanted]
    if mine:
        projects[path] = mine
common = ['/p:Configuration=Release', '/p:Platform=x64', '/v:minimal', '/nologo', '/m:2']
log = os.path.join(mod, 'errors.txt')
failed = False
for path in sorted(utility):
    print('генератор', os.path.basename(path), flush=True)
    if subprocess.call(['msbuild', path] + common):
        failed = True
errors = []
found = set()
for path, files in projects.items():
    print('проект', os.path.basename(path), len(files), flush=True)
    found |= {norm(os.path.join(os.path.dirname(path), f)) for f in files}
    # Список через переменную среды: в командной строке msbuild делит его по ';'.
    started = time.time()
    code = subprocess.call(['msbuild', path, '/t:ClCompile', '/p:BuildProjectReferences=false',
                            '/flp1:errorsonly;logfile=' + log] + common,
                           env=dict(os.environ, SelectedFiles=';'.join(files)))
    fresh = {os.path.basename(p)[:-4].lower() for p in glob.glob(os.path.join(out, '**', '*.obj'), recursive=True)
             if os.path.getmtime(p) >= started - 2}
    missing = [f for f in files if os.path.splitext(os.path.basename(f))[0].lower() not in fresh]
    print('скомпилировано', len(files) - len(missing), 'из', len(files), flush=True)
    if missing and not code:
        failed = True
        errors.append(' error : не скомпилированы ' + ', '.join(map(os.path.basename, missing)))
    if code:
        failed = True
    if os.path.exists(log):
        errors += open(log, encoding='utf-8', errors='replace').read().splitlines()
lost = [p for p in wanted if p not in found]
print('не нашлись в проектах:', lost)
if failed:
    lines = list(dict.fromkeys(re.sub(r'\s*\[C:.*?\]$', '', l.strip()).replace(root, '')[:400] for l in errors if ' error ' in l or 'error C' in l))
    for i in range(0, min(len(lines), 60), 10):
        part = '\n'.join(lines[i:i + 10]).replace('%', '%25').replace('\n', '%0A')
        print(f'\n::error title=Ошибки {i // 10 + 1}::{part}', flush=True)
    if not lines:
        print('::error::Сбой без ошибок компиляции')
sys.exit(1 if failed else 0)
