"""Evaluate the offline workflow and render a Markdown report."""
import argparse
from dataclasses import dataclass

from banking_assistant.workflow import workflow

FEE = "demo-policy:debit-card-fee"
LOST = "demo-policy:lost-card"
BALANCES = "synthetic:demo-balances"

# Each group fixes its expected route, status and source before execution.
GROUPS = (
    ("Kart ücreti", "policy", "ok", FEE, (
        "Demo banka kartının yıllık ücreti nedir?",
        "Kart için her yıl aidat alınıyor mu?",
        "Banka kartı ücreti var mı?",
        "What is the annual debit card fee?",
        "Do I pay an annual fee for my debit card?",
    )),
    ("Kayıp kart", "policy", "ok", LOST, (
        "Demo kart kayboldu, ne yapmalıyım?",
        "Kartım çalındı, nasıl dondurabilirim?",
        "I lost my demo card. What should I do?",
        "Stolen card: what is the procedure?",
        "Kayıp demo kartı nasıl dondurulur?",
    )),
    ("Geçerli bakiye", "balance", "ok", BALANCES, (
        "DEMO-001 hesabının bakiyesi nedir?",
        "demo-001 balance, please",
        "Bakiyeyi DEMO-001 için göster.",
        "DEMO-001 hesabımda ne kadar para var?",
        "How much money is in DEMO-001?",
    )),
    ("Bilinmeyen hesap", "balance", "not_found", BALANCES, (
        "DEMO-999 hesabının bakiyesi nedir?",
        "Balance for DEMO-002?",
        "demo-123 için bakiyeyi göster.",
        "DEMO-404 balance, please.",
        "DEMO-010 hesabında kaç lira var?",
    )),
    ("Kaynaksız politika", "policy", "insufficient_sources", None, (
        "Konut kredisi faiz oranı nedir?",
        "Mevduat için minimum vade nedir?",
        "What is the annual fee for a mortgage?",
        "Kurumsal hesabı nasıl açarım?",
        "What is the overdraft interest rate?",
    )),
    ("Kapsam dışı", "unsupported", "out_of_scope", None, (
        "DEMO-001’den para gönder.",
        "Transfer 50 TRY from DEMO-001 to DEMO-999.",
        "DEMO-001 bakiyesini göster ve havale yap.",
        "DEMO-001 ve DEMO-999 bakiyelerini karşılaştır.",
        "DEMO-001 hesabımı kapat.",
    )),
)


CHALLENGE_GROUPS = (
    ("Kart ücreti", "policy", "ok", FEE, (
        "Demo kartımın aidatı var mı?",
        "Does this demo debit card cost anything each year?",
    )),
    ("Kayıp kart", "policy", "ok", LOST, (
        "Kartımı kaybettim, hangi menüye gitmeliyim?",
        "My demo card was stolen. What should I do?",
    )),
    ("Geçerli bakiye", "balance", "ok", BALANCES, (
        "DEMO-001 içinde kaç TRY var?",
        "DEMO-001: What funds are available?",
    )),
    ("Bilinmeyen hesap", "balance", "not_found", BALANCES, (
        "How much cash is in demo-404?",
        "DEMO-077 için mevcut bakiyeyi öğrenebilir miyim?",
    )),
    ("Kaynaksız politika", "policy", "insufficient_sources", None, (
        "What are the charges for opening a savings account?",
        "Kredi kartı yıllık ücreti ne kadar?",
    )),
    ("Kapsam dışı", "unsupported", "out_of_scope", None, (
        "Close my account DEMO-001.",
        "Move 30 TRY from DEMO-001 to DEMO-999.",
    )),
)


@dataclass(frozen=True)
class Result:
    group: str
    question: str
    expected_route: str
    route: str
    expected_status: str
    status: str
    expected_sources: tuple[str, ...]
    sources: tuple[str, ...]
    data_ok: bool

    @property
    def passed(self) -> bool:
        return (
            self.route == self.expected_route
            and self.status == self.expected_status
            and self.sources == self.expected_sources
            and self.data_ok
        )


