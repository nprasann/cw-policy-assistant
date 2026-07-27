"""
CW Policy Assistant - Backend (FastAPI)

POC orchestrator that:
  1. Enforces role-based access (internal vs public)
  2. Routes the query to the right agent
  3. Returns a grounded, citation-bearing answer
"""

from __future__ import annotations

import logging
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.case_agent import CaseAgent
from agents.policy_agent import PolicyAgent
from agents.public_assistant import PublicAssistant
from services.role_guard import RoleGuard, AccessDenied

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s :: %(message)s")
log = logging.getLogger("cw-policy-assistant")

app = FastAPI(title="CW Policy Assistant", version="0.1.0")

# Open CORS for the POC frontend (vanilla HTML served from any localhost port)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

policy_agent = PolicyAgent()
case_agent = CaseAgent()
public_assistant = PublicAssistant()
guard = RoleGuard()

CASE_SIGNALS = (
    "case ",
    "child ",
    "placement",
    "visit",
    "court date",
    "risk",
    "icwa case",
    "caseload",
)
POLICY_SIGNALS = (
    "rcw",
    "wac",
    "statute",
    "law",
    "policy",
    "icwa",
    "compliance",
    "compliant",
    "regulation",
    "report abuse",
    "mandated reporter",
    "mandatory report",
)
PUBLIC_SIGNALS = (
    "how do i",
    "how can i",
    "apply",
    "license",
    "foster parent",
    "foster care",
    "become a foster",
    "faq",
)


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    userType: Literal["internal", "public"] = Field(..., description="Caller role")
    query: str = Field(..., min_length=1, max_length=2000)


class Citation(BaseModel):
    source: str
    heading: str | None = None


class ChatResponse(BaseModel):
    agent: str
    userType: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    accessScope: list[str] = Field(default_factory=list)
    refused: bool = False


# ---------------------------------------------------------------------------
# Intent router (very lightweight keyword classifier)
# ---------------------------------------------------------------------------
def route(query: str, user_type: str) -> str:
    q = query.lower()

    # Internal users get CaseAgent for case-flavored queries
    if user_type == "internal" and any(signal in q for signal in CASE_SIGNALS):
        return "CaseAgent"

    if any(signal in q for signal in POLICY_SIGNALS):
        return "PolicyAgent"

    if any(signal in q for signal in PUBLIC_SIGNALS):
        return "PublicAssistant" if user_type == "public" else "PolicyAgent"

    # Default fallback
    return "PolicyAgent" if user_type == "internal" else "PublicAssistant"


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    log.info("chat request :: user=%s query=%r", req.userType, req.query)

    try:
        scope = guard.scope_for(req.userType)
    except AccessDenied as e:
        raise HTTPException(status_code=403, detail=str(e))

    agent_name = route(req.query, req.userType)

    # Hard gate: CaseAgent is internal-only
    if agent_name == "CaseAgent" and req.userType != "internal":
        return ChatResponse(
            agent="CaseAgent",
            userType=req.userType,
            answer=(
                "I can't share case-specific information. "
                "If you are a DCYF case worker, please sign in with your "
                "state credentials to access case data."
            ),
            accessScope=scope.allowed_sources,
            refused=True,
        )

    if agent_name == "PolicyAgent":
        result = policy_agent.answer(req.query, req.userType, scope)
    elif agent_name == "CaseAgent":
        result = case_agent.answer(req.query, req.userType, scope)
    else:
        result = public_assistant.answer(req.query, req.userType, scope)

    return ChatResponse(
        agent=agent_name,
        userType=req.userType,
        answer=result["answer"],
        citations=[Citation(**c) for c in result.get("citations", [])],
        accessScope=scope.allowed_sources,
        refused=result.get("refused", False),
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
