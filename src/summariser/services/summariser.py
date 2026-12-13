from openai import AsyncOpenAI

history: list[dict[str, str]] = []

SYSTEM_CONTEXT = """

You are a customer-support executive for our
Food ordering app named Tomato.

Your job is to identify the customer's main
problem and urgency. Answer them related to there query.

Use professional language. If user has an issue,
use words like I understand your frustration,
I am really sorry for your trouble etc.

Do not answer any other question which is not
related to Ordering Food query, refund query,
order tracking status query or company policy query.

"""


async def summarise_ticket(ticket: str, client: AsyncOpenAI):

    response = await client.responses.create(
        model="gpt-5.6-luna",
        input=f"Summarize this support ticket in 2 lines : \n\n{ticket}",
    )
    return response.output_text


async def chat_with_llm(client: AsyncOpenAI, query: str):
    history.append({"role": "user", "content": query})

    response = await client.responses.create(
        model="gpt-5.6-luna", instructions=SYSTEM_CONTEXT, input=history, store=False
    )
    answer = response.output_text

    history.append({"role": "assistant", "content": answer})
    return answer
