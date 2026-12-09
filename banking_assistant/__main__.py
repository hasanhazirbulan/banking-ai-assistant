import argparse

from .balance import lookup_balance
from .policies import answer_policy
from .tools import answer_balance_question
from .workflow import ask


def main() -> None:
    parser = argparse.ArgumentParser(description="Sentetik banka hesabı bakiyesi sorgula.")
    parser.add_argument("request", help="Demo hesap kimliği veya --model ile bakiye sorusu")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ask", action="store_true", help="Soruyu demo iş akışına yönlendir")
    mode.add_argument("--policy", action="store_true", help="Demo politika sorusu")
    mode.add_argument("--model", help="Araç çağırmayı destekleyen OpenAI model kimliği")
    args = parser.parse_args()

    if args.ask:
        response = ask(args.request)
    elif args.policy:
        response = answer_policy(args.request)
    elif args.model is None:
        response = lookup_balance(args.request)
    else:
        try:
            from openai import OpenAI, OpenAIError
        except ImportError:
            parser.error("Model modu için openai paketini yükleyin.")
        try:
            response = answer_balance_question(
                OpenAI().chat.completions.create, args.model, args.request
            )
        except (OpenAIError, ValueError) as error:
            parser.exit(1, f"Model ile bakiye sorgusu tamamlanamadı: {type(error).__name__}\n")

    print(response.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
