from pydantic import BaseModel, ConfigDict, Field

from .balance import BalanceFound, BalanceNotFound, lookup_balance


class BalanceArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    account_id: str = Field(pattern=r"^DEMO-[0-9]{3}$")


TOOL_NAME = "lookup_balance"


def answer_balance_question(
    create_completion, model: str, question: str
) -> BalanceFound | BalanceNotFound:
    completion = create_completion(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Handle only read-only balance requests for synthetic demo accounts. "
                    "Call the tool only if the user asks for a balance and supplies "
                    "a DEMO account ID. Never guess an ID."
                ),
            },
            {"role": "user", "content": question},
        ],
        tools=[{
            "type": "function",
            "function": {
                "name": TOOL_NAME,
                "description": "Read the balance of one synthetic demo account.",
                "parameters": BalanceArguments.model_json_schema(),
            },
        }],
        parallel_tool_calls=False,
    )
    calls = completion.choices[0].message.tool_calls if completion.choices else None
    if not calls or len(calls) != 1:
        raise ValueError("Tek bir geçerli demo bakiye çağrısı gerekiyor.")

    call = calls[0]
    if call.type != "function" or call.function.name != TOOL_NAME:
        raise ValueError("Bilinmeyen araç çağrısı.")

    arguments = BalanceArguments.model_validate_json(call.function.arguments)
    return lookup_balance(arguments.account_id)
