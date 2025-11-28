import os
import asyncio
import openai
from dotenv import load_dotenv
from openai import AsyncOpenAI
import httpx
from fastapi import HTTPException

load_dotenv()

aclient = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE"),
    http_client=httpx.AsyncClient(timeout=30),
)

async def search_knowledge_base(query: str):
    """Searches the knowledge base for a given query asynchronously."""
    def search_files():
        knowledge_dir = "knowledge"
        for filename in os.listdir(knowledge_dir):
            if filename.endswith(".txt"):
                with open(os.path.join(knowledge_dir, filename), "r") as f:
                    content = f.read()
                    if query.lower() in content.lower():
                        return content
        return "No information found."
    return await asyncio.to_thread(search_files)


async def get_ai_response(chat_history: list, new_message: str):
    """Gets a response from the AI, handling tool calls asynchronously."""
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Use the knowledge base to answer questions."}
    ]
    for message in chat_history:
        messages.append({"role": message.role, "content": message.content})
    messages.append({"role": "user", "content": new_message})

    try:
        response = await aclient.chat.completions.create(
            model=os.getenv("OPENAI_MODEL"),
            messages=messages,
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": "search_knowledge_base",
                        "description": "Searches the knowledge base for relevant information.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "query": {
                                    "type": "string",
                                    "description": "The query to search for.",
                                }
                            },
                            "required": ["query"],
                        },
                    },
                }
            ],
            tool_choice="auto",
        )
        
        ai_response = response.choices[0].message

        if ai_response.tool_calls:
            tool_call = ai_response.tool_calls[0]
            function_name = tool_call.function.name
            function_args = tool_call.function.arguments
            if function_name == "search_knowledge_base":
                import json
                query = json.loads(function_args).get("query")
                tool_output = await search_knowledge_base(query)
                
                messages.append(ai_response)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": function_name,
                        "content": tool_output,
                    }
                )

                second_response = await aclient.chat.completions.create(
                    model=os.getenv("OPENAI_MODEL"),
                    messages=messages,
                )
                ai_response = second_response.choices[0].message

        return ai_response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

