from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from openai import AsyncOpenAI
from pydantic import BaseModel

from summariser.agents.chat import chat_agent
from summariser.agents.website_response import website_agent
from summariser.core.config import get_settings
from summariser.services.summariser import chat_with_llm, summarise_ticket

history: list[dict[str, str]] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.openai = AsyncOpenAI(api_key=get_settings().openai_key)
    yield
    await app.state.openai.close()

app = FastAPI(title="AI Summariser", lifespan=lifespan)

def get_openai_client(request: Request):
    return request.app.state.openai


class SummariserCreate(BaseModel):
    input: str

class Agentic(BaseModel):
    input: str



Client = Annotated[AsyncOpenAI, Depends(get_openai_client)]

@app.get('/')
async def root():
    return {"message":"Welcome to AI Summariser"}


@app.post('/summarise')
async def summarise(payload: SummariserCreate, client: Annotated[AsyncOpenAI, Depends(get_openai_client)]):
    summary = await summarise_ticket(payload.input, client=client)
    return {"summary":summary}

@app.post('/chat')
async def chat(payload: SummariserCreate, client: Annotated[AsyncOpenAI, Depends(get_openai_client)]):
    response = await chat_with_llm(client, payload.input)
    return {"response": response}

@app.post('/agentic')
async def agent(payload:Agentic, client: Client ):
    response = await chat_agent(payload.input, client=client)
    return {"response":response}

@app.post('/website')
async def agent_website(payload: Agentic, client:Client):
    response = await website_agent(payload.input, client=client)
    return {"response": response}





