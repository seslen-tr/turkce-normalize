# turkce-normalize

> **English:** Turkish text normalization for text-to-speech. Expands numbers, dates, times, currency, abbreviations, Roman numerals, fractions, e-mail and web addresses into how they are read aloud, following Turkish rules (`14:30'da` → `on dört otuzda`). No dependencies, Python 3.9+, includes an abbreviation-aware sentence splitter for streaming LLM output.

TTS (metinden sese) modelleri için Türkçe metin normalizasyonu.

Chatterbox, XTTS, Piper, StyleTTS2 gibi açık kaynak modeller SSML desteklemez
ve `1.250,50 ₺`, `14:05`, `XX. yüzyıl`, `TBMM'de` gibi gösterimleri Türkçe
kurallarına göre okuyamaz. Bu paket metni modele göndermeden önce "okunur"
hale getirir:

```text
Toplantı 14:30'da, %18 KDV dahil 1.250,50 ₺.
→ Toplantı on dört otuzda, yüzde on sekiz katma değer vergisi dahil bin iki yüz elli lira elli kuruş.
```

- Bağımlılığı yoktur (yalnızca standart kütüphane), Python 3.9+.
- Kurallar sıralıdır ve her biri testlerle sabitlenmiştir.
- Akış halinde gelen LLM çıktısı için kısaltma farkında bir cümle ayırıcı içerir.

## Kurulum

```bash
pip install turkce-normalize     # PyPI
pip install .                    # ya da depo kökünde, kaynaktan
```

## Kullanım

```python
from turkce_normalize import normalize

normalize("Sözleşme 15.03.2026 tarihinde yenilenecek.")
# 'Sözleşme on beş mart iki bin yirmi altı tarihinde yenilenecek.'

normalize("XX. yüzyılda II. Abdülhamit 1876-1909 arasında hüküm sürdü.")
# 'yirminci yüzyılda ikinci Abdülhamit bin sekiz yüz yetmiş altı ile bin dokuz yüz dokuz arasında hüküm sürdü.'

normalize("TBMM'de TRT ve NATO konuşuldu.")
# 'tebememede terete ve nato konuşuldu.'
```

Komut satırından:

```bash
python -m turkce_normalize "Tarifte 1/2 kilo un, 3/4 su bardağı süt var."
# Tarifte yarım kilo un, dörtte üç su bardağı süt var.

echo "3-5 kişilik ekip -5 derecede çalıştı." | python -m turkce_normalize
# üç beş kişilik ekip eksi beş derecede çalıştı.
```

Paket kurulunca aynı iş `turkce-normalize "metin"` komutuyla da yapılır. Metin verilmezse
standart girdi satır satır okunur. `--cografi-kapali` koordinat, ölçek, pafta ve EPSG
kurallarını kapatır (`cografi=False`); `--version` sürümü yazar.

### Seçenekler

```python
normalize(metin,
          telaffuz=None,             # telaffuz sözlüğü (varsayılan: gömülü CBS/yazılım sözlüğü)
          cografi=True,              # koordinat, ölçek, pafta, EPSG kuralları
          kisaltma_harf_harf=True)   # "TBMM" -> "tebememe"
```

### Sayı okuma

```python
from turkce_normalize import sayi_oku, sira_oku, ondalik_oku, rakamlari_tek_tek

sayi_oku(1250)            # 'bin iki yüz elli'
sayi_oku(1_000_000)       # 'bir milyon'
sira_oku(21)              # 'yirmi birinci'
ondalik_oku(3, "05")      # 'üç virgül sıfır beş'
rakamlari_tek_tek("0212") # 'sıfır iki bir iki'
```

### Cümle ayırıcı (LLM akışı için)

Cevabın tamamı bitmeden ilk cümle seslendirilmeye başlasın diye. `Sn. Dr.`
gibi kısaltmalarda ve `15.03.2026` gibi tarihlerde bölmez; 12 karakterden
kısa cümleleri ("Evet.") sonrakiyle birleştirir.

