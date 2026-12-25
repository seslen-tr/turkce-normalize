"""
Okunuş, kaynak metindeki sayıları söylüyor mu? Bir normalizasyon çıktısının kontrolü; normalizasyon değil.

Sayıları bir dil modeline yazdıran bir sesli asistan, her cevabı seslendirmeden önce kontrol edebilir: okunuştaki
sayıları yeniden değere çevirir, kaynaktaki rakamlarla karşılaştırır, tutmazsa ``normalize()`` okunuşuna döner.
Referans okunuş gerekmez; kaynak metin yeter. Aynı kontrol ``normalize()`` çıktısını etiketsiz büyük bir metin
üstünde denemek için de kullanılır.

    >>> from turkce_normalize.dogrula import dogrula
    >>> dogrula("Borcunuz 3.250 TL.", "Borcunuz üç bin iki yüz elli lira.")
    True
    >>> dogrula("Borcunuz 3.250 TL.", "Borcunuz üç iki yüz elli lira.")
    False

İki metin de söylendikleri sırayla bir değer dizisine çevrilir: her sayı (rakamla ya da yazıyla: "dört yüz",
"dördüncü", "yirmi yedide"), ay adı ayın numarası olarak, "virgül" ve ondalık virgül ",", "buçuk" ",5", "yüzde" ve "%"
"%", bir sayıdan önceki "eksi" "-", lira (TL, ₺) "L", kuruş "K". Öteki kelimeler yok sayılır. Okunuşun dizisi kaynağın
izin verdiği okunuşlardan biriyse okunuş tutar:

- tarih ve saatte baştaki sıfır okunmayabilir ("05.02.2027" → "beş şubat"), sıfırlardan oluşan bir grup hiç
  okunmayabilir ("17:00" → "on yedi", "0,75 TL" → "yetmiş beş kuruş"); tek başına bir sayıda baştaki sıfır yalnız iki
  haneliyse düşebilir ("05 Şubat"), "0042" ve "007" sıfırlarıyla söylenir;
- ":30" "buçuk" okunabilir; gün ve ay ikisi de 12 ya da küçükse tarih ay başta okunabilir; ISO tarih ("2026-11-14")
  gün, ay, yıl ya da yazıldığı gibi okunabilir;
- "1.250,50 TL" → "bin iki yüz elli lira elli kuruş" ya da "bin iki yüz elli virgül elli lira"; ondalık kısım rakam
  rakam da okunabilir ("3,49" → "üç virgül dört dokuz") ama baştaki sıfırıyla ("3,05" "üç virgül beş" değildir);
- noktadan sonra bir ya da iki rakam varsa nokta ondalıktır, binlik değildir: "2450.75 TL" → "iki bin dört yüz elli
  lira yetmiş beş kuruş", "%3.5" → "yüzde üç buçuk" ya da "yüzde üç nokta beş"; "14.30" saat de olabilir;
- "15%" "%15" gibi okunur ("yüzde on beş");
- "2,5 milyon" → "iki buçuk milyon" ya da "iki milyon beş yüz bin", "2 bin 240" → "iki bin iki yüz kırk".

Rakamla yazılmış açık bir sıra sayısı sıra ekiyle söylenmelidir: "3. taksit" ve "3'üncü" için "üç taksit" tutmaz (bkz.
``sira.py``). Bu adım yalnız reddeder, bir okunuşu kabul ettirmez.

Bir tutar tek sayı olarak söylenmelidir: "3.250", "1.250,50", "250 TL", "%15", "3 bin". "üç iki yüz elli lira" (3 ve
250) "3.250 TL" ile tutmaz. Tarihin ve saatin parçaları ("05.02.2027", "10:15") ayrı sayılardır; birleştirilemezler
("14.03.1988" "on dört milyon otuz bir bin..." değildir). Okunuşta rakam, "%" ya da para simgesi kalırsa okunuş
tutmaz: nasıl seslendirileceği TTS'e kalmıştır ("%on beş", "iki yüz elli ₺").

Değerlere bakar, kelime seçimine bakmaz: "bir bin beş yüz" "1.500" ile tutar; İngilizce sayı kelimeleri okunmaz;
"kurus" "kuruş" değildir.

Bilinen sınırlar:

- Yabancı para birimlerinin alt birimlerini okumaz. "0,83 EUR" için "seksen üç sent" doğru bir okunuştur ama
  reddedilir; "10,5 GBP" için "on sterlin elli peni" de. Yabancı para biriminin kendisi (avro, dolar, €, $) yok
  sayılır, yalnız tutar karşılaştırılır.
- Gruplanmış rakam dizileri: para işareti, yüzde, ölçek kelimesi (bin, milyon) ya da ayraç (nokta, virgül, iki nokta)
  olmayan düz bir rakam dizisi telefon numarası ya da kod olabileceğinden, istenen yerden bölünerek okunabilir
  ("0532 123 45 67", "Dahili 1234" → "on iki otuz dört"). Bunun bedeli: "MS 735" için "yedi otuz beş", "3250 adet"
  için "üç iki yüz elli adet" de kabul edilir.
- Kesirler ve Roma rakamları okunmaz: "3/4" için "dörtte üç", "1/2" için "yarım", "XX." için "yirminci" reddedilir.
  Kesirde payda önce söylenir; bunu kabul etmek "2012/3165" için "üç bin yüz altmış beşte iki bin on iki"yi de kabul
  etmek olurdu, kontrol bu yüzden eğik çizgili sayıyı yazıldığı sırayla bekler.
- Sayı ya da ay adıyla başlayan sıradan kelimeler sayı sayılır: "ona" 10, "altında" 6, "yüzü" 100, "yemek yedi" 7,
  "ocakta" 1. İki metinde de aynı kelime durursa sonuç değişmez; okunuş kelimeyi değiştirirse ("Ona" yerine
  "Kendisine") doğru okunuş reddedilir. Hata hep red yönündedir, yanlış bir tutarı kabul ettirmez.
- Boşlukla ayrılmış sayılarda "beş yüz otuz iki yüz yirmi üç" hem 532 ve 123 hem 530 ve 223 sayılır; konuşmada da
  ikisi aynı duyulur. En çok sekiz böyle "yüz"ün iki okunuşu denenir.
- Sıra eki yalnız biçimden belli olan sıra sayılarında aranır. Şunlarda asıl sayı da kabul edilir: büyük harften ya da
  virgülden önce ("3. Taksit", "1., 2. ve 3."), satır sonunda, boşluksuz yazımda ("3.taksit", "3.sü"), tireli
  kelimeden önce ("3. e-fatura"), eğik çizgide ("166/1. madde"), noktasız yazılmış dört ve daha çok haneli sayıda
  ("1382. sokak"), numaralı listede ("1. kimlik, 2. ikametgâh") ve ona benzeyen cümlede ("3. taksit ödendi, 4. ödeme
  bekliyor"). Asıl sayı yerine söylenen sıra sayısı ("4821" → "... yirmi birinci") reddedilmez.
- Doğru olduğu hâlde reddedilenler: sıra sayısını eksiz söyleyen okunuş ("ayın 15. günü" → "ayın on beşi", "3. kat" →
  "kat üç") ve kısa bir sayıyla biten cümleden sonra küçük harfle başlanan metin ("Kodunuz 482. bunu paylaşmayın";
  ``normalize()`` da burada sıra sayısı okur).
- Okunuşun üslubuna bakmaz, değerlere bakar: bir kodun başka gruplanışı ("7340 1129" → "yedi bin üç yüz kırk, bin
  yüz yirmi dokuz"), ISO tarihin yıl başta okunması ve sayılar arasında kalan "/" ("beş/on iki"; ``normalize()``
  "15/03"ü böyle okur) kabul edilir. Bunlarda bütün rakamlar sırasıyla söylenmiştir.

Bağımlılığı yoktur.
"""
from __future__ import annotations

