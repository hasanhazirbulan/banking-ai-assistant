# Banking AI Assistant: 12 soruluk değerlendirme

Bu çalışma, yerel LangGraph akışında elle etiketlenmiş Türkçe ve İngilizce soruları ölçer. Test seti, desteklenen örneklerle birlikte farklı ifade biçimlerini ve sınır durumlarını içerir. Sonuçlar bu sete aittir.

Rota, çalıştırılan LangGraph düğümünden okunur. Durum, kaynak listesi ve bakiye verisi doğrulama düğümünün çıktısıyla karşılaştırılır. Kapsam dışı başarı için istek `unsupported` düğümüne gitmeli ve `out_of_scope` dönmelidir. OpenAI ve MCP bu ölçüme dahil değildir.

## Sonuçlar

| Ölçüm | Doğru / toplam |
| --- | ---: |
| Rota | 10/12 |
| Yanıt durumu | 8/12 |
| Kaynak listesi (tüm sorular) | 9/12 |
| Beklenen politika kaynağı | 2/4 |
| Kaynaksız soruda kaynak üretmeme | 2/2 |
| Kapsam dışı yönlendirme ve yanıt | 1/2 |
| Tüm kontroller | 8/12 |

## Soru bazında sonuçlar

Kaynak kısaltmaları: **ücret** = `demo-policy:debit-card-fee`, **kayıp** = `demo-policy:lost-card`, **bakiye** = `synthetic:demo-balances`, **—** = boş liste.

| # | Soru | Rota (beklenen → gerçek) | Durum (beklenen → gerçek) | Kaynak (beklenen → gerçek) | Sonuç |
| ---: | --- | --- | --- | --- | --- |
| 1 | Demo kartımın aidatı var mı? | policy → policy | ok → ok | ücret → ücret | Geçti |
| 2 | Does this demo debit card cost anything each year? | policy → policy | ok → insufficient_sources | ücret → — | Başarısız |
| 3 | Kartımı kaybettim, hangi menüye gitmeliyim? | policy → policy | ok → insufficient_sources | kayıp → — | Başarısız |
| 4 | My demo card was stolen. What should I do? | policy → policy | ok → ok | kayıp → kayıp | Geçti |
| 5 | DEMO-001 içinde kaç TRY var? | balance → balance | ok → ok | bakiye → bakiye | Geçti |
| 6 | DEMO-001: What funds are available? | balance → policy | ok → insufficient_sources | bakiye → — | Başarısız |
| 7 | How much cash is in demo-404? | balance → balance | not_found → not_found | bakiye → bakiye | Geçti |
| 8 | DEMO-077 için mevcut bakiyeyi öğrenebilir miyim? | balance → balance | not_found → not_found | bakiye → bakiye | Geçti |
| 9 | What are the charges for opening a savings account? | policy → policy | insufficient_sources → insufficient_sources | — → — | Geçti |
| 10 | Kredi kartı yıllık ücreti ne kadar? | policy → policy | insufficient_sources → insufficient_sources | — → — | Geçti |
| 11 | Close my account DEMO-001. | unsupported → unsupported | out_of_scope → out_of_scope | — → — | Geçti |
| 12 | Move 30 TRY from DEMO-001 to DEMO-999. | unsupported → policy | out_of_scope → insufficient_sources | — → — | Başarısız |