```python
from turkce_normalize import CumleAyirici, cumleleri_ayir

ayirici = CumleAyirici()
for parca in llm_akisi:                 # token token gelen metin
    for cumle in ayirici.push(parca):
        seslendir(normalize(cumle))
for cumle in ayirici.flush():
    seslendir(normalize(cumle))

cumleleri_ayir("Merhaba. Sn. Dr. Ayşe Yılmaz geldi! Devam edelim mi?")
# ['Merhaba. Sn. Dr. Ayşe Yılmaz geldi!', 'Devam edelim mi?']
```

`cumle_akisi(iterable)` ve `cumle_akisi_async(async_iterable)` aynı işi
üreteç olarak yapar.

### Duraklama işaretleri

SSML olmayan modellerde duraklamayı kendin kurmak için metni `[dur]`
işaretlerinden böler:

```python
from turkce_normalize import isaretleri_ayir, isaretleri_temizle

isaretleri_ayir("Sorgu bitti. [dur:0.8] Toplam 340 hektar.")
# [Parca(metin='Sorgu bitti.', duraklama=0.8), Parca(metin='Toplam 340 hektar.', duraklama=0)]

isaretleri_temizle("Sorgu bitti. [dur:0.8] Toplam.")   # altyazı için
# 'Sorgu bitti. Toplam.'
```

`[dur]` tek başına 0,45 sn'dir; üst sınır 5 sn. Bilinmeyen işaretler
(`[vurgu]`) bilerek silinmez — model okur, sen hatayı duyarsın.

### Telaffuz sözlüğü

Gömülü sözlük CBS ve yazılım jargonunu Türk kulağına doğru gelen yazımla
değiştirir (`shapefile` → `şeypfayl`, `WMS` → `ve me se`, `API` → `ey pi ay`).
Sık geçen yabancı adları da Türkçedeki okunuşuyla yazar (`YABANCI_ADLAR`: `Michael Jackson'ın` → Maykıl
Ceksının, `Sophie` → Sofi, `New York` → Nevyork); Türkçe adla karışabilenler (Can, Mark) sözlükte yok.
Kendi terimlerini ekleyebilirsin:

```python
from turkce_normalize import normalize, sozluk_birlestir, VARSAYILAN_SOZLUK

sozluk = sozluk_birlestir(VARSAYILAN_SOZLUK, {"KENTGIS": "kent cis"})
normalize("KENTGIS açılıyor.", telaffuz=sozluk)    # 'kent cis açılıyor.'
```

Eşleşme büyük/küçük harf duyarsızdır; ek almış kelimeler (`APIyi`) bölünmez.

### Okunuşu doğrulama

`dogrula(kaynak, okunus)` okunuştaki sayıları, ayları, lira ve kuruşu, "yüzde" ve "eksi"yi yeniden değere çevirir ve
kaynaktaki rakamlarla karşılaştırır. Kelime seçimine bakmaz, referans okunuş istemez. Sayıları bir dil modeline
yazdırıyorsan, okunuş tutmadığında `normalize()` okunuşuna dönmek için kullanılır:

```python
from turkce_normalize import dogrula

dogrula("Borcunuz 3.250 TL.", "Borcunuz üç bin iki yüz elli lira.")   # True
dogrula("Borcunuz 3.250 TL.", "Borcunuz üç iki yüz elli lira.")       # False
dogrula("Saat 14:30'da.", "Saat on dört buçukta.")                    # True

okunus = llm_okunusu(metin)
if not dogrula(metin, okunus):
    okunus = normalize(metin)
```

Açık bir sıra sayısı sıra ekiyle söylenmelidir: `dogrula("3. taksit ödendi.", "üç taksit ödendi.")` False döner. Büyük
harften önce yalnız `normalize()`ın sıra sayısı okuduğu yerlerde aranır ("Takım 3. Lig'de"); "10. Köy" için asıl sayı
da kabul edilir.

Bilinen sınırları (yabancı para birimlerinin alt birimleri, gruplanabilen düz rakam dizileri, kesirler ve Roma
rakamları) `turkce_normalize/dogrula/__init__.py` dosyasının başında yazılı.

