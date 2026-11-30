# MCP Live Demo: Closed-Loop AI Agent

A small Flask web app that shows how an AI agent uses the **Model Context Protocol (MCP)**. Claude discovers tools from an MCP server, calls them in a loop, and each step is streamed live to the browser.

Built for the MFCML course at FAU Erlangen-Nürnberg (final presentation, June 2026). The demo frames an agent as a closed-loop control system: the LLM is the controller, tool calls are actions, tool results are observations, and the loop stops when the question is answered.

![Multi-step run](docs/screenshot-multi-step.png)

## How it works

1. The Flask backend starts an MCP server (`server.py`) over stdio.
2. It discovers the server's tools and passes them to Claude (Haiku 4.5) as tool definitions.
3. Claude decides which tool to call. The backend executes it through MCP and returns the result to Claude.
4. This repeats until Claude no longer needs tools and gives the final answer.
5. Every step (tool discovery, action, observation, answer) is streamed to the UI with Server-Sent Events.

## Tools

| Tool | What it does |
|------|--------------|
| `calculate` | Basic arithmetic (add, subtract, multiply, divide) |
| `convert_temperature` | Celsius / Fahrenheit conversion |
| `get_weather` | Returns weather for a city |

## Screenshots

| Start | Single tool call | Multiple tool calls |
|-------|------------------|---------------------|
| ![Start](docs/screenshot-start.png) | ![Single](docs/screenshot-single.png) | ![Multi](docs/screenshot-multi-step.png) |

## Tech stack

Python, Flask, Anthropic API (Claude Haiku 4.5), MCP Python SDK, Server-Sent Events, HTML/CSS/JavaScript

## Project structure

```
├── app.py              # Flask app, agent loop, SSE streaming
├── server.py           # MCP server with the tools
├── templates/
│   └── index.html      # Live UI
├── docs/               # Screenshots
└── requirements.txt
```

## Run it locally

You need Python 3.10+ and an [Anthropic API key](https://console.anthropic.com/).

```bash
git clone https://github.com/madhireddy91/mcp-agent-demo.git
cd mcp-agent-demo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"
python app.py
```

Open http://localhost:5000 and pick a preset question or type your own.

## Example questions

- What is 47 multiplied by 23?
- Convert 18 degrees Celsius to Fahrenheit.
- What is the weather in Erlangen? Also what is 100 divided by 4? (Claude calls two tools in one run.)

## Possible improvements

- Replace the polling loop in the SSE endpoint with a queue
- Add error handling so failed runs show a message in the UI
- Add more tools, for example web search or a database lookup

## Author

Umadevi Maddireddy
