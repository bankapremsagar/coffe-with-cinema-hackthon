import requests

base = 'http://127.0.0.1:5000'

s = requests.Session()

def fetch(path, label):
    try:
        r = s.get(base + path, timeout=5)
        print(f"--- {label} {path} {r.status_code} ---")
        print(r.text[:2000])
    except Exception as e:
        print(f"--- {label} {path} ERROR ---")
        print(e)

fetch('/', 'ROOT')
fetch('/dashboard', 'DASH_BEFORE')

try:
    r = s.post(base + '/login', data={'username': 'tester'}, timeout=5)
    print('\n--- LOGIN ---')
    print(r.status_code, r.text)
except Exception as e:
    print('\n--- LOGIN ERROR ---')
    print(e)

fetch('/dashboard', 'DASH_AFTER')
