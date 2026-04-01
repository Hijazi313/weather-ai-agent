from openai import OpenAI
from dotenv import load_dotenv
import requests
import json
from pydantic import BaseModel, Field
from typing import Optional

load_dotenv()

client = OpenAI()

# ──────────────────────────────────────────────
# Tool Definitions
# ──────────────────────────────────────────────

def get_weather(city: str) -> str:
    """Fetch current weather for a given city using wttr.in."""
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)
    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"
    return "Sorry, I can't get the weather for this city."

# Registry of all tools the agent can call
available_tools = {
    "get_weather": get_weather
}

# ──────────────────────────────────────────────
# System Prompt
# ──────────────────────────────────────────────

SYSTEM_PROMPT = """
You are an expert AI Assistant that resolves user queries using a chain-of-thought approach.
You work through the following steps: START → PLAN → (TOOL + OBSERVE)* → OUTPUT.

Steps:
- START   : Acknowledge the user's input.
- PLAN    : Break down what needs to be done (can repeat multiple times).
- TOOL    : Call an available tool when needed.
- OBSERVE : The result returned by the tool (injected externally).
- OUTPUT  : Give the final response to the user.

Rules:
- Strictly follow the JSON output format below.
- Run only ONE step at a time.
- Wait for the OBSERVE step before continuing after a TOOL call.

Output JSON format:
{"step": "START" | "PLAN" | "OUTPUT" | "TOOL", "content": "string", "tool": "string", "input": "string", "output": "string"}

Available tools:
- get_weather(city: str): Takes a city name and returns its current weather.

EXAMPLE:
START: What is the weather like in Faisalabad?
{"step": "START",  "content": "I need to find the weather in Faisalabad."}
{"step": "PLAN",   "content": "I'll use the get_weather tool to fetch the weather."}
{"step": "TOOL",   "tool": "get_weather", "input": "Faisalabad"}
{"step": "OBSERVE","tool": "get_weather", "output": "The weather in Faisalabad is Sunny and 25°C."}
{"step": "OUTPUT", "content": "The weather in Faisalabad is Sunny and 25°C."}
"""

# ──────────────────────────────────────────────
# Structured Output Schema
# ──────────────────────────────────────────────

class AgentOutputFormat(BaseModel):
    step: str = Field(..., description="Current step: START | PLAN | TOOL | OBSERVE | OUTPUT")
    content: Optional[str] = Field(None, description="Agent's reasoning or final answer")
    tool: Optional[str] = Field(None, description="Tool name to call, e.g. get_weather")
    input: Optional[str] = Field(None, description="Input passed to the tool")
    output: Optional[str] = Field(None, description="Output returned by the tool")

# ──────────────────────────────────────────────
# Agent Loop
# ──────────────────────────────────────────────

def run_agent():
    message_history = [{"role": "system", "content": SYSTEM_PROMPT}]

    user_input = input("You: ").strip()
    if not user_input:
        print("No input provided. Exiting.")
        return

    message_history.append({"role": "user", "content": user_input})

    while True:
        response = client.chat.completions.parse(
            model="gpt-4o",
            response_format=AgentOutputFormat,
            messages=message_history
        )

        raw_result = response.choices[0].message.content
        parsed = response.choices[0].message.parsed

        # Append the assistant's step to history for context
        message_history.append({"role": "assistant", "content": raw_result})

        if parsed.step in ("START", "PLAN"):
            print(f"🧠 [{parsed.step}]: {parsed.content}")

        elif parsed.step == "OUTPUT":
            print(f"\n🤖 Agent: {parsed.content}\n")
            break

        elif parsed.step == "TOOL":
            tool_name = parsed.tool
            tool_input = parsed.input
            print(f"🔧 Calling tool `{tool_name}` with input: {tool_input}")

            if tool_name in available_tools:
                tool_output = available_tools[tool_name](tool_input)
                print(f"📦 Tool result: {tool_output}")

                # Inject the observation back into the conversation
                message_history.append({
                    "role": "developer",
                    "content": json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_name,
                        "output": tool_output
                    })
                })
            else:
                print(f"⚠️  Tool `{tool_name}` not found.")
                message_history.append({
                    "role": "developer",
                    "content": json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_name,
                        "output": "Error: Tool not found."
                    })
                })

if __name__ == "__main__":
    run_agent()