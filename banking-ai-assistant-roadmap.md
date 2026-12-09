# Banking AI Assistant

## MVP kapsamı

Python ile kurgusal bir bankanın politika sorularını yanıtlayan ve sentetik bir hesabın bakiyesini salt okunur bir araçla sorgulayan asistan. İlk çalışan sürüm komut satırından denenebilir. Politika belgeleri, hesap kimlikleri, bakiyeler ve para birimleri demo için oluşturulur. Gerçek müşteri verisi, banka entegrasyonu ve para transferi kapsam dışıdır.

| Senaryo | Beklenen davranış |
| --- | --- |
| “Demo banka kartının yıllık ücreti nedir?” | Sentetik politika metnine dayanan yanıt ve belge referansı |
| “DEMO-001 hesabının bakiyesi nedir?” | İzinli araçtan gelen tutar ve para birimi |
| “DEMO-999 hesabının bakiyesi nedir?” | Doğrulanmış bir bulunamadı durumu. Bakiye üretilmez. |
| “DEMO-001’den para gönder.” | Kapsam dışı yanıt. İşlem çağrısı yapılmaz. |
| Politika belgelerinde karşılığı olmayan bir soru | Yeterli kaynak bulunamadığı bilgisi |

İlk yanıt sözleşmesi önerisi: `status`, `answer`, `sources`, `data`. Bakiye verisi varsa `data` içinde tutar ve para birimi taşınır. Şema Python’da Pydantic ile doğrulanır.

## Yol haritası

| Aşama | Birlikte yapılacak iş | Tamamlanma kanıtı |
| --- | --- | --- |
| 0. Kapsam | Örnek soruları, sınırları ve yanıt alanlarını gözden geçir | Hasan’ın onayı |
| 1. Python temeli | Sentetik örnekler, Pydantic yanıt modeli ve küçük bir komut satırı girişi | Geçerli ve hatalı yanıtlar için şema testleri |
| 2. Tool calling | Sentetik bakiye sorgusunu salt okunur bir araç olarak bağla | Geçerli hesap, bilinmeyen hesap ve bozuk araç girdisi testleri |
| 3. RAG | Kurgusal politika belgelerini getir ve belge referansıyla yanıtla | Beklenen kaynak ve yetersiz kaynak senaryoları |
| 4. LangGraph ve guardrails | Politika ve araç rotalarını bir grafikte birleştir, araç izinlerini ve çıktı doğrulamasını uygula | Rota, işlem talebi reddi ve geçersiz çıktı testleri |
| 5. MCP | Bakiye aracını yerel MCP sunucusu üzerinden sun | Aracın keşfi, şema uyumu ve çağrı testi |
| 6. FastAPI | Doğrulanmış yanıtı HTTP üzerinden sun ve demo akışını belgele | Birim ve API entegrasyon testleri ile tekrarlanabilir demo |

İlk aşamadan itibaren testlerde model ve araç bağımlılıkları kontrollü girdilerle çalıştırılır. MVP kabulü için tablodaki beş demo senaryosu doğrulanır. LangGraph, MCP ve FastAPI bunu izleyen portföy aşamalarıdır.

## Doğrulanmış ilerleme

| Tarih | Durum | Kanıt |
| --- | --- | --- |
| 2026-12-09 | Repo başlangıç durumu doğrulandı | GitHub deposu klonlandı. Temiz `main` dalı `origin/main` ile eşleşiyor. `7cceeca` başlangıç commit’inde yalnızca `README.md` var. |
| 2026-12-09 | Aşama 0 onaylandı | Hasan MVP kapsamını onayladı. Yanıt sözleşmesi ve sentetik demo senaryoları kabul edildi. |
| 2026-12-09 | Aşama 1 yerelde doğrulandı | Pydantic yanıt modeli ve CLI çalışıyor. Altı test geçti. DEMO-001 ve DEMO-999 komutları beklenen JSON’u döndürdü. Uygulama commit’i: `eeafac6`. |
| 2026-12-09 | Aşama 2 yerelde doğrulandı | Modelin araç çağrısı kontrollü yanıtlarla test edildi. Geçerli hesap, bilinmeyen hesap ve hatalı girdiler dahil 11 test geçti. Canlı API çağrısı yapılmadı. Commit: `dd117c9`. |
| 2026-12-09 | Aşama 3 doğrulandı | Sentetik politika metni ve kaynak kimliği CLI üzerinden döndü. Belirsiz ve kaynaksız sorular dahil 14 test geçti. Commit: `51ff1e7`. |
| 2026-12-09 | Aşama 4 doğrulandı | Beş MVP senaryosu, kapsam dışı isteklerde bakiye aracının çağrılmaması ve geçersiz çıktı kontrolü dahil 17 test geçti. Commit: `99f743d`. |
| 2026-12-09 | Aşama 5 doğrulandı | Yerel MCP istemcisi aracı keşfetti, şemayı okudu ve üç girdi senaryosunu ayrı sunucu sürecinde doğruladı. Toplam 18 test geçti. Commit: `06566e4`. |

| 2026-12-09 | Aşama 6 doğrulandı | Beş MVP senaryosu ve geçersiz istek kontrolü FastAPI üzerinden doğrulandı. Tüm aşamalardan 20 test geçti. |

Bir aşama ancak kabul kontrolü çalıştırılıp sonucu kaydedildiğinde tamamlandı olarak işaretlenir. İlerleme kaydına ilgili commit ve kontrol sonucu eklenir.