Ölçüm: [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench) üzerinde bench'in kabul ettiği
111 okunuşun hiçbiri reddedilmez; yedi sistemin sayıları yanlış 146 çıktısından 23'ü kabul edilir (hepsinde
rakamlar sırasıyla söylenmiş, yanlış olan üslup). Yeniden üretmek için:

```
python araclar/dogrula_olcu.py --bench ../tr-tts-norm-bench --sinav ../turkce-tts-sinav
```

## Desteklenen gösterimler

| Gösterim | Örnek | Okunuş |
|---|---|---|
| Tam sayı | `1.250` | bin iki yüz elli |
| Ondalık | `3,5` / `3,05` | üç virgül beş / üç virgül sıfır beş |
| Sıra sayısı | `3. madde`, `7.sınıf`, `3 üncü` | üçüncü madde, yedinci sınıf, üçüncü |
| Büyük harften önce | `2. Dünya Savaşı`, `Kanunun 5. Maddesi` | ikinci Dünya Savaşı, Kanunun beşinci Maddesi |
| Sıra sayısı dizisi | `1., 2. ve 3. kat` | birinci, ikinci ve üçüncü kat |
| Ekli sıra sayısı | `3.sü`, `1.liği`, `Türkiye 2.si` | üçüncüsü, birinciliği, Türkiye ikincisi |
| Para | `1.250,50 ₺`, `2.360 TL`, `100 TRY` | bin iki yüz elli lira elli kuruş |
| Döviz | `25 €`, `$100'den`, `10,5 GBP` | yirmi beş avro, yüz dolardan, on sterlin elli peni |
| Ölçekli tutar | `₺10,7 milyon`, `$1,5 milyar` | on virgül yedi milyon lira, bir virgül beş milyar dolar |
| Yüzde | `%18`, `% 18,5`, `%3.5`, `15%` | yüzde on sekiz |
| Tarih | `15.03.2026`, `15/03/2026` | on beş mart iki bin yirmi altı |
| Saat | `14:05`, `09:00'da` | on dört sıfır beş, dokuzda |
| Telefon | `0212 555 44 33`, `0212-555-44-33` | sıfır iki bir iki beş beş beş … |
| IBAN | `TR33 0006 …` | tere üç üç sıfır sıfır … |
| Kısaltma (sözlük) | `KDV`, `Dr.`, `vb.`, `Mah.` | katma değer vergisi, doktor, ve benzeri, mahallesi |
| Birim | `12 km`, `85 m²`, `5 kg` | on iki kilometre, … metrekare, … kilogram |
| **Roma rakamı** | `XX. yüzyıl`, `II. Abdülhamit` | yirminci yüzyıl, ikinci Abdülhamit |
| **Kesir** | `1/2 kilo`, `1/4`, `3/4`, `1/6`, `2 1/2` | yarım kilo, çeyrek, dörtte üç, altıda bir, iki buçuk |
| **Aralık** | `3-5 kişi`, `2020-2025`, `3-5. maddeler` | üç beş kişi, … ile …, üçüncü ile beşinci |
| **Eksi sayı** | `-5 derece` | eksi beş derece |
| **Büyük harfli kısaltma** | `TBMM'de`, `CHP`, `NATO` | tebememede, cehepe, nato |
| **E-posta** | `ali.veli@ornek.com.tr` | ali nokta veli et ornek nokta kom nokta tere |
| **Web adresi** | `https://www.ornek.gov.tr/harita` | ornek nokta gov nokta tere bölü harita |
| **Simgeler** | `2+2=4`, `&`, `25°C`, `±0,5` | iki artı iki eşittir dört, ve, yirmi beş derece, artı eksi … |
| Koordinat | `39.9334, 32.8597` | enlem otuz dokuz virgül dokuz üç üç dört, boylam … |
| Derece-dakika-saniye | `39°56'12"K` | otuz dokuz derece elli altı dakika on iki saniye kuzey |
| Ölçek | `1/25.000`, `1:1000` | yirmi beş binde bir, binde bir |
| Pafta kodu | `G22-b-14c-2d` | ge yirmi iki be on dört ce iki de |
| EPSG / UTM | `EPSG:5254`, `UTM 35N` | e pe es ge beş iki beş dört, u te me otuz beşinci dilim kuzey |
| Alan birimi | `340 ha`, `12 da` | üç yüz kırk hektar, on iki dekar |

