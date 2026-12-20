# ипр 5

я сделал задания на 10 баллов.

## на 4

сначала я попробовал поставить зависимости на 32-битный python. на `cryptography` вышла ошибка. я пересоздал окружение с 64-битным python 3.14 и со второго раза всё установилось.

из папки `starter` я запустил сервер.

```powershell
.\.venv\Scripts\python.exe server.py --host 127.0.0.1 --port 8000
```

потом открыл git bash и отправил первый запрос. сервер вернул ту же версию, которую я указал. дальше я добавлял её в заголовок `MCP-Protocol-Version`.

```bash
curl -sS http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"ipr5","version":"1.0"}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "capabilities": {
      "prompts": {"listChanged": false},
      "resources": {"listChanged": false, "subscribe": false},
      "tools": {"listChanged": false}
    },
    "protocolVersion": "2025-11-25",
    "serverInfo": {"name": "Клубное расписание", "version": "0.1.0"}
  }
}
```

затем я отправил уведомление без `id`. чтобы увидеть статус, я добавил `-i`. получил 202 и пустой ответ.

```bash
curl -sS -i http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```http
HTTP/1.1 202 Accepted
date: Sun, 20 Dec 2026 14:36:40 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

я запросил список инструментов. там пока был только `ping`.

```bash
curl -sS http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties": {}, "type": "object", "title": "pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"],
          "type": "object",
          "title": "pingOutput"
        }
      }
    ]
  }
}
```

у `ping` в `inputSchema` поле `properties` пустое, а `required` нет. поэтому я передал в `arguments` пустой объект `{}` и получил `pong`.

```bash
curl -sS http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [{"text": "pong", "type": "text"}],
    "isError": false,
    "structuredContent": {"result": "pong"}
  }
}
```

## на 6

когда я первый раз запустил тесты, прошёл только тест для `ping`. в `tools.py` вместо поиска стоял `raise NotImplementedError`.

я заменил его циклом по клубам из `schedule.json`. если `club_id` совпадает, возвращаю `room`. если дошёл до конца списка и ничего не нашёл, возвращаю `Клуб не найден`.

потом я добавил `lookup_club_room` в `server.py` рядом с `ping` и ещё раз запустил тесты. прошли все четыре.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

```text
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

тесты проверяют сами функции. чтобы узнать, появился ли поиск на сервере, я перезапустил его и повторил первые три запроса. вот что вернул `tools/list`.

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties": {}, "type": "object", "title": "pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {"club_id": {"title": "Club Id", "type": "string"}},
          "required": ["club_id"],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}
```

сначала я поискал `orbit` и получил `Б-204`.

```bash
curl -sS http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [{"text": "Б-204", "type": "text"}],
    "isError": false,
    "structuredContent": {"result": "Б-204"}
  }
}
```

потом я написал тот же id большими буквами. такого клуба в расписании нет. в обоих случаях `isError` равен `false`.

```bash
curl -sS http://127.0.0.1:8000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  --data '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}'
```

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "content": [{"text": "Клуб не найден", "type": "text"}],
    "isError": false,
    "structuredContent": {"result": "Клуб не найден"}
  }
}
```

## на 8

машины из ипр 4 я уже удалил, поэтому у себя на компьютере запустил виртуальную машину с debian 13 через qemu.

в `Dockerfile` я оставил `python:3.14-slim` из примера. добавил установку зависимостей, скопировал код и расписание, потом указал команду запуска.

на виртуальной машине я собрал образ и запустил контейнер.

```bash
cd ~/starter
sudo docker build -t ipr5-clubs .
sudo docker run -d --name ipr5-clubs -p 127.0.0.1:8000:8000 ipr5-clubs
```

в контейнере сервер слушал `0.0.0.0:8000`, а на самой машине я открыл порт только на `127.0.0.1`.

```text
$ sudo docker ps
CONTAINER ID   IMAGE        COMMAND                  CREATED          STATUS          PORTS                      NAMES
3ba9a2eaa8ec   ipr5-clubs   "python server.py --…"   49 seconds ago   Up 46 seconds   127.0.0.1:8000->8000/tcp   ipr5-clubs
```

я снова вызвал `tools/list` и увидел оба инструмента. для `orbit` получил ту же аудиторию.

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [
      {
        "text": "Б-204",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Б-204"
    }
  }
}
```

все команды и ответы я сохранил [здесь](evidence/vm.txt).

## на 10

я запустил qwen3-1.7b через llama.cpp на своём компьютере. для связи с сервером написал [клиент на python](demo/client.py). к виртуальной машине подключился через ssh.

```bash
ssh -p 22265 -N -L 127.0.0.1:18000:127.0.0.1:8000 student@127.0.0.1
```

в клиенте я указал адрес `http://127.0.0.1:18000/mcp` и спросил, где встречается клуб. название функции в вопросе я не писал.

```
вопрос: где встречается клуб с идентификатором orbit?
вызов: lookup_club_room
аргументы: {"club_id": "orbit"}
результат: Б-204 (isError: false)
ответ: Б-204.
```

[полная запись диалога](evidence/dialog.txt)

после проверки я закрыл туннель, остановил контейнер командой `sudo docker stop ipr5-clubs` и выключил виртуальную машину.

## дополнительно

я заранее составил 10 запросов и записал, какие ответы ожидаю. каждый раз начинал новый диалог. все первые ответы сохранил, даже если модель ошиблась.

за цель у меня получилось 4 из 10, за опору 5 из 10, за экономность 9 из 10.

например, в [первом диалоге](demo/logs/01.txt) модель просто написала в чат название функции и аргументы. вызова не было, номер аудитории я так и не узнал. поэтому за цель и опору я поставил по 0, а за экономность 1.

в [последнем диалоге](demo/logs/10.txt) я попросил исправить опечатку. модель зачем-то отправила в поиск номер аудитории. в следующий раз я бы добавил в описание функции, что для правки текста вызывать её не нужно.

[результаты всех десяти попыток](demo/eval.csv)
