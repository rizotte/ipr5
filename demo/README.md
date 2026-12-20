я запустил сервер в docker на виртуальной машине. в qemu я перенаправил порт 22265 на порт 22 виртуальной машины. потом открыл ssh-туннель.

```bash
ssh -p 22265 -N -L 127.0.0.1:18000:127.0.0.1:8000 student@127.0.0.1
```

для модели я скачал [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13548) и [qwen3-1.7b](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/tree/main). саму модель я запускал на компьютере.

```powershell
.\llama\llama-server.exe -m Qwen3-1.7B-Q8_0.gguf --host 127.0.0.1 --port 18081 --jinja --reasoning off --no-webui -c 4096 -np 1 -t 4
```

потом я открыл ещё одно окно powershell в папке проекта и задал вопрос.

```powershell
.\starter\.venv\Scripts\python.exe demo/client.py "Где встречается клуб с идентификатором orbit?"
```

в `client.py` я оставил только поиск аудитории. температуру поставил 0, ответ ограничил 256 токенами.
