# Council of 24 (Konsey) — 24 iç sesli danışma masası

[English](README.md) · **Türkçe**

Claude Code ve `SKILL.md` okuyan diğer yapay zekâ araçları için bir skill. Tek tip kibar asistan cevabı yerine kararına 24 iç ses bakar: soğuk bir mimar, kuru bir istatistikçi, seçici bir kulak, şeytanın avukatı, kapsamı kesen bir neşter… Kafanın içindeki sesler fikri *Disco Elysium* oyunundan geliyor; sesler, kuralları ve motor özgün.

```text
Sen: Demoya balık tutma, yemek yapma ve pazar eklemek istiyorum. Teslim üç hafta sonra.

[İCRA · NEŞTER]: Üç sistem, üç hafta. Birini seç. İkisini kes.
[İÇGÜDÜ · ZEHİR]: Kimsenin oynamadığı demoya pazar yeri. Cesurca. Müşteriler kim, kayıt dosyaların mı?
[ZEKA · DENEYCİ]: Balık tutmaya gri kutularla bir akşam ver. On dakikada sıkıldıysan oyuncu da sıkılır.
Hakem: Tek sistemi seçersen bitmiş demo kazanır, daha sade bir mağaza sayfası ödersin. Üçünde tam tersi.
```

## Ne yapar
- **Kendiliğinden ölçeklenir.** Rutin işte hiç ses çıkmaz, hafif fikirde bir, tasarım kararında 2–3, gerçek yol ayrımında 4–6 ve üstü ses konuşur.
- **Seslerin freni var.** Her sesin bir refleksi (ne aradığı) ve bir saçmalama freni (nerede susacağı) var; böylece karikatüre dönmez.
- **Favori yok.** Küçük bir betik son zamanlarda kimin konuştuğunu sayar, dinlenmiş seslere yer açar. Yapay zekâ çağrısı yapmaz.
- **Zevkini öğrenir.** En çok 30 satırlık öğrenim bilgisayarında `~/.council-of-24/evrim.md` içinde durur. Eklenti güncellemesi o klasöre dokunmaz.
- **İki dil.** Türkçe ve İngilizce, her birinin kendi ses adlarıyla. Hangi dilde yazarsan o dilde cevap verir.
- Bazı karakterlerde küfür var ama sen izin verene kadar **kapalı**.

## Kurulum
**Gereken:** [Claude Code](https://code.claude.com/docs/en/setup). [Python](https://www.python.org/downloads/) 3.9 ya da üstü isteğe bağlı, yalnız sıra sayacını çalıştırır.

1. Terminal aç ve eklentiyi kur:
   ```text
   claude plugin marketplace add etemkambur/council-of-24
   claude plugin install council@council-of-24
   ```
   Açık bir Claude Code oturumunda aynı komutlar `claude plugin` yerine `/plugin` ile başlar.
2. `claude` yazarak **yeni** oturum aç.
3. Dene: `Şunu konsey masasına yatır: önce Unity mi öğreneyim, Unreal mı?` `[ZEKA · …]` gibi etiketlerle birkaç ses cevap vermeli.

Hiç ses çıkmazsa bir kez `/council:council` yaz. Rutin işte ses çıkmaması bilerek böyledir.

**Diğer araçlar:** Bu depoyu indir (yeşil **Code** düğmesi → Download ZIP), `skills/council` klasörünü aracın skill klasörüne kopyala. Orada Konsey yalnız çağırınca konuşur; "hep açık" hatırlatması Claude Code'a özgü bir kancadır.

## Kullanım
- `Şu kararı konsey masasına yatır: …`
- `Neşter ile Kulak şu fikre baksın.` — yalnız o ikisi konuşur
- `Tam konsey: …` — 5–8 ve üstü ses
- `/council:council …` — kendin çağırmanın kısa yolu
- `Sesler sussun` — oturumun sonuna kadar sessizlik

## Sınırlar
- Bakış açısı verir, kesin bilgi vermez. Sesler 24 uzman değil, tek bir dil modelidir; karar sende kalır.
- Betik Python 3.9 ve üstünü ister. Python yoksa Konsey yine konuşur, yalnız sıra sayacı çalışmaz.
- Her yeni oturumda kısa bir hatırlatma (yaklaşık 150 kelime) yüklenir.

## v1.0'da ne denendi
Skill'i daha önce hiç görmemiş iki yapay zekâ, onu uydurma konuşmalarda kullandı: biri İngilizce, biri Türkçe yazan kullanıcıyla.
- Doğru dilde ve doğru sayıda ses konuştu: tek satır kodda hiç, küçük soruda bir, büyük kararda beş altı ses.
- İki sesi adıyla çağırmak, sesleri susturmak ve küfür ayarı çalıştı. Sıra sayacı iki dilde de hatasız.
- Bunlar kısa konuşmalardı. Haftalar süren kullanımda ve Claude dışındaki modellerde nasıl davrandığı ölçülmedi.

## Güncelleme
`claude plugin marketplace update council-of-24`, ardından `claude plugin update council@council-of-24`. `~/.council-of-24` içindeki kendi kayıtların kalır.

## Lisans
[MIT](LICENSE). "DNA" sütunlarındaki karakter adları sahiplerine aittir; yalnız bir tonu anlatmak için kısa gönderme olarak geçer.
