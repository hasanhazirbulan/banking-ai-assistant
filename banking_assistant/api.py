from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, StringConstraints

from .workflow import Answer, ask

app = FastAPI(
    title="Banking AI Assistant",
    description="Read-only demo assistant backed by synthetic banking data.",
)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


@app.post("/ask", response_model=Answer)
def answer_question(request: Question) -> Answer:
    return ask(request.question)
