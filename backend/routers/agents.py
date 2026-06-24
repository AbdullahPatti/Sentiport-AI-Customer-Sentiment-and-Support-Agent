from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .. import llm_agent

router = APIRouter()


class AgentRequest(BaseModel):
    prompt: str


class AgentResponse(BaseModel):
    response: str


@router.get("/")
def read_agent_root():
    return {"message": "agent router is active"}


@router.post('/chat', response_model=AgentResponse)
def chat_agent(payload: AgentRequest):
    try:
        response = llm_agent.generate_agent_response(payload.prompt)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f'Agent failed: {exc}') from exc
    return AgentResponse(response=response)
