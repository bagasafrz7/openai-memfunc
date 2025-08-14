import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


# ====================
# Tools

my_flight = []


def get_flight_schedules(origin: str, destination: str):
    print(f"Get flight schedules for {origin} to {destination}")
    schedules = [
        {
            "flight_number": "AA123",
            "origin": "Jakarta",
            "destination": "Tokyo",
            "departure_time": "2025-08-15 10:00 AM",
            "arrival_time": "2025-08-15 02:00 PM",
            "price": 200,
        },
        {
            "flight_number": "AA124",
            "origin": "Jakarta",
            "destination": "Singapore",
            "departure_time": "2025-08-15 10:00 AM",
            "arrival_time": "2025-08-15 02:00 PM",
            "price": 200,
        },
        {
            "flight_number": "AA125",
            "origin": "Jakarta",
            "destination": "Malaysia",
            "departure_time": "2025-08-15 10:00 AM",
            "arrival_time": "2025-08-15 02:00 PM",
            "price": 200,
        },
    ]
    return json.dumps(schedules)


def book_flight(flight_number: str):
    my_flight.append(flight_number)
    return f"Book flight {flight_number} Successfully"


# ====================

get_flight_schedules_definition = {
    "type": "function",
    "function": {
        "name": "get_flight_schedules",
        "description": "Get available flight schedules between two cities",
        "parameters": {
            "type": "object",
            "properties": {
                "origin": {"type": "string", "description": "City of origin"},
                "destination": {"type": "string", "description": "City of destination"},
            },
            "required": ["origin", "destination"],
        },
    },
}

book_flight_definition = {
    "type": "function",
    "function": {
        "name": "book_flight",
        "description": "Book a flight by its flight number",
        "parameters": {
            "type": "object",
            "properties": {
                "flight_number": {
                    "type": "string",
                    "description": "Flight number to book",
                }
            },
            "required": ["flight_number"],
        },
    },
}

tools = [get_flight_schedules_definition, book_flight_definition]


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
            for tool_call in answer.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                if function_name == "get_flight_schedules":
                    schedules = get_flight_schedules(
                        function_args["origin"], function_args["destination"]
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "name": function_name,
                            "content": schedules,
                            "tool_call_id": tool_call.id,
                        }
                    )
                elif function_name == "book_flight":
                    result = book_flight(function_args["flight_number"])
                    messages.append(
                        {
                            "role": "tool",
                            "name": function_name,
                            "content": result,
                            "tool_call_id": tool_call.id,
                        }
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
