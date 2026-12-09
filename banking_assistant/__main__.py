import argparse

from .balance import lookup_balance


def main() -> None:
    parser = argparse.ArgumentParser(description="Sentetik banka hesabı bakiyesi sorgula.")
    parser.add_argument("account_id", help="Demo hesap kimliği, örneğin DEMO-001")
    args = parser.parse_args()
    print(lookup_balance(args.account_id).model_dump_json(indent=2))


if __name__ == "__main__":
    main()