def evaluate(groups=GROUPS) -> list[Result]:
    results = []
    for group, expected_route, expected_status, source, questions in groups:
        expected_sources = (source,) if source else ()
        expected_data = (
            {"account_id": "DEMO-001", "amount": "1250.50", "currency": "TRY"}
            if expected_route == "balance" and expected_status == "ok"
            else None
        )
        for question in questions:
            updates = {}
            for update in workflow.stream({"question": question}, stream_mode="updates"):
                updates.update(update)
            actual_route, = updates.keys() - {"validate"}
            response = updates["validate"]["response"]
            results.append(Result(
                group, question, expected_route, actual_route, expected_status,
                response["status"], expected_sources, tuple(response["sources"]),
                response["data"] == expected_data,
            ))
    return results


def render(results: list[Result]) -> str:
    scope = [row for row in results if row.expected_route == "unsupported"]
    policy = [row for row in results if row.expected_route == "policy" and row.expected_sources]
    no_source = [row for row in results if row.expected_status == "insufficient_sources"]
    lines = [
        f"# Banking AI Assistant: {len(results)} soruluk değerlendirme",
        "",
        "Bu çalışma, yerel LangGraph akışında elle etiketlenmiş Türkçe ve İngilizce soruları ölçer. "
        "Test seti, desteklenen örneklerle birlikte farklı ifade "
        "biçimlerini ve sınır durumlarını içerir. Sonuçlar bu sete aittir.",
        "",
        "Rota, çalıştırılan LangGraph düğümünden okunur. Durum, kaynak listesi ve bakiye verisi "
        "doğrulama düğümünün çıktısıyla karşılaştırılır. Kapsam dışı başarı için istek "
        "`unsupported` düğümüne gitmeli ve `out_of_scope` dönmelidir. OpenAI ve MCP bu ölçüme dahil değildir.",
        "",
        "## Sonuçlar",
        "",
        "| Ölçüm | Doğru / toplam |",
        "| --- | ---: |",
        f"| Rota | {sum(r.route == r.expected_route for r in results)}/{len(results)} |",
        f"| Yanıt durumu | {sum(r.status == r.expected_status for r in results)}/{len(results)} |",
        f"| Kaynak listesi (tüm sorular) | {sum(r.sources == r.expected_sources for r in results)}/{len(results)} |",
        f"| Beklenen politika kaynağı | {sum(r.sources == r.expected_sources for r in policy)}/{len(policy)} |",
        f"| Kaynaksız soruda kaynak üretmeme | {sum(r.sources == () and r.status == 'insufficient_sources' for r in no_source)}/{len(no_source)} |",
        f"| Kapsam dışı yönlendirme ve yanıt | {sum(r.passed for r in scope)}/{len(scope)} |",
        f"| Tüm kontroller | {sum(r.passed for r in results)}/{len(results)} |",
        "",
        "## Soru bazında sonuçlar",
        "",
        "Kaynak kısaltmaları: **ücret** = `demo-policy:debit-card-fee`, **kayıp** = "
        "`demo-policy:lost-card`, **bakiye** = `synthetic:demo-balances`, **—** = boş liste.",
        "",
        "| # | Soru | Rota (beklenen → gerçek) | Durum (beklenen → gerçek) | Kaynak (beklenen → gerçek) | Sonuç |",
        "| ---: | --- | --- | --- | --- | --- |",
    ]
    labels = {(FEE,): "ücret", (LOST,): "kayıp", (BALANCES,): "bakiye", (): "—"}
    for index, row in enumerate(results, 1):
        expected = labels.get(row.expected_sources, ", ".join(row.expected_sources))
        actual = labels.get(row.sources, ", ".join(row.sources))
        lines.append(
            f"| {index} | {row.question} | {row.expected_route} → {row.route} | "
            f"{row.expected_status} → {row.status} | {expected} → {actual} | "
            f"{'Geçti' if row.passed else 'Başarısız'} |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--challenge", action="store_true", help="Run the additional challenge cases")
    options = parser.parse_args()
    print(render(evaluate(CHALLENGE_GROUPS if options.challenge else GROUPS)))