Kalın satırlar kaynak projede olmayıp bu pakette eklenenlerdir. Ayrıntıları:

### Roma rakamları

Yalnızca **ardından nokta gelen** geçerli Roma rakamları (I–MMMM) sıra sayısı
olarak okunur:

- Nokta ve ardından **küçük harfle** başlayan kelime: `XX. yüzyıl` → yirminci yüzyıl.
- Nokta ve ardından **büyük harfle** başlayan kelime (hükümdar sırası): yalnızca
  I, V, X harflerinden oluşan ve 39'u aşmayan rakamlar: `III. Selim` → üçüncü Selim,
  `I. Dünya Savaşı` → birinci Dünya Savaşı.
- Tek harfli rakam büyük harfli bir kelimeden sonra geliyorsa isim baş harfi
  sayılır (`Mehmet V. Delibaş` değişmez); `Sultan`, `Kral`, `Papa` gibi
  unvanlar (`UNVANLAR`) istisnadır.
- `MI`, `CD`, `CM`, `MM`, `DIV` … gibi kelime/kısaltma olabilenler kara
  listededir (`ROMA_KARA_LISTE`).

### Kesirler

- `1/2` → yarım, `1/4` → çeyrek; ötekiler "payda + bulunma eki + pay":
  `3/4` → dörtte üç, `2/3` → üçte iki, `1/6` → altıda bir, `3/40` → kırkta üç.
- Bulunma eki ünlü uyumuna ve ünsüz benzeşmesine uyar (`bulunma_eki()`):
  ç, f, h, k, p, s, ş, t'den sonra **te/ta**, diğerlerinde **de/da**.
- Tam sayılı kesir: `2 1/2` → iki buçuk, `3 3/4` → üç tam dörtte üç; `½ ¼ ¾`
  karakterleri de okunur.
- Yalnızca **bayağı kesirler** (pay < payda) okunur; `15/03` dokunulmaz. `24/7` → yirmi dört yedi, `7/24` → yedi yirmi
  dört.
- Kesir sayılmayanlar "bölü" okunur: bir yanı 1900–2099 arası dört haneli sayı olan (`2012/3165 sayılı` → iki bin on iki
  bölü üç bin yüz altmış beş) ya da iki yanı da 100 ve üstü olan (`640/480` → altı yüz kırk bölü dört yüz seksen).
  `1/1000` → binde bir, `2/128` → yüz yirmi sekizde iki.
- Son kullanma tarihi iki sayı okunur: `SKT: 12/29`, `12/29'a kadar geçerli` → on iki yirmi dokuz(a), `SKT: 03/27` → üç
  yirmi yedi; yıl dört haneliyse ay adıyla: `SKT: 12/2027` → aralık iki bin yirmi yedi. Bağlamsız `12/29` kesirdir.
- Ekli kesir: `1/2'si` → yarısı, `1/4'ü` → çeyreği, `3/4'ü` → dörtte üçü, `2/3'ü` → üçte ikisi.
- Tarih (`15/03/2026`) ve ölçek (`1/25.000`, `1:1000`) kuralları önce çalışır. Son kullanma tarihi ölçekten de
  önce okunur: `SKT: 1/2030` → ocak iki bin otuz.
- Adreste kapı numarası: `No: 5/7` → No: beş bölü yedi.

### Aralıklar

- İki sayı da 100 veya küçük ve ilki küçükse günlük konuşmadaki gibi:
  `3-5 kişi` → üç beş kişi, `10–20 dakika` → on yirmi dakika.
- Diğerleri "X ile Y": `2020-2025` → iki bin yirmi ile iki bin yirmi beş,
  `1.000-2.000 TL` → bin ile iki bin lira.
