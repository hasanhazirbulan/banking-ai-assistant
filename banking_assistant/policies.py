import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


@dataclass(frozen=True)
class Policy:
    reference: str
    topic: re.Pattern[str]
    intent: re.Pattern[str]
    excerpt: str


CARD = re.compile(r"\b(?:kart\w*|cards?)\b")
CREDIT_CARD = re.compile(r"\b(?:kredi\s+kart\w*|credit\s+cards?)\b")


POLICIES = (
    Policy(
        "demo-policy:debit-card-fee",
        CARD,
        re.compile(r"\b(?:ücret\w*|aidat\w*|fees?|charges?)\b"),
        "Demo banka kartının yıllık ücreti 0 TRY'dir.",
    ),
    Policy(
        "demo-policy:lost-card",
        CARD,
        re.compile(r"\b(?:kayıp\w*|kaybol\w*|lost|çalın\w*|stolen)\b"),
        "Kayıp demo kartı için Demo Destek menüsünden Kartı Dondur seçeneği kullanılır.",
    ),
)


class PolicyAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"] = "ok"
    answer: str
    sources: list[str] = Field(min_length=1)
    data: None = None


class NoPolicySource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["insufficient_sources"] = "insufficient_sources"
    answer: str = "Bu soru için yeterli demo politika kaynağı bulunamadı."
    sources: list[str] = Field(default_factory=list, max_length=0)
    data: None = None


def answer_policy(question: str) -> PolicyAnswer | NoPolicySource:
    text = question.replace("İ", "i").lower()
    if CREDIT_CARD.search(text):
        return NoPolicySource()
    matches = [
        policy for policy in POLICIES
        if policy.topic.search(text) and policy.intent.search(text)
    ]
    if len(matches) != 1:
        return NoPolicySource()
    policy = matches[0]
    return PolicyAnswer(answer=policy.excerpt, sources=[policy.reference])
