import re
from typing import Literal, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from .balance import BalanceFound, BalanceNotFound, lookup_balance
from .policies import NoPolicySource, PolicyAnswer, answer_policy


class OutOfScope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["out_of_scope"] = "out_of_scope"
    answer: str = "Demo yalnızca politika sorularını ve tek hesap için bakiye sorgusunu destekler."
    sources: list[str] = Field(default_factory=list, max_length=0)
    data: None = None


Answer = BalanceFound | BalanceNotFound | PolicyAnswer | NoPolicySource | OutOfScope
ANSWER_VALIDATOR = TypeAdapter(Answer)
ACCOUNT_ID = re.compile(r"\bDEMO-[0-9]{3}\b", re.IGNORECASE)
WRITE_REQUEST = re.compile(
    r"\b(?:transfer\w*|havale\w*|eft|fast|gönder\w*|yolla\w*|"
    r"yatır\w*|çek\w*|öde\w*|withdraw\w*|deposit\w*|send|"
    r"pay\s+(?:[0-9]+|a bill)|hesab\w*\s+kapat\w*|"
    r"close\s+(?:my\s+|the\s+)?(?:account|demo-[0-9]{3}))\b",
    re.IGNORECASE,
)
BALANCE_REQUEST = re.compile(
    r"\b(?:bakiye\w*|balance|(?:ne kadar|kaç)\s+(?:para|lira|try)|"
    r"how much (?:money|cash))\b",
    re.IGNORECASE,
)


class State(TypedDict):
    question: str
    response: NotRequired[dict]


def route(state: State) -> Literal["unsupported", "balance", "policy"]:
    question = state["question"]
    if WRITE_REQUEST.search(question):
        return "unsupported"
    if BALANCE_REQUEST.search(question):
        accounts = set(ACCOUNT_ID.findall(question.upper()))
        return "balance" if len(accounts) == 1 else "unsupported"
    return "policy"


def balance_node(state: State) -> dict:
    account = ACCOUNT_ID.search(state["question"])
    if account is None:
        return unsupported_node(state)
    return {"response": lookup_balance(account.group()).model_dump(mode="json")}


def policy_node(state: State) -> dict:
    return {"response": answer_policy(state["question"]).model_dump(mode="json")}


def unsupported_node(state: State) -> dict:
    return {"response": OutOfScope().model_dump(mode="json")}


def validate_node(state: State) -> dict:
    return {"response": validate_answer(state["response"]).model_dump(mode="json")}


def validate_answer(response: dict) -> Answer:
    return ANSWER_VALIDATOR.validate_python(response)


builder = StateGraph(State)
builder.add_node("balance", balance_node)
builder.add_node("policy", policy_node)
builder.add_node("unsupported", unsupported_node)
builder.add_node("validate", validate_node)
builder.add_conditional_edges(START, route)
for node in ("balance", "policy", "unsupported"):
    builder.add_edge(node, "validate")
builder.add_edge("validate", END)
workflow = builder.compile()


def ask(question: str) -> Answer:
    state = workflow.invoke({"question": question})
    return validate_answer(state["response"])
