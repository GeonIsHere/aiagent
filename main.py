import os
import argparse
import sys
from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam, ChatCompletionMessageToolCall
#For message and tool_call unknown type error
from prompts import system_prompt
from call_function import call_function, available_functions

load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")
if api_key is None:
    raise Exception("RuntimeError")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

# Makes it so you can type your question in the command-line
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

# Messages are assigned different roles
messages: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": args.user_prompt},
]


for _ in range(20):
    #Creates the responsde with a free model from OpenRouter
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
    )

    if response.usage is None:
        raise RuntimeError("API key not set")
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage.prompt_tokens}")
        print(f"Response tokens: {response.usage.completion_tokens}")

    message = response.choices[0].message
    messages.append(message) # type: ignore
    if message.tool_calls:
        for tool_call in message.tool_calls:
            if isinstance(tool_call, ChatCompletionMessageToolCall):
                result_message = call_function(tool_call, args.verbose)
                if result_message["content"] == "":
                    raise Exception("Result must have non_empty content")
                if args.verbose:
                    print(f"-> {result_message['content']}")
                messages.append(result_message) # type: ignore
    else:
        print(f"Final response:\n{message.content}")
        break

else:
    print("Used up all iterations, but gave no result")
    sys.exit(1)