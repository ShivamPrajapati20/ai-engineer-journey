"""Task 3: the tool-calling loop, traced message by message.

    python labs/d32-tools/trace_weather.py
"""
import json

from client import MODEL, OUT, client

tools = [{
    "name": "get_weather",
    "description": "Get the current weather for a city.",
    "input_schema": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name, e.g. Houston"}},
        "required": ["city"],
    },
}]


def get_weather(city: str) -> dict:
    return {"city": city, "temp_f": 68, "condition": "Partly cloudy"}   # fake data for the trace


trace = []
messages = [{"role": "user", "content": "Should I take a jacket in Houston today?"}]
trace.append({"step": "1. user -> model (question + tool list)", "payload": messages[0]})

resp = client.messages.create(model=MODEL, max_tokens=400, tools=tools, messages=messages)
blocks = [b.model_dump(exclude_none=True) for b in resp.content]
trace.append({"step": f"2. model -> app (stop_reason={resp.stop_reason})", "payload": blocks})

tool_use = next(b for b in resp.content if b.type == "tool_use")
result = get_weather(**tool_use.input)                     # OUR code runs the tool, not the model
messages += [
    {"role": "assistant", "content": blocks},
    {"role": "user", "content": [{"type": "tool_result", "tool_use_id": tool_use.id,
                                  "content": json.dumps(result)}]},
]
trace.append({"step": "3. app -> model (tool_result)", "payload": messages[-1]})

final = client.messages.create(model=MODEL, max_tokens=400, tools=tools, messages=messages)
trace.append({"step": f"4. model -> user (stop_reason={final.stop_reason})",
              "payload": [b.model_dump(exclude_none=True) for b in final.content]})

for t in trace:
    print(f"\n=== {t['step']} ===\n{json.dumps(t['payload'], indent=2, default=str)[:700]}")
(OUT / "trace.json").write_text(json.dumps(trace, indent=2, default=str), encoding="utf-8")
print("\nSaved trace.json")
