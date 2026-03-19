import os, sys

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from router import LLMRouter
import uvicorn

app = FastAPI(title="Free LLM Router")
router = LLMRouter()


class ChatRequest(BaseModel):
    prompt: str
    system: str | None = None


class ChatResponse(BaseModel):
    provider: str
    model: str
    content: str


@app.get("/health")
def health():
    return router.health_check()


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    result = router.chat(req.prompt, req.system)
    return ChatResponse(**result)


def main():
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