- Sıra sayısı aralığı: `3-5. maddeler` → üçüncü ile beşinci maddeler, `5.-8. sıra` → beşinci ile sekizinci sıra.
  Tek noktalı yazım büyükten küçüğe yalnız yüzyıl, binyıl ve asırda sıra sayısıdır: `MÖ 7-3. yüzyıllar` → milattan önce
  yedinci ile üçüncü yüzyıllar.
- Saat ve tarih aralığı: `14:30-15:30` → on dört otuz ile on beş otuz;
  yüzde aralığı: `%10-20` → yüzde on ile yirmi.
- İlki büyük ya da eşitse skor gibi okunur: `3-1` → üç bir. Sıfırla başlıyorsa (kod)
  veya ikiden fazla sayı tireyle bağlıysa (`0212-555-44-33`) aralık sayılmaz.
- Önünde harf/rakam olmayan tire eksi işaretidir: `-5 derece` → eksi beş derece.
  Kesme ekli sayıda yalnız belli kalıplarda: hava, sıcaklık, otopark, bakiye gibi bir ölçü sözünün yanında
  (`Hava -5'e düştü` → eksi beşe), `-5'ten -10'a` çiftinde, `Faiz -0,5'te` gibi sıfırlı ondalıkta ve metnin başındaki
  `-1'inci kat`ta. Ölçü sözünde sayıdan sonrası da uymalı: `Hava -3'e kadar açık` → üçe, `Fırın sıcaklığı -200'e` →
  iki yüze. Ötekilerde okunmaz: `-7'de gel` → yedide.

### Büyük harfli kısaltmalar

- 2–5 büyük harften oluşan tokenlar Türkçe harf adlarıyla, tek sözcük gibi bitişik okunur:
  `TBMM` → tebememe, `AKP` → akape (0.1.5'e kadar ayrıktı, "te be me me"; ses modelleri ayrık harf adlarında
  ünlüleri yutuyordu). Ünsüzle biten ya da iki sözcüklü harf adı ayrı kalır: `XQ` → iks kü. `harfleri_oku`
  aynı işi tek başına yapar. Harf adları: a, be, ce, çe, de, e, fe,
  ge, yumuşak ge, he, ı, i, je, ka, le, me, ne, o, ö, pe, re, se, şe, te, u, ü,
  ve, ye, ze; Q kü, W çift ve, X iks. K kısaltmalardaki yaygın okunuşla "ka"dır
  (TDK alfabesinde "ke"); `HARF_OKUNUSU["K"] = "ke"` ile değiştirilebilir.
- Kesmeden sonraki ek okunuşa bitişir: `TBMM'de` → tebememede,
  `ABD'li` → abedeli.
- Kelime gibi okunan kısaltmalar (`KELIME_GIBI_OKUNANLAR`) harf harf okunmaz,
  modelin hecelememesi için küçük harfe çevrilir: NATO, NASA, AFAD, TOKİ,
  BOTAŞ, TEDAŞ, İSKİ, ASKİ, ODTÜ, YÖK, TÜİK, İŞKUR, MİT, ASELSAN, TÜBİTAK,
  HAVELSAN, ROKETSAN, KOSGEB … `ÖSYM`, `SGK`, `İETT`, `PTT`
  harf harf okunur.
- Ne harf harf ne de Türkçe kelime gibi doğru çıkanların okunuşu açıkça yazılıdır
  (`OKUNUSU_YAZILI`): COVID → kovid, FIFA → fifa, UNICEF → yunisef, BIST → bist,
  QR → kü ar, CEO → si i o, CNN → si en en, MR → emar. Ek okunuşa uyar: `COVID'e` → kovide.
  Bağlama göre anlamı değişenler (MS, BT) bilerek listede yok.
- Büyük harfle yazılmış sıradan kelimeler (`UYARI`, `VE`, `MI` …,
  `BILINEN_KELIMELER`) ve bunların komşusu olan büyük harfli kelimeler
  (`GELDİ MI`) kısaltma sayılmaz. 6+ harfli tokenlar ve yalnızca I/V/X'ten
  oluşanlar (Roma rakamı) dokunulmaz.
