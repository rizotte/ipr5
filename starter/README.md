я запускал сервер на windows с 64-битным python 3.14. вот команды для запуска из корня проекта в powershell.

```powershell
cd starter
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe server.py --host 127.0.0.1 --port 8000
```

ещё я проверил запуск через docker. для этого надо сначала остановить сервер, чтобы освободить порт 8000, и выполнить эти команды в папке `starter`.

```bash
docker build -t ipr5-clubs .
docker run --rm -p 127.0.0.1:8000:8000 ipr5-clubs
```

запросы я отправлял на `http://127.0.0.1:8000/mcp`.
