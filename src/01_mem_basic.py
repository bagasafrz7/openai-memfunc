from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


def main():
    messages = []

    while True:
        user_input = input("User: ")

        if not user_input.strip():
            continue

        # Sliding Window (maksimal 5 pesan terakhir)
        # if len(messages) > 5:
        #     messages = messages[-5:]

        # Summarizing Sliding Windows
        if len(messages) > 5:
            summary_message = [
                {
                    "role": "system",
                    "content": "You are converstation summarizer, Please summarize this context and provide concise summarize for future references",
                },
                *messages,
                {"role": "user", "content": "Summarize the conversation so far"},
            ]
            summary_response = client.chat.completions.create(
                model="gpt-4.1", messages=summary_message
            )
            summary = summary_response.choices[0].message
            messages = [
                {
                    "role": "system",
                    "content": f"You are helfpul assistant, here previous summarized conversation history {summary}",
                }
            ] + messages[-5:]

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(model="gpt-4.1", messages=messages)

        answer_content = response.choices[0].message.content
        answer = {"role": "assistant", "content": answer_content}
        messages.append(answer)

        print(f"Assistant: {answer_content}")

        print("---" * 20)
        print(messages)
        print("---" * 20)


if __name__ == "__main__":
    main()
