import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


@dataclass(frozen=True)
class Policy:
    reference: str
    terms: frozenset[str]
    excerpt: str


POLICIES = (
    Policy(
        "demo-policy:debit-card-fee",
        frozenset({"kart", "kartı", "card", "yıllık", "annual", "ücret", "ücreti", "fee"}),
        "Demo banka kartının yıllık ücreti 0 TRY'dir.",
    ),
    Policy(
        "demo-policy:lost-card",
        frozenset({"kart", "kartı", "card", "kayıp", "kayboldu", "lost", "çalındı", "stolen"}),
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
    tokens = set(re.findall(r"\w+", question.replace("İ", "i").lower()))
    matches = [policy for policy in POLICIES if len(tokens & policy.terms) >= 2]
    if len(matches) != 1:
        return NoPolicySource()
    policy = matches[0]
    return PolicyAnswer(answer=policy.excerpt, sources=[policy.reference])