import re

from .cozumleme import _parcalar, _yuru
from .sira import siralar_tutar

__all__ = ["dogrula", "degerler"]


_EN_COK_SECIM = 8  # en çok bu kadar belirsiz "yüz"ün iki okunuşu da denenir (2**8 okuma)


def degerler(okunus: str, secimler: int = 0) -> str:
    """Okunuşun değer dizisi: "üç bin iki yüz elli lira" → "3250L", "üç iki yüz elli lira" → "3_250L".

    Bir sayıdan sonra gelen "yüz" önceki sayının son rakamını alır ("beş yüz otuz iki yüz yirmi üç" → "530_223");
    secimler'in k'inci biti 1 ise k'inci böyle "yüz" yeni bir sayı başlatır (1 ile "532_123").
    """
    return _yuru(_parcalar(okunus), soylenen=True, secimler=secimler)


def dogrula(kaynak: str, okunus: str) -> bool:
    """Okunuş, kaynak metnin sayılarını (her tutarı tek sayı, her açık sıra sayısını sıra ekiyle) söylüyor mu? Rakam
    kalan okunuş tutmaz."""
    if re.search(r"[\d%₺$€£]", okunus) or not siralar_tutar(kaynak, okunus):
        return False
    parcalar, sayac = _parcalar(okunus), []
    desen = re.compile(_yuru(_parcalar(kaynak), soylenen=False))
    if desen.fullmatch(_yuru(parcalar, soylenen=True, sayac=sayac)):
        return True
    return any(
        desen.fullmatch(_yuru(parcalar, soylenen=True, secimler=s))
        for s in range(1, 2 ** min(sayac[0], _EN_COK_SECIM))
    )
