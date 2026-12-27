import importlib, os, subprocess, sys, tempfile, time, shutil
sys.path.insert(0, 'backend')
si = importlib.import_module('services.sidecar_install')
d = tempfile.mkdtemp(); si.get_engines_dir = lambda _d: os.path.join(d, 'engines')
uv = shutil.which('uv'); venv = os.path.join(d, 'v')
env = {**os.environ, 'UV_CACHE_DIR': os.path.join(d, 'c'), 'UV_NO_CONFIG': '1'}
subprocess.run([uv, 'venv', '-q', '--python', '3.11', venv], check=True, env=env)
py = os.path.join(venv, 'Scripts', 'python.exe') if os.name == 'nt' else os.path.join(venv, 'bin', 'python')
argv = [uv, 'pip', 'install', '--python', py, *sys.argv[1:]]
job = si._new_job('proof')
job['_last_run_output'] = ['Downloading torch (1.0GiB)\n']  # as uv leaves it after a drop
t = time.time(); rc = si._install_with_fetched_wheels(job, argv, env)
log = list(job['log'])
print('PROOF rc', rc, round(time.time() - t), 's; uv fetched torch itself:', any('Downloading torch ' in l for l in log), flush=True)
for l in log:
    if l.startswith(('torch:', 'The connection')) or '+ torch==' in l: print('PROOF', l.strip()[:200])
print('PROOF', subprocess.run([py, '-c', 'import torch; print("torch", torch.__version__)'], capture_output=True, text=True, errors='replace').stdout.strip())
shutil.rmtree(d, ignore_errors=True)
