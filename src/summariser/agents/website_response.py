import json
from pathlib import Path

from openai import AsyncOpenAI

website_workspace = Path("generated-sites").resolve()

WEBSITE_SYSTEM_PROMPT = """You are an expert frontend website developer.

Your job is to create complete static websites using the available tools.

Follow these rules:
1. Create a separate directory for every website.
2. Create index.html.
3. Create style.css.
4. Create script.js when JavaScript is useful.
5. Build modern, beautiful and responsive websites.
6. Use only HTML, CSS and vanilla JavaScript.
7. Do not just return website code in your response. Actually create the files using tools.
8. After creating the website, list the project files.
9. Read important files again if needed and fix obvious problems.
10. Finish only when the complete website has been created."""

history = []


def safe_path(relative_path):
    resolved = (website_workspace / relative_path).resolve()
    if resolved != website_workspace and website_workspace not in resolved.parents:
        raise ValueError("Access outside generated-sites is not allowed")
    return resolved


def create_directory(path):
    try:
        safe_path(path).mkdir(parents=True, exist_ok=True)
        return f"Directory created successfully: {path}"
    except OSError as error:
        return f"Failed to create directory: {error}"


def write_file(path, content):
    try:
        file = safe_path(path)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")
        return f"File written successfully: {path}"
    except OSError as error:
        return f"Failed to write file: {error}"


def read_file(path):
    try:
        return safe_path(path).read_text(encoding="utf-8")
    except OSError as error:
        return f"Failed to read file: {error}"


def list_files(path):
    try:
        directory = safe_path(path)
        if not directory.exists():
            return f"Directory does not exist: {path}"

        return "\n".join(
            str(item.relative_to(website_workspace))
            for item in directory.rglob("*")
        )
    except OSError as error:
        return f"Failed to list files: {error}"


def tool(name: str, description: str, properties: dict):
    return {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties),
        },
        "strict": False,
    }


WEBSITE_TOOLS = [
    tool(
        "createDirectory",
        "Creates a new directory inside the website workspace.",
        {
            "path": {
                "type": "string",
                "description": "Relative directory path, for example brewlab",
            },
        },
    ),
    tool(
        "writeFile",
        "Creates or overwrites a text file inside the website workspace. "
        "Use this to create HTML, CSS and JavaScript files.",
        {
            "path": {
                "type": "string",
                "description": "Relative file path, for example brewlab/index.html",
            },
            "content": {
                "type": "string",
                "description": "Complete content that should be written into the file",
            },
        },
    ),
    tool(
        "readFile",
        "Reads the contents of an existing file from the website workspace.",
        {
            "path": {
                "type": "string",
                "description": "Relative file path",
            },
        },
    ),
    tool(
        "listFiles",
        "Lists all files and directories inside a website project.",
        {
            "path": {
                "type": "string",
                "description": "Relative directory path, for example brewlab",
            },
        },
    ),
]

model = "gpt-6-luna"

functions = {
    "createDirectory": create_directory,
    "writeFile": write_file,
    "readFile": read_file,
    "listFiles": list_files,
}


async def website_agent(message: str, client: AsyncOpenAI):
    history.append({"role": "user", "content": message})

    while True:
        response = await client.responses.create(
            model=model,
            instructions=WEBSITE_SYSTEM_PROMPT,
            input=history,
            tools=WEBSITE_TOOLS,
            store=False,
        )

        # Preserve the model's output items for the next request.
        history.extend(response.output)

        function_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        if not function_calls:
            return response.output_text

        for call in function_calls:
            function = functions.get(call.name)
            if function is None:
                raise ValueError(f"Unknown tool: {call.name}")

            arguments = json.loads(call.arguments)
            result = function(**arguments)

            history.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result if isinstance(result, str) else json.dumps(result),
            })