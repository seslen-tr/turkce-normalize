# Değişiklikler

## 0.1.19 — TRY ve kur yazımları, ekli eksi sayı, büyük harften önceki sıra sayısı: Doruk Dumlu (#10, #11, #12, #13)

- `TRY`, `TL` gibi okunur: `3.250,50 TRY` → "üç bin iki yüz elli lira elli kuruş" (önceden "üç bin iki yüz elli
  virgül elli tereye"), `100 TRY'den` → "yüz liradan", `USD/TRY` → "dolar/lira".
- Ardında para birimi olan ve ikiden çok ondalığı olan sayı (kur, birim fiyat) ondalık okunur: `42,8512 TL` → "kırk iki
  virgül sekiz bin beş yüz on iki lira" (önceden "kırk iki,sekiz bin…"), `42.8512 TL` (önceden 428.512 lira).
- Ekli sayının eksisi okunuyor: `Hava -5'e düştü` → "eksi beşe" (önceden "beşe"), `-1'inci kat` → "eksi birinci kat".
  0.1.18'in bozduğu `-2 nci kat` ve `-1., -2. ve -3. katlar` da düzeldi. Bu kalıpların dışında
  tire eskisi gibi okunmaz: `-7'de gel`.
- Cümle sonu olduğu belli olan sayı, sonraki cümle kısaltmayla ya da okunuş sözlüğündeki bir kelimeyle başlayınca
  sıra sayısı okunmaz: `Doluluk yüzde 31. İSKİ açıkladı` → "yüzde otuz bir. iski" (önceden "yüzde otuz birinci iski"),
  `Kişi sayısı 8. Dr. Ali Bey` → "sekiz. doktor" (önceden "sekizinci doktor"),
  `KALAN DAKİKANIZ: 140. DÖNEM SONU` → "yüz kırk. dönem".
- Büyük harften önceki açık sıra sayısı: `Takım 3. Lig'de` → "üçüncü Ligde" (önceden "üç. Ligde"), `5. Asliye Hukuk
  Mahkemesinde`, `2. Dünya Savaşı`, `100. Yıl Mahallesi`, `3. Dahiliye Servisi`, `Kanunun 5. Maddesi`.
  Yalnız sıra sayısı olduğu öbekten belli olanlar; cümle sonu ve liste numarası asıl sayı kalır:
  `Doz: 2. Günde 3 kez`, `1. Şube Bul 2. Kart Limiti`.
- `dogrula()` aynı yerlerde sıra eki arar: `3. Lig'de` için "üç Ligde" tutmaz (önceden kabul ediliyordu).

## 0.1.18 — sıra sayısının bitişik, ekli ve listeli yazımları: Doruk Dumlu (#9)

- Sıra sayısının öteki yazımları: `7.sınıf` → "yedinci sınıf" (önceden "yedisınıf"), `3.sü` → "üçüncüsü" (önceden
  "üçsü"), `3.lük maçı` → "üçüncülük maçı", `3üncü`, `3 üncü` → "üçüncü" (önceden "üç üncü"), `1., 2. ve 3. sınıf` →
  "birinci, ikinci ve üçüncü sınıf" (önceden "bir., ikinci…"), `5.-8. sıra` → "beşinci ile sekizinci sıra" (önceden
  "beş.-sekizinci"), `MÖ 7-3. yüzyıllar` → "yedinci ile üçüncü yüzyıllar" (önceden "yedi üç. yüzyıllar"),
  `1.000. müşteri` → "bininci müşteri" (önceden "birsıfırıncı"). Bitişik yazılmış gün ve ay da ayrılır: `29.ekimde` →
  "yirmi dokuz ekimde". `dogrula()` "on yedinciliğine" ve "üçüncüsündeki" eklerini tanır.

## 0.1.17 — sıra sayısı kontrolü: Doruk Dumlu (#8)

- `dogrula()`: açık bir sıra sayısı sıra ekiyle söylenmezse okunuş tutmaz: "3. taksit", "3'üncü", "5 inci" için "üç
  taksit", "üç", "beş" (önceden kabul ediliyordu). Büyük harften önce, eğik çizgide ve numaralı listede iki okunuş da
  tutar (`turkce_normalize/dogrula/sira.py`).
- Ek kendi sayısıyla eşleşir: "ile birlikte 50 inci maddedeki" için "ellinci" tutar; "bir(likte)" ile "inci" "birinci"
  sayılmaz.

## 0.1.16 — okunuş kontrolü ve son kullanma tarihi: Doruk Dumlu (#4, #7)

- `dogrula(kaynak, okunus)`: okunuştaki sayıları, ayları, lira ve kuruşu, "yüzde" ve "eksi"yi değere çevirip
  kaynaktaki rakamlarla karşılaştırır (`turkce_normalize/dogrula/`). LLM ile üretilen okunuşu TTS'e göndermeden
  kontrol etmek ve `normalize()` çıktısını etiketsiz metin üstünde denemek için.
- Son kullanma tarihinde başı sıfırlı ay ve dört haneli yıl: `SKT: 03/27`, `03/27'ye kadar geçerli` → "üç yirmi
  yedi(ye)" (önceden "sıfır üç/yirmi yedi"), `SKT: 12/2027` → "aralık iki bin yirmi yedi" (önceden "on iki bölü iki bin
  yirmi yedi"), `SKT: 1/2030` → "ocak iki bin otuz" (önceden ölçek sanılıp "iki bin otuzda bir"), `SKT:03/27`
  boşluksuz da yakalanır. Bağlamsız `03/27` eskisi gibi.

## 0.1.15 — yabancı ve sık kısaltmaların okunuşu

- Okunuşu ne harf harf ne de Türkçe kelime gibi doğru çıkan kısaltmalar için açık okunuş tablosu
  (`OKUNUSU_YAZILI`): `COVID` → "kovid" (önceden "covıd"), `FIFA` → "fifa" ("fıfa"), `UNICEF` → "yunisef"
  ("unıcef"), `AIDS` → "eyds" ("aıds"), `BIST` → "bist" ("beısete"), `KAP` → "kap" ("kaape"), `QR` → "kü ar"
  ("küre"), `SIM` → "sim", `POS` → "pos", `CEO` → "si i o", `VIP` → "vi ay pi", `CNN` → "si en en", `BBC` → "bi bi
  si", `IMF` → "ay em ef", `OECD` → "o e ce de", `OPEC` → "opek", `WHO` → "dabılyu eyç o", `MR` → "emar", `AA` → "a
  a", `İHA` → "iha". Ek okunuşa uyar (`COVID'e` → "kovide"); büyük harfli cümlede (`HABER: POS CİHAZI`) dokunulmaz.
  Liste, Zemberek kısaltma sözlüğünden süzülen kategorilerle (kurum, medya, ekonomi, sağlık, teknoloji) denendi.
- Kısaltma tabloları `normalize.py`'den `kisaltmalar.py`'ye taşındı (700 satır sınırı); eski içe aktarmalar çalışır.

## 0.1.14 — ölçekli tutar ve eğik çizgi: Doruk Dumlu (#5, #6)

- Önünde para simgesi, ardında ölçek olan tutar ölçekle birlikte okunur, birim sona geçer: `₺10,7 milyon` → "on
  virgül yedi milyon lira" (önceden "on lira yetmiş kuruş milyon"), `₺5 milyar` → "beş milyar lira" (önceden "beş
  lira milyar"), `$1,5 milyar` → "bir virgül beş milyar dolar", `₺5 milyarlık` → "beş milyar liralık". Ardından
  bir sayı daha gelen tutar (`₺10 bin 500`) eskisi gibi okunur. (#3)
- Kesir olmayan eğik çizgili sayılar "bölü" ile okunur: karar ve dosya numarası `2012/3165 sayılı` → "iki bin on iki
  bölü üç bin yüz altmış beş sayılı" (önceden "üç bin yüz altmış beşte iki bin on iki"), `2019/1` → "iki bin on dokuz
  bölü bir" (önceden "iki bin on dokuz/bir"), `640/480` → "altı yüz kırk bölü dört yüz seksen". Bir yanı 1900–2099
  arası dört haneli sayı olan ya da iki yanı da 100 ve üstü olanlar kesir sayılmaz; `1/1000` "binde bir", `2/128`
  "yüz yirmi sekizde iki" kalır. `7/24` → "yedi yirmi dört" (önceden "yirmi dörtte yedi"). Son kullanma tarihi iki
  sayı okunur: `12/29'a kadar geçerli`, `SKT: 12/29` → "on iki yirmi dokuz…" (önceden "yirmi dokuzda on ikia");
  bağlamsız `12/29` kesir kalır.
- Kesirden sonraki ek okunuşa uyar: `1/3'ü` → "üçte biri" (önceden "üçte birü"), `Bütçenin 2/3'ü` → "üçte ikisi"
  (önceden "üçte ikiü"), `7/24'e` → "yedi yirmi dörde". (#3)

## 0.1.13 — yüzde: Doruk Dumlu'nun düzeltmesi (#2)

0.1.12'deki yüzde kuralı yerine #2'deki daha kapsamlı çözüm kullanılır:

- Yüzdede noktalı ondalık, düz sayıdaki gibi okunur: `%3.5` → "yüzde üç virgül beş", `%12.75` → "yüzde on iki
  virgül yetmiş beş". Noktadan sonra üç rakam binlik kalır (`%1.250`).
- Sondaki yüzde işareti okunur: `15%`, `15 %` → "yüzde on beş", `2.5%` → "yüzde iki virgül beş", `10-20%` → "yüzde
  on ile yirmi" (0.1.12'de aralık okunmuyordu), `14%'ü` → "yüzde on dördü". `5 % 3` dokunulmaz.

## 0.1.12 — numara ve yüzde

[tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench) ölçümünde kalan altı hata (61/67 → 67/67):

- `numara` sözcüğünden sonraki uzun ya da gruplu numara rakam rakam okunur, gruplar virgülle ayrılır:
  `Başvuru numaranız 20261114` → "iki sıfır iki altı bir bir bir dört" (önceden "yirmi milyon…"),
  `Kargo takip numaranız 7340 1129 58` → "yedi üç dört sıfır, bir bir iki dokuz, beş sekiz", `2024-118734`.
  Beş rakamdan kısa tek sayı değişmez: `Kapı numarası 12` → "on iki".
- Yüzdede noktalı ondalık: `%3.5` → "yüzde üç virgül beş"; sonda yüzde işareti: `15%` → "yüzde on beş".

## 0.1.11 — ondalık, noktalı saat aralığı, kod, T.C., SMS

COSMOS Speech Benchmark yöntemiyle (Whisper large-v3 hakem) yapılan ölçümde çıkan okuma hataları:

- Ondalık kısım yazıldığı gibi okunur: `999,90 liralık` → "dokuz yüz doksan dokuz virgül doksan liralık" (önceden
  sondaki sıfır atılıp "virgül dokuz", dinleyen 999,9 duyuyordu), `3,50` → "üç virgül elli" (önceden "üç virgül beş").
- Eki olmayan noktalı saat aralığı saat okunur: `13.30 ile 17.00` → "on üç otuz ile on yedi" (önceden "on üç virgül üç
  ile on yedi virgül sıfır"), `09.00-12.30`, `13.30 ve 14.00`. Saatler iki haneli olmalı: `1.25 ile 1.50` ondalık kalır.
- Kod ve şifre rakam rakam okunur: `Doğrulama kodunuz 668866` → "altı altı sekiz sekiz altı altı" (önceden "altı yüz
  altmış sekiz bin…", tanıyıcı "660-8866" yazıyordu); aynı sayı metinde yinelenirse o da. `kod`, `şifre`, `parola`,
  `PIN`, `OTP` sözcüklerinden sonra 4–8 rakam; posta kodu sayı gibi okunmayı sürdürür.
- Cümle bölücü noktalı baş harflerde bölmez: `T.C. kimlik…`, `A.Ş.`, `M.Ö. 300` (önceden "T." ayrı cümle olup "te"
  okunuyor, "C. kimlik…" ayrı başlıyordu).
- `T.C.` → "tece" (önceden "te ce"; ayrık okunuşu tanıyıcı "100." yazıyordu), `SMS` → "esemes" (önceden harf harf
  "semese", ardından gelen sözcükle "SMS'e" duyuluyordu), `PIN` → "pin" (önceden "peıne").

## 0.1.10 — milattan önce / sonra

- `M.Ö.` → "milattan önce", `M.S.` → "milattan sonra" (önceden yazıldığı gibi kalıyordu), `MÖ` → "milattan önce"
  (önceden harf harf "meö"). Tek başına `MS` açılmaz (başka anlamları da var).

## 0.1.9 — döviz

- Döviz okunur: `$`, `€`, `£`, `USD`, `EUR`, `GBP`, sayının ardında ya da önünde. `100 $` → "yüz dolar" (önceden
  "yüz $"), `$100'den` → "yüz dolardan" (önceden "$yüz'den"), `25 €` → "yirmi beş avro", `10,5 GBP` → "on sterlin elli
  peni", `$2,450.75` (İngilizce yazım) → "iki bin dört yüz elli dolar yetmiş beş sent", `1.250,50 EUR'dan` → "… avro
  elli sentten" (önceden "virgül beş eurodan"). Avro TDK yazımı: `EUR` artık "avro" okunur ("euro" değil).
- Önde simgede ek sayıya göre yazılır, okunuşta birime uydurulur: `€25'e` → "yirmi beş avroya", `$5'te` → "beş
  dolarda". Para okuma `sayilar.py`'ye taşındı (`para_oku`, `tutar_oku`, `PARA_BIRIMLERI`); ek ekleme kuralı Roma
  rakamıyla ortak (`ek_ekle`).

## 0.1.8 — noktalı kuruş

İlk dış katkı: Doruk Dumlu (#1).

- Noktalı ondalık tutar kuruşla okunur: `2450.75 TL` → "iki bin dört yüz elli lira yetmiş beş kuruş", `12.50₺` →
  "on iki lira elli kuruş" (önceden nokta binlik sanılıyordu: "iki yüz kırk beş bin yetmiş beş lira", "bin iki yüz
  elli lira"). Noktadan sonra üç rakam binlik kalır (`1.250 TL`).
- Tek haneli kuruş onluktur: `1,5 TL` → "bir lira elli kuruş" (önceden "beş kuruş").
- Tam kısım sıfırsa lira söylenmez: `0.99 TL` → "doksan dokuz kuruş" (önceden "doksan dokuz lira"), `0,50 TL'ye` →
  "elli kuruşa". Sınır testleri: `99.9 TL`, `1.250,5 TL`, `12.500 TL`, `1.000.000 TL`.

## 0.1.7 — "dört" yumuşar, ekli Roma rakamı

- Ünlüyle başlayan ekte "dört" "dörd" olur: `4'e` → "dörde", `%14'ü` → "yüzde on dördü", `3.14'e` → "üç virgül on
  dörde", `104'ü` → "yüz dördü" (önceden "dörte", "dörtü"). Sayı adlarından yalnız "dört" yumuşar ("kırka", "üçe").
- Ekli ve yalın Roma rakamı okunur (önceden olduğu gibi kalıp harf harf okunuyordu: "IVe", "XIVün"). Bölüm, madde,
  ek, cilt, faz, tip… sözcüğünden sonra asıl sayı (`Bölüm III'te` → "Bölüm üçte", `Tip II` → "Tip iki"), özel addan
  sonra sıra sayısı (`Louis XIV'ün` → "Lui on dördüncünün", `Henri IV` → "Henri dördüncü"), bağlamsız ekli olan asıl
  sayı (`IV'e` → "dörde"). Tek harfli bağlamsız rakam (`X'e`) ve kara listedekiler (`CV`, `MI`) dokunulmaz.
- Yeni: `roma_ekli_oku(deger, ek, sira)`, `ROMA_BOLUM`; `eki_uydur` ve `roma_coz` sayilar.py'ye taşındı (eski yoldan
  da alınır).

## 0.1.6 — alan adı, saat, baştaki sıfır

- Alan adı uzantısının yerleşik okunuşu: `github.com` → "githab nokta kom" (Türkçe harflerle "com" okunuyor, ses
  modeli "c"yi "dʒ" söylüyordu: "noktacağım"); `.io` → "ay o", `.ai` → "ey ay", `.app` → "ep". Adresteki ünsüzlü parça
  harf harf (`seslen-tr` → "seslen tire tere", `b-c` → "be tire ce"; önceden "tr", "b" okunamıyordu).
- Noktalı saat "saat" sözcüğü olmadan da: ardında zaman eki olan (`06.45'te` → "altı kırk beşte", `12.30'da` → "on
  iki otuzda", `10.00'a` → "ona") ya da sıfırla başlayan (`06.45`) saat; önceden ondalık okunuyordu ("altı virgül
  kırk beşte"). Tek haneli saat ondalık kalır (`3.14'e`).
- Baştaki sıfır okunur: `TR-042` → "tere sıfır kırk iki", `007` → "sıfır sıfır yedi" (önceden "kırk iki", "yedi").
- Birim: `g` → gram, `mg` → miligram, `ml` → mililitre (`250 g un` önceden "ge un").
- Teknik terim: MediaSpeech → "midiya spiç".
- Yeni: `saat_oku(saat, dakika)`, `tam_sayi_oku(sayi)` (sayilar).

## 0.1.5 — kısaltmalar bitişik okunur

- Harf harf okunan kısaltma tek sözcük gibi bitişik yazılır: `TBMM'de` → "tebememede", `TR` → "tere", `CBS'e` →
  "cebeseye" (önceden "te be me mede", "te re", "ce be seye"). Ayrık harf adlarında ses modeli ünlüleri yutuyordu
  ("tbmmede", "ap elli", "sg ka"); seslen-tts ile 18 kısaltma cümlesi × 4 seste okunuş denetiminde takılan 21 → 5.
  Alan adı uzantısı ("ornek.com.tr" → "… tere"), IBAN başı ve teknik metindeki ünsüz kümesi ("seslen-tr") de aynı.
  Ünsüzle biten ya da iki sözcüklü harf adı ayrı kalır (`XQ` → "iks kü", `Ğ` → "yumuşak ge").
- Yeni: `harfleri_oku(kelime)`.

## 0.1.4 — belge ve teknik metin

Gerçek makaleler (Markdown) seslendirilirken çıkan hatalardan:
- **Belge okuyucu** (`okunur_metin`, `paragraflar`): Markdown / HTML belge okunacak düz metne çevrilir. Yorum, kod
  bloğu, etiket satırı (#EVREN) atılır; başlık ve liste maddesi kendi cümlesi olur; numaralı madde sıra sayısıyla
  başlar ("1. …" → "Birincisi: …"); tablo satır satır, başlıklarıyla okunur; web adresi yalnız alan adıyla.
- **`uzun_cumleyi_bol`**: uzun cümle noktalı virgül, virgül ya da sözcük sınırından bölünür (modelin işaret sınırı).
  **`virgulden_bol`**: uzun cümle virgül / noktalı virgül / iki noktadan kısa parçalara (seslendirici ayrı okur).
- **Okunabilir büyük harfli yazım sözcük gibi okunur**: "EVREN'in" → "evrenin", "TÜİK", "ODTÜ" (başta ünsüz kümesi,
  üç ünsüz yan yana ya da az ünlü varsa eskisi gibi harf harf: "TBMM", "KPSS", "EPDK"). "LLM" → "elelem".
- Cümle bölücü küçük harfle devam eden yerde bölmez ("XX. yüzyıl"); cümle sonundaki noktalı ondalık bozulmaz
  ("ODbL 1.0." eskiden "on" okunuyordu).
- **Teknik yazımlar** (`teknik_uygula`, normalize'nin 4b adımı): sözcük içi tire boşluk olur ("Sentinel-2" →
  "Sentinel iki", "Ar-Ge" → "Ar Ge"; aralık ve tarih değişmez), sürüm ("v0.2.1" → "ve sıfır nokta iki nokta bir"),
  model adı ("Qwen2.5" → "kuven iki nokta beş", "Llama 3.1" → "lama üç nokta bir"), sayıdan sonra birim ("10 m" →
  "on metre", "24 kHz", "16 GB"), ondalıklı aralık ("2,5–5" → "iki virgül beş ile beş"), "+" ve "→", ünsüz kümesi
  harf harf ("seslen-tr" → "seslen te re").
- **Teknik kısaltma ve terimler** (`TEKNIK_KISALTMALAR`, `TEKNIK_TERIMLER`): "LLM" → "elelem", "NLP", "RAG", "GPS",
  "WER"; prompt engineering, fine-tuning, benchmark, PyTorch, PyPI, LinkedIn, Hugging Face, OpenStreetMap,
  Copernicus atıf satırı… Türk kulağına doğru gelen yazımla. Paket adları Türkçe harfleriyle ("turkce-uslup" →
  "türkçe üslup", "turkce-tts-sinav" → "… sınav").
- **Karışık harfli kısaltma** harf harf ("ODbL" → "o de be le", "PhD" → "pe he de"); ".0" ile biten noktalı sayı
  addan sonra sürümdür ("Common Voice 27.0" → "yirmi yedi nokta sıfır"; Türkçede ondalık virgülle yazılır).
- Numaralı başlık da sıra sayısıyla ("## 2. Başlık" → "İkincisi: Başlık"); cümle bölücü yalnız sıra numarasından
  oluşan cümle üretmez ('2. "Bilmiyorum…"' bölünüp tek başına "iki." okunuyordu).
- Şemasız web adresinin yolu okunmaz ("evren.ssyz.org.tr/users/u43bd…" → yalnız alan adı).
- "Qwen2.5 da karşılaştırıldı": bağlaç "da" artık "dekar" okunmuyor (rakam bir ada bitişikse ölçü değil).

## 0.1.3 — yabancı adlar

- Gömülü sözlüğe sık geçen yabancı kişi, yer ve marka adları eklendi (`YABANCI_ADLAR`, 87 ad): `Michael
  Jackson'ın` → "Maykıl Ceksının", `Sophie` → "Sofi", `Kenji` → "Kenci", `New York` → "Nevyork". Önceden Türkçe
  harf okunuşuyla okunuyordu ("miça cakson", "sopiye"). Türkçe adla karışabilenler (Can, Mark, Jean) eklenmedi.

## 0.1.2 — para eki

- Para ekinin uyumu: ek "TL"ye göre yazılır, okunuşta lira / kuruşa uydurulur (`10,50 TL'den` → "on lira elli
  kuruştan", `20 TL'ye` → "yirmi liraya"; önceden "kuruşden", "liraye"). `eki_uydur()` ünlü uyumu, sertleşme ve
  kaynaştırma harfi düşmesiyle.

## 0.1.1 — belgeler

- README ve CHANGELOG koda göre güncellendi (kurulum, kullanım, API, düzen); kod davranışı değişmedi.

## 0.1.0 — ilk açık sürüm

- İlk yayın (PyPI: `turkce-normalize`). Ayrıntılar README'de.
- `normalize()`: sayı, ondalık, sıra sayısı, para, yüzde, tarih (ISO ve tireli dahil), saat (noktalı saat
  "saat" sözcüğünden sonra), telefon, IBAN, kısaltma ve birim, Roma rakamı, kesir (ekli kesir: `1/2'si` →
  yarısı), aralık ve skor, eksi sayı, büyük harfli kısaltma (K → "ka"), e-posta ve web adresi, simgeler,
  sürüm numarası (`1.2.3`), `24/7`; coğrafi gösterimler (koordinat, ölçek, pafta, EPSG/UTM, alan birimi).
- Gömülü CBS/yazılım telaffuz sözlüğü ve `sozluk_birlestir`.
- LLM akışı için kısaltma farkında cümle ayırıcı (`CumleAyirici`, `cumleleri_ayir`, `cumle_akisi`,
  `cumle_akisi_async`) ve `[dur]` duraklama işaretleri.
- Komut satırı: `turkce-normalize` / `python -m turkce_normalize` (`--cografi-kapali`).
- Bağımlılık yok; Python 3.9+. Testler GitHub Actions'ta 3.9 ve 3.12 ile.
