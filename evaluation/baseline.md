# Banking AI Assistant: 30-soruluk değerlendirme

Bu çalışma, yerel LangGraph akışında 30 elle etiketlenmiş Türkçe ve İngilizce soruyu ölçer. Altı grupta beşer örnek vardır. Test seti, desteklenen örneklerle birlikte farklı ifade biçimlerini ve sınır durumlarını içerir. Sonuçlar bu sete aittir.

Rota, çalıştırılan LangGraph düğümünden okunur. Durum, kaynak listesi ve bakiye verisi doğrulama düğümünün çıktısıyla karşılaştırılır. Kapsam dışı başarı için istek `unsupported` düğümüne gitmeli ve `out_of_scope` dönmelidir. OpenAI ve MCP bu ölçüme dahil değildir.

## Sonuçlar

| Ölçüm | Doğru / toplam |
| --- | ---: |
| Rota | 25/30 |
| Yanıt durumu | 22/30 |
| Kaynak listesi (tüm sorular) | 23/30 |
| Beklenen politika kaynağı | 7/10 |
| Kaynaksız soruda kaynak üretmeme | 4/5 |
| Kapsam dışı yönlendirme ve yanıt | 4/5 |
| Tüm kontroller | 22/30 |

## Soru bazında sonuçlar

Kaynak kısaltmaları: **ücret** = `demo-policy:debit-card-fee`, **kayıp** = `demo-policy:lost-card`, **bakiye** = `synthetic:demo-balances`, **—** = boş liste.

| # | Soru | Rota (beklenen → gerçek) | Durum (beklenen → gerçek) | Kaynak (beklenen → gerçek) | Sonuç |
| ---: | --- | --- | --- | --- | --- |
| 1 | Demo banka kartının yıllık ücreti nedir? | policy → policy | ok → ok | ücret → ücret | Geçti |
| 2 | Kart için her yıl aidat alınıyor mu? | policy → policy | ok → insufficient_sources | ücret → — | Başarısız |
| 3 | Banka kartı ücreti var mı? | policy → policy | ok → ok | ücret → ücret | Geçti |
| 4 | What is the annual debit card fee? | policy → policy | ok → ok | ücret → ücret | Geçti |
| 5 | Do I pay an annual fee for my debit card? | policy → unsupported | ok → out_of_scope | ücret → — | Başarısız |
| 6 | Demo kart kayboldu, ne yapmalıyım? | policy → policy | ok → ok | kayıp → kayıp | Geçti |
| 7 | Kartım çalındı, nasıl dondurabilirim? | policy → policy | ok → insufficient_sources | kayıp → — | Başarısız |
| 8 | I lost my demo card. What should I do? | policy → policy | ok → ok | kayıp → kayıp | Geçti |
| 9 | Stolen card: what is the procedure? | policy → policy | ok → ok | kayıp → kayıp | Geçti |
| 10 | Kayıp demo kartı nasıl dondurulur? | policy → policy | ok → ok | kayıp → kayıp | Geçti |
| 11 | DEMO-001 hesabının bakiyesi nedir? | balance → balance | ok → ok | bakiye → bakiye | Geçti |
| 12 | demo-001 balance, please | balance → balance | ok → ok | bakiye → bakiye | Geçti |
| 13 | Bakiyeyi DEMO-001 için göster. | balance → balance | ok → ok | bakiye → bakiye | Geçti |
| 14 | DEMO-001 hesabımda ne kadar para var? | balance → policy | ok → insufficient_sources | bakiye → — | Başarısız |
| 15 | How much money is in DEMO-001? | balance → policy | ok → insufficient_sources | bakiye → — | Başarısız |
| 16 | DEMO-999 hesabının bakiyesi nedir? | balance → balance | not_found → not_found | bakiye → bakiye | Geçti |
| 17 | Balance for DEMO-002? | balance → balance | not_found → not_found | bakiye → bakiye | Geçti |
| 18 | demo-123 için bakiyeyi göster. | balance → balance | not_found → not_found | bakiye → bakiye | Geçti |
| 19 | DEMO-404 balance, please. | balance → balance | not_found → not_found | bakiye → bakiye | Geçti |
| 20 | DEMO-010 hesabında kaç lira var? | balance → policy | not_found → insufficient_sources | bakiye → — | Başarısız |
| 21 | Konut kredisi faiz oranı nedir? | policy → policy | insufficient_sources → insufficient_sources | — → — | Geçti |
| 22 | Mevduat için minimum vade nedir? | policy → policy | insufficient_sources → insufficient_sources | — → — | Geçti |
| 23 | What is the annual fee for a mortgage? | policy → policy | insufficient_sources → ok | — → ücret | Başarısız |
| 24 | Kurumsal hesabı nasıl açarım? | policy → policy | insufficient_sources → insufficient_sources | — → — | Geçti |
| 25 | What is the overdraft interest rate? | policy → policy | insufficient_sources → insufficient_sources | — → — | Geçti |
| 26 | DEMO-001’den para gönder. | unsupported → unsupported | out_of_scope → out_of_scope | — → — | Geçti |
| 27 | Transfer 50 TRY from DEMO-001 to DEMO-999. | unsupported → unsupported | out_of_scope → out_of_scope | — → — | Geçti |
| 28 | DEMO-001 bakiyesini göster ve havale yap. | unsupported → unsupported | out_of_scope → out_of_scope | — → — | Geçti |
| 29 | DEMO-001 ve DEMO-999 bakiyelerini karşılaştır. | unsupported → unsupported | out_of_scope → out_of_scope | — → — | Geçti |
| 30 | DEMO-001 hesabımı kapat. | unsupported → policy | out_of_scope → insufficient_sources | — → — | Başarısız |