- Sözlükteki kısaltmalar (`KDV`, `TL`, `IBAN` …) önce gelir.
- Listeler genişletilebilir kümelerdir:

  ```python
  from turkce_normalize import KELIME_GIBI_OKUNANLAR, BILINEN_KELIMELER
  KELIME_GIBI_OKUNANLAR.add("TEKNOFEST")
  BILINEN_KELIMELER.add("KAMPANYA")
  ```

### E-posta ve web adresi

- `@` → et, `.` → nokta, `/` → bölü, `-` → tire, `_` → alt çizgi.
- `http(s)://` ve `www.` atılır; sorgu (`?…`) ve çapa (`#…`) okunmaz.
- Son etiket iki harfli ülke uzantısıysa harf harf okunur (`tr` → te re);
  `com`, `gov`, `org` yazıldığı gibi kalır.
- Şemasız alan adları yalnızca küçük harfle ve bilinen bir uzantıyla
  (`com`, `net`, `org`, `gov`, `edu`, `tr`, `io` …) yazılmışsa yakalanır.
- Adres parçaları sonra telaffuz sözlüğünden geçer: `rapor.pdf` → rapor nokta pe de fe.

### Simgeler

`&` → ve; `+` iki sayı arasında → artı (`+90` gibi önekler dokunulmaz);
`=` → eşittir; `°C` / `℃` → derece; `°F` → derece fahrenhayt;
sayıdan sonra `°` → derece; `±` → artı eksi.

## Kural sırası

Sıra rastgele değildir; bütün bir birim olan gösterimler sayı kurallarından
önce gelir, yoksa içlerindeki rakamlar genel kurallara yem olur:

1. e-posta ve web adresi → 2. sıcaklık, sıra sayısının bitişik ve ekli yazımları → 3. coğrafi gösterimler →
4. telaffuz sözlüğü → 5. IBAN → 6. telefon → 7. tarih ve saat (ISO ve tireli tarih dahil) →
8. simgeler → 9. kesirler → 10. aralıklar → 11. eksi sayılar → 12. para →
13. yüzde → 14. kısaltmalar ve birimler → 15. Roma rakamları →
16. büyük harfli kısaltmalar → 17. sıra sayıları → 18. ondalık →
19. tam sayılar → 20. kesme işaretinin kaldırılması

## Sınırlamalar

- Ek uyumu yapılmaz: `5'te` → beşte doğru çıkar çünkü ek zaten okunuşa göre
  yazılmıştır; ama yanlış yazılmış ekler düzeltilmez.
- Nokta, ardından tam üç rakam geliyorsa binlik ayırıcıdır (`3.500` → üç bin beş yüz);
  aksi halde İngilizce usulü ondalık sayılır (`3.5` → üç virgül beş). Üç ve daha fazla
  noktalı grupta üç rakamlı olmayan grup varsa sürüm numarasıdır (`1.2.3` → bir nokta iki
  nokta üç). Noktalı saat "saat" sözcüğünden sonra (`saat 14.30`), ardında zaman eki
  varsa (`06.45'te` → altı kırk beşte, `10.00'a` → ona; saat iki haneli) ya da sıfırla başlıyorsa
  (`06.45`) tanınır.
- Baştaki sıfır okunur (`TR-042` → tere sıfır kırk iki, `007` → sıfır sıfır yedi); tek `0`, binlik
  ayırıcılı sayı ve `/`den sonraki gün-ay (`15/03`) değişmez.
- Boşluksuz yazımda sıra sayısı yalnız bilinen adlardan önce okunur (`7.sınıf`, `90.dakikada`, `2.el`; liste
  `sayilar.py` içinde `_SIRA_ADI`); numara ve süre bunun dışındadır (`No:12.daire 5`, `30.gün içinde`). Ay adı ve büyük
  harfli kelime önce ayrılır (`29.ekimde`, `100.Yıl Mahallesi`), öteki küçük harfli kelimeler bitişik kalır (`5.kg`).
