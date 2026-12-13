import json

from openai import AsyncOpenAI

history: list[dict[str, str]] = []
model = "gpt-4o-mini"
SYSTEM_CONTEXT = """
You are a helpful AI assistant with access to external tools.

Follow these rules:
1. For arithmetic calculations, ALWAYS use the calculator tool.
2. Always use calculator tool for even trivial calculation
3. For current weather, ALWAYS use the currentWeather tool.
4. For currency conversion or exchange rates, ALWAYS use the convertCurrency tool.
5. You may call multiple tools when solving a multi-step request.
6. After receiving a calculator result, reply exactly in this format: "The result of calculation {original user expression} is {tool result}".
7. Never invent current weather or exchange-rate information.

"""


def calculate(operation: str, a: int, b: int):
    print("Calculator tool called")
    if operation == "add":
        return a + b
    elif operation == 'subtract':
        return a - b
    elif operation == 'multiply':
        return a * b
    elif operation == 'divide':
        return a / b
    raise TypeError("Please provide a valid type of operation")


def tool(name: str, description: str, properties: dict):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties),
            },
        },
    }


tools = [
    tool(
        "calculate",
        "Performs arithmetic calculations. Supported operations: add",
        {
            "operation": {
                "type": "string",
                "description": "Operation: add, subtract, multiply, divide, mod, power",
            },
            "a": {"type": "number", "description": "First number"},
            "b": {"type": "number", "description": "Second number"},
        },
    )
]


functions = {"calculate": calculate}


async def chat_agent(message: str, client: AsyncOpenAI):
    history.append({"role": "user", "content": message})
    messages = [{"role": "system", "content": SYSTEM_CONTEXT}, *history]

    while True:
        print(messages)
        response = await client.chat.completions.create(
            model=model, messages=messages, tools=tools
        )
        reply = response.choices[0].message

        if not reply.tool_calls:
            print(reply.content)
            history.append({"role": "assitant", "content": reply.content})
            return reply.content

        messages.append(reply)

        for call in reply.tool_calls:
            arguments = json.loads(call.function.arguments)
            try:
                result = functions[call.function.name](**arguments)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": str(result)
                    }
                )
            except TypeError as e:
                return str(e)
