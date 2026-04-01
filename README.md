# 🌤️ Weather AI Agent

A minimal AI agent built with **GPT-4o** and **chain-of-thought reasoning** that answers weather queries in natural language — using a structured `START → PLAN → TOOL → OBSERVE → OUTPUT` loop.

---

## ✨ Features

- 🧠 **Chain-of-thought reasoning** — the agent plans before acting
- 🔧 **Tool use** — calls a live weather API when needed
- 📐 **Structured outputs** — uses Pydantic to enforce strict JSON from the model
- 🔁 **Agentic loop** — keeps reasoning until it has a confident answer

---

## 🏗️ How It Works

The agent follows a strict step-by-step reasoning pattern:

```
You ──► START ──► PLAN ──► TOOL call
                              │
                         OBSERVE result
                              │
                           OUTPUT ──► You
```

Each step is a structured JSON object validated by Pydantic. The model never jumps ahead — it waits for tool results before forming its final answer.

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/ihijazi313/weather-agent.git
cd weather-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

```bash
cp .env.example .env
# Then open .env and paste your OpenAI API key
```

### 5. Run the agent

```bash
python agent.py
```

---

## 💬 Example Interaction

```
You: What's the weather like in Karachi?

🧠 [START]: I need to find the weather in Karachi.
🧠 [PLAN]:  I'll use the get_weather tool to fetch the weather.
🔧 Calling tool `get_weather` with input: Karachi
📦 Tool result: The weather in Karachi is Partly cloudy +32°C

🤖 Agent: The weather in Karachi is partly cloudy with a temperature of 32°C.
```

---

## 🧩 Project Structure

```
weather-agent/
├── agent.py           # Main agent loop and tool definitions
├── requirements.txt   # Python dependencies
├── .env.example       # Template for environment variables
├── .gitignore
└── README.md
```

---

## 🛠️ Adding New Tools

1. Define your function in `agent.py`:

   ```python
   def my_tool(input: str) -> str:
       ...
   ```

2. Register it in the `available_tools` dict:

   ```python
   available_tools = {
       "get_weather": get_weather,
       "my_tool": my_tool,       # ← add here
   }
   ```

3. Describe it in the `SYSTEM_PROMPT` so the model knows it exists.

---

## 📦 Dependencies

| Package         | Purpose                             |
| --------------- | ----------------------------------- |
| `openai`        | GPT-4o API + structured outputs     |
| `python-dotenv` | Load API key from `.env`            |
| `requests`      | Fetch weather from wttr.in          |
| `pydantic`      | Validate structured model responses |

---

## 📄 License

MIT — free to use, modify, and share.