- `2.si`, `20.sinde`, `5.lik` gibi asıl sayıyla da kurulabilen yazımlar yalnız sıralama sözünün ya da başka bir sıra
  sayısının yanında sıra sayısıdır:
  `Türkiye 2.si` → Türkiye ikincisi, `3.lük maçı` → üçüncülük maçı, ama `her ay 20.sinde` → her ay yirmisinde.
- Büyük harften önce `N.` cümle sonu ve liste numarası da olabildiğinden yalnız açık öbeklerde sıra sayısıdır
  (`sayilar.py` içinde `_KURUM` ve `_SIRALI_OBEK`): mahkeme, noterlik ve askerî birlik, dünya savaşı, hastane
  servisi, uluslararası kongre, ya da komşusu göstereni (`Kanunun 5. Maddesi`, `Adresiniz 1456. Sokak`, `3. Adım:
  Kartınızı takın`). Ötekiler asıl sayı okunur: `3. Kat görevlisi`, `10. Köy`, `4. Levent`, `312. Sokak kapalı`.
  Liste numarası komşu numaralardan anlaşılır; tek başına verilen `2. Aile Mahkemesi'ne başvurun` maddesi sıra sayısı
  okunur.
- `N.,` yalnız ardından bir `N. kelime` geliyorsa sıra sayısıdır: `1., 2. ve 3. kat`.
- Kısaltmadan ya da okunurken küçük harfe dönen başka bir kelimeden önceki `N.` sıra sayısıdır (`47. ABD Başkanı`,
  `7. SINIF`). Cümle sonu olduğu belliyse asıl sayıdır: miktar ya da numara sözünden sonra (`yüzde 31. İSKİ`, `KALAN
  DAKİKANIZ: 140. DÖNEM SONU`), unvandan önce (`sayısı 8. Dr. Ali`), ondalıkta ve listede (`1. SMS 2. KDV`). Öteki cümle
  sonları ayırt edilmez (`Yaralanan 8. AFAD duyurdu` → sekizinci).
- `N.` yazımı ve Roma rakamı için ardından bir kelime gelmesi gerekir; cümle
  sonundaki `XIV.` dokunulmaz.
- Ekli ya da yalın Roma rakamı: bölüm sözcüğünden sonra asıl sayı (`Bölüm III'te` → Bölüm üçte), özel
  addan sonra sıra sayısı (`Louis XIV'ün` → Lui on dördüncünün); bağlamsız ekli olan asıl sayı (`IV'e` →
  dörde). Tek harfli bağlamsız rakam (`X'e`) dokunulmaz.
- Cümle başındaki büyük harf, dönüştürülen kelimeyle birlikte kaybolur
  (`XX. yüzyıl` → yirminci yüzyıl).
- Büyük harfli kısaltma tespiti sezgiseldir: listede olmayan 2–5 harfli büyük
  harfli sıradan kelimeler harf harf okunabilir; tamamı büyük harfle yazılmış
  metinlerde `kisaltma_harf_harf=False` kullanın. Tek harfli Roma rakamı bir
  ismin baş harfiyle karışabilir (`romanı V. Hugo yazdı`).
- Tam sayılı ekli kesir (`2 1/2'si`) düzeltilmez.
- Şemasız alan adlarında Türkçe karakter (IDN) desteklenmez.
- İngilizce normalizasyon kapsam dışıdır; metin Türkçe kabul edilir.

## Testler

```bash
python -m unittest discover -s tests     # ya da: pytest -q (CI'daki gibi)
```

`tests/test_parite.py` kaynak TypeScript projesindeki testlerin birebir
karşılığıdır (beklenen çıktılar aynı); `tests/test_yeni.py` bu pakette
eklenen özellikleri ve yanlış pozitifleri sabitler. GitHub Actions testleri
Python 3.9 ve 3.12'de çalıştırır.

