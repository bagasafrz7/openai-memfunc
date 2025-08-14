import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


# ====================
# Tools
def get_weather(city: str):
    # API - Weather
    return f"The weather in {city} is 20 degrees Celsius"


get_weather_definition = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather in a city",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The city to get the weather for",
                },
            },
            "required": ["city"],
        },
    },
}
# ====================

tools = [get_weather_definition]


def main():
    messages = [
        {"role": "system", "content": "You are a helpful assistant!"},
    ]

    while True:
        user_input = input("User: ")
        messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        answer = response.choices[0].message
        messages.append(answer)
        if answer.tool_calls:
            for tool in answer.tool_calls:
                function_name = tool.function.name
                function_args = json.loads(tool.function.arguments)
                if function_name == "get_weather":
                    weather = get_weather(function_args["city"])
                    messages.append(
                        {"role": "tool", "content": weather, "tool_call_id": tool.id}
                    )

            response = client.chat.completions.create(
                model="gpt-4.1",
                messages=messages,
                tools=tools,
                tool_choice="auto",
            )
            answer = response.choices[0].message
            messages.append(answer)
            print(answer.content)
        else:
            print(answer.content)


if __name__ == "__main__":
    main()
