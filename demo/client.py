"""Один вопрос к локальной модели через llama.cpp и MCP."""

import asyncio
import json
import sys
from urllib.request import Request, urlopen

from mcp.client import Client


def ask_model(messages, tools):
    data = {
        "model": "Qwen3-1.7B-Q8_0.gguf",
        "messages": messages,
        "tools": tools,
        "temperature": 0,
        "max_tokens": 256,
    }
    request = Request(
        "http://127.0.0.1:18081/v1/chat/completions",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=90) as response:
        return json.load(response)["choices"][0]["message"]


async def chat(question):
    messages = [
        {
            "role": "system",
            "content": (
                "Отвечай кратко на русском языке. Для поиска аудитории используй "
                "инструмент. Передавай идентификатор точно как в вопросе. "
                "Если для поиска не хватает идентификатора, уточни его. "
                "Для редактирования текста поиск не нужен."
            ),
        },
        {"role": "user", "content": question},
    ]
    print("Вопрос:", question)
    async with Client("http://127.0.0.1:18000/mcp") as client:
        available = await client.list_tools()
        tool = next(t for t in available.tools if t.name == "lookup_club_room")
        tools = [{
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema,
            },
        }]
        print("Доступный инструмент:", tool.name)
        for _ in range(5):
            answer = await asyncio.to_thread(ask_model, messages, tools)
            messages.append(answer)
            if answer.get("content"):
                print("Ассистент:", answer["content"].strip())
            if not answer.get("tool_calls"):
                return
            for call in answer["tool_calls"]:
                function = call["function"]
                print("Вызов:", function["name"])
                print("Аргументы:", function["arguments"])
                if function["name"] != tool.name:
                    raise ValueError("Неизвестный инструмент")
                args = json.loads(function["arguments"])
                result = await client.call_tool(function["name"], args)
                print("Результат MCP:", result.model_dump_json(by_alias=True, exclude_none=True))
                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": result.content[0].text,
                })
        raise RuntimeError("Модель не завершила ответ за пять шагов")


if __name__ == "__main__":
    asyncio.run(chat(sys.argv[1]))