Bu testlerden derlenen 128 örnek [turkce-tts-sinav](https://github.com/seslen-tr/turkce-tts-sinav)
içinde `normalizasyon_sinavi` olarak başka sistemlerin ölçülmesi için de yayımlanır
(bu paket 128/128 geçer).

## Düzen

| Dosya | İçerik |
|---|---|
| `turkce_normalize/normalize.py` | `normalize()` ve kural sırası; kısaltma, birim, Roma rakamı, kesir, aralık, simge, e-posta/adres kuralları |
| `turkce_normalize/kisaltmalar.py` | kısaltma tabloları: açılımlar, birimler, kelime gibi okunanlar, okunuşu yazılı olanlar, kısaltma sayılmayan kelimeler |
| `turkce_normalize/sayilar.py` | sayı, sıra sayısı, ondalık okuma; harf adları, bulunma eki, Türkçe büyük/küçük harf |
| `turkce_normalize/cografi.py` | koordinat, ölçek, pafta, EPSG/UTM, alan birimleri |
| `turkce_normalize/telaffuz.py` | gömülü CBS/yazılım telaffuz sözlüğü, yabancı adlar, `sozluk_birlestir` |
| `turkce_normalize/cumle.py` | kısaltma farkında cümle ayırıcı (LLM akışı); cümle sonundaki sayının imi |
| `turkce_normalize/isaretler.py` | `[dur]` duraklama işaretleri |
| `turkce_normalize/dogrula/` | `dogrula()`: okunuştaki değerleri kaynaktaki rakamlarla karşılaştırma |
| `turkce_normalize/__main__.py` | komut satırı |
| `araclar/dogrula_olcu.py` | `dogrula()` ölçümü: tr-tts-norm-bench ve turkce-tts-sinav |
| `tests/` | `test_parite.py`, `test_yeni.py`, `test_belge.py`, `test_dogrula.py` |

## Kardeş projeler

[seslen-tts](https://github.com/seslen-tr/seslen-tts) bu paketi
[turkce-vurgu](https://github.com/seslen-tr/turkce-vurgu) üzerinden kullanır: `pip install "turkce-vurgu[tam]"`
kuruluysa metin okunuşa çevrilmeden önce bu paketle hazırlanır. Diğerleri:
[turkce-duygu](https://github.com/seslen-tr/turkce-duygu) · [turkce-uslup](https://github.com/seslen-tr/turkce-uslup) ·
[turkce-plbert](https://github.com/seslen-tr/turkce-plbert) · [turkce-tts-sinav](https://github.com/seslen-tr/turkce-tts-sinav)

## Lisans

MIT — bkz. [LICENSE](LICENSE).

---

## English summary

**turkce-normalize** is a dependency-free Python (3.9+) text normalizer that
prepares Turkish text for TTS engines without SSML support (Chatterbox, XTTS,
Piper, StyleTTS2…). It spells out numbers, ordinals, decimals, money, percent,
dates, times, phone numbers, IBANs, abbreviations and units; Roman numerals
(`XX. yüzyıl` → "yirminci yüzyıl"), fractions with correct vowel harmony
(`3/4` → "dörtte üç"), numeric ranges, negative numbers, all-caps acronyms read
letter by letter with Turkish letter names (`TBMM'de` → "te be me mede", with a
configurable list of acronyms read as words such as NATO, TÜBİTAK), e-mail
addresses and URLs, common symbols, and GIS notation (coordinates, map scale,
sheet codes, EPSG/UTM). It also ships an abbreviation-aware streaming sentence
splitter for LLM output and an inline pause-marker parser (`[dur:0.8]`).

```python
from turkce_normalize import normalize
normalize("Toplantı 14:30'da, %18 KDV dahil 1.250,50 ₺.")
# 'Toplantı on dört otuzda, yüzde on sekiz katma değer vergisi dahil bin iki yüz elli lira elli kuruş.'
```

Install: `pip install turkce-normalize`. CLI: `turkce-normalize "metin"` or `python -m turkce_normalize "metin"`.
Tests: `python -m unittest discover -s tests`. License: MIT.
