import os
import asyncio
import json
import threading
import anthropic
from flask import Flask, render_template, request, Response, stream_with_context
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

app = Flask(__name__)

API_KEY = os.environ["ANTHROPIC_API_KEY"]

PRESET_QUESTIONS = [
    "What is 47 multiplied by 23?",
    "Convert 18 degrees Celsius to Fahrenheit.",
    "What is the weather in Erlangen? Also what is 100 divided by 4?",
]


def sse(event, data):
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def run_agent_stream(question, send):
    send(sse("status", {"msg": "Connecting to MCP server..."}))
    server_params = StdioServerParameters(command="python", args=["server.py"])
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            send(
                sse(
                    "tools",
                    {
                        "tools": [
                            {"name": t.name, "description": t.description}
                            for t in tools_result.tools
                        ]
                    },
                )
            )
            anthropic_tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.inputSchema,
                }
                for t in tools_result.tools
            ]
            send(sse("status", {"msg": "Sending question to Claude (LLM)..."}))
            client = anthropic.Anthropic(api_key=API_KEY)
            messages = [{"role": "user", "content": question}]

            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=1024,
                tools=anthropic_tools,
                messages=messages,
            )

            step = 1
            while response.stop_reason == "tool_use":
                # Collect ALL tool use blocks in this response
                tool_use_blocks = [b for b in response.content if b.type == "tool_use"]

                # Add assistant message with full response content
                messages.append({"role": "assistant", "content": response.content})

                # Process each tool call and collect all results
                tool_results = []
                for tool_block in tool_use_blocks:
                    tool_name = tool_block.name
                    tool_input = tool_block.input

                    send(
                        sse(
                            "loop_step",
                            {
                                "step": step,
                                "action": tool_name,
                                "input": tool_input,
                                "phase": "calling",
                            },
                        )
                    )

                    tool_result = await session.call_tool(tool_name, tool_input)
                    result_text = tool_result.content[0].text

                    send(
                        sse(
                            "loop_step",
                            {
                                "step": step,
                                "action": tool_name,
                                "input": tool_input,
                                "observation": result_text,
                                "phase": "done",
                            },
                        )
                    )

                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_block.id,
                            "content": result_text,
                        }
                    )
                    step += 1

                # Add ALL tool results in one user message
                messages.append({"role": "user", "content": tool_results})

                response = client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=1024,
                    tools=anthropic_tools,
                    messages=messages,
                )

            final = next(b.text for b in response.content if hasattr(b, "text"))
            send(sse("answer", {"text": final}))


@app.route("/")
def index():
    return render_template("index.html", presets=PRESET_QUESTIONS)


@app.route("/run")
def run():
    question = request.args.get("q", "").strip()
    if not question:
        return "No question provided", 400
    queue = []
    done = threading.Event()

    def send(event_str):
        queue.append(event_str)

    def background():
        asyncio.run(run_agent_stream(question, send))
        done.set()

    threading.Thread(target=background, daemon=True).start()

    def generate():
        sent = 0
        while not done.is_set() or sent < len(queue):
            while sent < len(queue):
                yield queue[sent]
                sent += 1
            import time

            time.sleep(1.5)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    print("\n✅ MCP Demo UI running → open http://localhost:5000\n")
    app.run(debug=False, threaded=True)
