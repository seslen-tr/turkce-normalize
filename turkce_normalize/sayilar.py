"""
Türkçe sayı okuma — tek yer, tek kaynak.

Hem ``normalize.py`` hem ``cografi.py`` buna dayanır. Ayrı bir modülde
durmasının sebebi döngüsel bağımlılığı önlemek: coğrafi kurallar sayı
okumaya muhtaç, normalizasyon da coğrafi kurallara.

Bağımlılığı yoktur.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Union

BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
GRUPLAR = ["", "bin", "milyon", "milyar", "trilyon", "katrilyon", "kentilyon"]

SIRA = {
    "bir": "birinci", "iki": "ikinci", "üç": "üçüncü", "dört": "dördüncü", "beş": "beşinci",
    "altı": "altıncı", "yedi": "yedinci", "sekiz": "sekizinci", "dokuz": "dokuzuncu",
    "on": "onuncu", "yirmi": "yirminci", "otuz": "otuzuncu", "kırk": "kırkıncı",
    "elli": "ellinci", "altmış": "altmışıncı", "yetmiş": "yetmişinci",
    "seksen": "sekseninci", "doksan": "doksanıncı", "yüz": "yüzüncü",
    "bin": "bininci", "milyon": "milyonuncu", "milyar": "milyarıncı", "sıfır": "sıfırıncı",
    "trilyon": "trilyonuncu", "katrilyon": "katrilyonuncu", "kentilyon": "kentilyonuncu",
}

#: Harflerin Türkçe okunuşu. Kısaltma, IBAN, pafta kodu ve alan adı
#: uzantısı ("tr" -> "tere") hep bu tabloyu kullanır (bitişik okunuş: harfleri_oku).
HARF_OKUNUSU = {
    "A": "a", "B": "be", "C": "ce", "Ç": "çe", "D": "de", "E": "e", "F": "fe", "G": "ge",
    # K: kısaltmalarda yaygın okunuş "ka" (KDV → ka de ve, PKK → pe ka ka); TDK alfabesinde "ke".
    "Ğ": "yumuşak ge", "H": "he", "I": "ı", "İ": "i", "J": "je", "K": "ka", "L": "le",
    "M": "me", "N": "ne", "O": "o", "Ö": "ö", "P": "pe", "R": "re", "S": "se", "Ş": "şe",
    "T": "te", "U": "u", "Ü": "ü", "V": "ve", "Y": "ye", "Z": "ze",
    # Türk alfabesinde olmayan ama kısaltmalarda geçen harfler
    "Q": "kü", "W": "çift ve", "X": "iks",
}

Sayi = Union[int, float, str, Decimal]


def turkce_buyuk(s: str) -> str:
    """Türkçe kurallarıyla büyük harfe çevirir: "i" -> "İ", "ı" -> "I"."""
    return s.replace("i", "İ").replace("ı", "I").upper()


def turkce_kucuk(s: str) -> str:
    """Türkçe kurallarıyla küçük harfe çevirir: "İ" -> "i", "I" -> "ı"."""
    return s.replace("İ", "i").replace("I", "ı").lower()


def harf_oku(harf: str) -> str:
    """Tek harfi okur: "K" -> "ka", "ğ" -> "yumuşak ge". Bilinmeyen harf küçülür."""
    return HARF_OKUNUSU.get(turkce_buyuk(harf), turkce_kucuk(harf))


def harfleri_oku(kelime: str) -> str:
    """Kısaltmayı harf harf, tek sözcük gibi bitişik okur: "TBMM" -> "tebememe", "TR" -> "tere". İki sözcüklü harf
    adı ve ünsüzle biten harf adının ardı ayrı kalır ("AĞ" -> "a yumuşak ge", "XQ" -> "iks kü"). 0.1.5'e kadar harf
    adları boşlukla ayrıydı ("te be me me"); ses modeli ayrık harf adlarında ünlüleri yutuyordu ("tbmmede", "ap elli"),
    bitişikte okunuş denetiminde takılan 21 → 5 / 72."""
    okunus = ""
    for h in kelime:
        o = harf_oku(h)
        if okunus and okunus[-1] not in "aeıioöuü ":
            okunus += " "
        okunus += f" {o} " if " " in o else o
    return " ".join(okunus.split())


def _tamsayi(deger: Sayi) -> int:
    """JavaScript'teki ``Math.trunc(Number(x))`` karşılığı: sıfıra doğru keser."""
    if isinstance(deger, bool):
        return int(deger)
    if isinstance(deger, int):
        return deger
    if isinstance(deger, (float, Decimal)):
        return int(deger)
    metin = str(deger).strip()
    if not metin:
        return 0
    try:
        return int(Decimal(metin))
    except InvalidOperation as hata:
        raise ValueError(f"Sayı değil: {deger!r}") from hata


def _uclu(n: int) -> str:
    parcalar = []
    yuz, kalan = divmod(n, 100)
    if yuz == 1:
        parcalar.append("yüz")                      # "bir yüz" denmez
    elif yuz > 1:
        parcalar += [BIRLER[yuz], "yüz"]
    on, bir = divmod(kalan, 10)
    if on:
        parcalar.append(ONLAR[on])
    if bir:
        parcalar.append(BIRLER[bir])
    return " ".join(parcalar)


def sayi_oku(deger: Sayi) -> str:
    """Tam sayıyı Türkçe okur. 1000 -> "bin", 1000000 -> "bir milyon".

    Ondalıklı değer verilirse kesir kısmı atılır (sıfıra doğru keser).
    Kentilyondan büyük sayılar rakam rakam okunur.
    """
    n = _tamsayi(deger)
    if n == 0:
        return "sıfır"
    onek = "eksi " if n < 0 else ""
    n = mutlak = abs(n)

    gruplar = []
    while n > 0:
        n, kalan = divmod(n, 1000)
        gruplar.append(kalan)
    if len(gruplar) > len(GRUPLAR):
        # Adı olmayan büyüklük: sayı olarak okumak anlamsız, kod gibi okunur.
        return onek + rakamlari_tek_tek(str(mutlak))

    parcalar = []
    for i in range(len(gruplar) - 1, -1, -1):
        grup = gruplar[i]
        if grup == 0:
            continue
        if i == 1 and grup == 1:
            parcalar.append("bin")                  # "bir bin" denmez
        else:
            parcalar.append(_uclu(grup))
            if i > 0:
                parcalar.append(GRUPLAR[i])
    return onek + " ".join(parcalar)


def sira_oku(n: Sayi) -> str:
    """3 -> "üçüncü", 21 -> "yirmi birinci", 100 -> "yüzüncü"."""
    kelimeler = sayi_oku(n).split(" ")
    son = kelimeler[-1]
    kelimeler[-1] = SIRA.get(son, son + "ıncı")
    return " ".join(kelimeler)


def ondalik_oku(tam: Sayi, kesir: str) -> str:
    """3,14 -> "üç virgül on dört"; 3,05 -> "üç virgül sıfır beş"; 3,50 -> "üç virgül elli".

    Kesir yazıldığı gibi okunur. Baştaki sıfırlar tek tek "sıfır" diye okunur; atılsalardı 3,05 ile 3,5 aynı
    duyulurdu. Sondaki sıfırlar 0.1.11'e dek atılıyordu: "999,90 liralık" "virgül dokuz" okunuyor, dinleyen ve
    tanıyıcı 999,9 duyuyordu (COSMOS ölçümü, 21.11.2026).
    """
    temiz = kesir if kesir.strip("0") else "0"
    bas_sifir = len(temiz) - len(temiz.lstrip("0"))
    if bas_sifir and temiz.strip("0"):
        kesir_okunusu = " ".join(["sıfır"] * bas_sifir + [sayi_oku(temiz[bas_sifir:])])
    else:
        kesir_okunusu = sayi_oku(temiz)
    return f"{sayi_oku(tam)} virgül {kesir_okunusu}"


def rakamlari_tek_tek(s: str) -> str:
    """"1250" -> "bir iki beş sıfır". Kod, kimlik ve koordinat kesirleri için."""
    return " ".join(sayi_oku(k) for k in s if k.isdigit())


def sayiyi_coz(s: str) -> int:
    """"1.250" -> 1250 (binlik ayırıcı nokta ve boşluklar atılır)."""
    return int(re.sub(r"[.\s]", "", s) or "0")


def saat_oku(saat: str, dakika: str) -> str:
    """("14", "30") -> "on dört otuz", ("14", "05") -> "on dört sıfır beş", ("09", "00") -> "dokuz".
    Tek haneli dakikada "sıfır" şart: 10:01 aksi halde "on bir" okunur, yani saat 11."""
    s = "sıfır sıfır" if int(saat) == 0 else sayi_oku(saat)
    d = int(dakika)
    if d == 0:
        return s                                     # 09:00 -> "dokuz", ekiyle "dokuzda"
    return f"{s} sıfır {sayi_oku(d)}" if d < 10 else f"{s} {sayi_oku(d)}"


def tam_sayi_oku(sayi: str, sifir_oku: bool = True) -> str:
    """"1.250" -> "bin iki yüz elli"; baştaki sıfırlar okunur: "042" -> "sıfır kırk iki", "007" -> "sıfır sıfır
    yedi" (kod ve numarada sıfır düşüyordu: "TR-042" -> "tere kırk iki", 17.11.2026). Tek "0", binlik ayırıcılı
    yazım ve sifir_oku=False (normalize: "/"den sonra, "15/03" günü ayı) değişmez."""
    sayi = re.sub(r"\.$", "", sayi)
    sifir = len(sayi) - len(sayi.lstrip("0"))
    if sifir_oku and sifir and len(sayi) > 1 and "." not in sayi:
        return " ".join(["sıfır"] * sifir + ([sayi_oku(int(sayi[sifir:]))] if sayi[sifir:] else []))
    return sayi_oku(sayiyi_coz(sayi))


_UNLULER = "aeıioöuü"
_ROMA_DEGER = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roma_coz(rakam: str) -> int:
    """"XIV" -> 14. Geçerlilik denetimi yapmaz; desen zaten yalnızca geçerlileri yakalar."""
    toplam = 0
    for i, h in enumerate(rakam):
        deger = _ROMA_DEGER[h]
        sonraki = _ROMA_DEGER[rakam[i + 1]] if i + 1 < len(rakam) else 0
        toplam += -deger if deger < sonraki else deger
    return toplam


def eki_uydur(kelime: str, ek: str) -> str:
    """Eki kelimeye ünlü ve ünsüz uyumuyla uydurur: ("lira", "den") -> "dan", ("kuruş", "den") -> "tan",
    ("kuruş", "yi") -> "u" (ünsüzle biten kelimede kaynaştırma harfi düşer), ("lira", "lik") -> "lık"."""
    ek = turkce_kucuk(ek)
    son = next((c for c in reversed(kelime) if c in _UNLULER), "e")
    kalin, yuvarlak = son in "aıou", son in "oöuü"
    if kelime[-1] not in _UNLULER:
        if len(ek) > 1 and ek[0] in "yns" and ek[1] in _UNLULER:
            ek = ek[1:]
        if kelime[-1] in "fstkçşhp" and ek[0] in "dc":
            ek = {"d": "t", "c": "ç"}[ek[0]] + ek[1:]
    cikti = []
    for h in ek:
        if h in "ea":
            h, yuvarlak = ("a" if kalin else "e"), False
        elif h in "ıiuü":
            h = {(True, True): "u", (True, False): "ı", (False, True): "ü", (False, False): "i"}[(kalin, yuvarlak)]
        elif h in "oö":
            kalin, yuvarlak = h == "o", True
        cikti.append(h)
    return "".join(cikti)


def roma_ekli_oku(deger: int, ek: str = "", sira: bool = False) -> str:
    """Roma rakamının değeri + kesmeden sonraki ek: (4, "e") -> "dörde", (3, "te") -> "üçte", (14, "ün", sira=True) ->
    "on dördüncünün". Ünlüyle biten okunuşa ünlüyle başlayan ek: ilgi eki "n", ötekiler "y" alır; ünlüden sonra
    "t" "d" olur; "dört" yumuşar."""
    okunus = sira_oku(deger) if sira else sayi_oku(deger)
    if okunus.endswith("dört") and ek[:1].lower() in _UNLULER:
        okunus = okunus[:-1] + "d"
    return ek_ekle(okunus, ek)


def ek_ekle(okunus: str, ek: str) -> str:
    """Kesmeden sonraki eki, başka bir yazıma göre yazılmış olsa da okunuşa ekler: ("yirmi beş avro", "e") ->
    "… avroya" (€25'e), ("beş dolar", "te") -> "… dolarda" ($5'te). Ünlüyle biten okunuşa ünlüyle başlayan ek: ilgi
    eki "n", ötekiler "y" alır; sert olmayan sesten sonra "t" "d", "ç" "c" olur."""
    ek = turkce_kucuk(ek)
    if not ek:
        return okunus
    if okunus.endswith("dört") and ek[0] in _UNLULER:
        okunus = okunus[:-1] + "d"                   # "7/24'e" -> "yedi yirmi dörde"
    if okunus[-1] in _UNLULER and ek[0] in _UNLULER:
        ek = ("n" if re.match(r"[ıiuü]n(?![aeıioöuü])", ek) else "y") + ek
    elif okunus[-1] not in "fstkçşhp" and ek[0] in "tç":
        ek = {"t": "d", "ç": "c"}[ek[0]] + ek[1:]
    return okunus + eki_uydur(okunus.split()[-1], ek)


#: Kalın ünlüler — ek uyumu için.
_KALIN = set("aıou")
_INCE = set("eiöü")
#: "Fıstıkçı Şahap" — bu ünsüzlerden sonra ekin "d"si "t" olur.
_SERT = set("çfhkpsşt")


def bulunma_eki(kelime: str) -> str:
    """Bulunma ekini ünlü ve ünsüz uyumuna göre seçer.

    "beş" -> "te", "altı" -> "da", "yüz" -> "de", "kırk" -> "ta".
    Kesirlerde ("dörtte üç") ve ölçekte ("milyonda bir") kullanılır.
    """
    kucuk = turkce_kucuk(kelime)
    unlu = next((h for h in reversed(kucuk) if h in _KALIN or h in _INCE), "e")
    sert = bool(kucuk) and kucuk[-1] in _SERT
    return ("t" if sert else "d") + ("a" if unlu in _KALIN else "e")


# --------------------------------------------------------------------------
# Para: lira, dolar, avro, sterlin (normalize adım 12)
# --------------------------------------------------------------------------

#: Para birimi yazımı -> (birim, alt birim). "Avro" TDK yazımı ve resmî kullanım ("euro" değil).
PARA_BIRIMLERI = {
    "₺": ("lira", "kuruş"), "TL": ("lira", "kuruş"), "TRY": ("lira", "kuruş"), "lira": ("lira", "kuruş"),
    "$": ("dolar", "sent"), "USD": ("dolar", "sent"), "dolar": ("dolar", "sent"),
    "€": ("avro", "sent"), "EUR": ("avro", "sent"), "avro": ("avro", "sent"),
    "£": ("sterlin", "peni"), "GBP": ("sterlin", "peni"), "sterlin": ("sterlin", "peni"),
}
_PARA_EKI = r"(?:['’]([a-zA-ZçğıöşüÇĞİÖŞÜ]+))?"
# Ardında birim: "1.250,50 TL", "2450.75 $", "25 €'ya". Kesmeden sonraki ek yazılan birime göredir (TL'den = "tele"
# göre); okunuşta son sözcüğe uydurulur.
_PARA_BIRIMI = r"\s?(₺|[$€£]|(?:TL|TRY|USD|EUR|GBP|lira|dolar|avro|sterlin)\b)" + _PARA_EKI
_PARA_ARDINDA = re.compile(r"\b([\d.]+?)(?:,(\d{1,2}))?" + _PARA_BIRIMI, re.ASCII)
# "42,8512 TRY": kur, birim fiyat. Tam kısım düzgün bir sayı değilse ("%50,1500 TL", "3.5,1200 TL") dokunulmaz.
_PARA_UZUN_ONDALIK = re.compile(r"(?<![\w.,/%₺$€£])(?<![%₺$€£]\s)(0|[1-9]\d{0,2}(?:\.\d{3})+|[1-9]\d*),(\d{3,})"
                                + _PARA_BIRIMI, re.ASCII)
# Önünde simge: "$100", "€1.250,50", "$2,450.75" (İngilizce yazım), "£5'a"
_PARA_ONUNDE = re.compile(r"(?<![\w$€£₺])([$€£₺])\s?(\d(?:[\d.,]*\d)?)" + _PARA_EKI)
_INGILIZCE_TUTAR = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?")
# Önünde simge, ardında ölçek: "₺10,7 milyon", "$1,5 milyar", "₺3 milyar 750 milyon", "₺5 milyarlık". Birim ölçekten
# sonra söylenir; virgül ondalıktır, kuruş değil. Ardından bir sayı daha gelirse ("₺10 bin 500") dokunulmaz.
_OLCEK = r"(?i:bin|milyon|milyar|trilyon)"
_PARA_ONUNDE_OLCEKLI = re.compile(
    r"(?<![\w$€£₺])([$€£₺])\s?(\d(?:[\d.,]*\d)?\s+" + _OLCEK + r"(?:\s+\d(?:[\d.,]*\d)?\s+" + _OLCEK + r")*)"
    r"(?:['’]?([a-zçğıöşü]+))?(?!\w|\s+\d)")


def tutar_oku(tam: str, kurus: str, birim: str, ek: str = "") -> str:
    """("1.250", "5", "TL") -> "bin iki yüz elli lira elli kuruş", ("2450.75", "", "$") -> "iki bin dört yüz elli
    dolar yetmiş beş sent", ("0", "99", "€") -> "doksan dokuz sent" (sıfır ana birim söylenmez)."""
    ana, alt = PARA_BIRIMLERI[birim]
    # "2450.75 TL", "42.8512 TRY": noktadan sonra 1-2 ya da 4+ rakam binlik grup olamaz (önceden 245.075 lira)
    noktali = re.fullmatch(r"(\d+)\.(\d{1,2}|\d{4,})", tam)
    if noktali and not kurus:
        tam, kurus = noktali.groups()
    if len(kurus) > 2:  # "42,8512 TRY", "$3,14159": kuruş değil ondalık sayı
        return ek_ekle(f"{ondalik_oku(sayiyi_coz(tam), kurus)} {ana}", ek)
    if kurus and len(kurus) == 1:
        kurus += "0"  # "1,5 TL" bir lira elli kuruştur, beş kuruş değil
    deger = sayiyi_coz(tam)
    cikti = f"{sayi_oku(deger)} {ana}"
    if kurus and int(kurus):
        cikti = (f"{cikti} " if deger else "") + f"{sayi_oku(kurus)} {alt}"
    return ek_ekle(cikti, ek)


def _onunde_oku(e: re.Match) -> str:
    birim, tutar, ek = e.group(1), e.group(2), e.group(3) or ""
    if _INGILIZCE_TUTAR.fullmatch(tutar):
        tam, _, kurus = tutar.replace(",", "").partition(".")
    else:
        tam, _, kurus = tutar.rpartition(",") if "," in tutar else (tutar, "", "")
    if not re.fullmatch(r"[\d.]+", tam):
        return e.group(0)
    return tutar_oku(tam, kurus, birim, ek)


def para_oku(metin: str) -> str:
    """Tutarları okur: "1.250,50 ₺" -> "bin iki yüz elli lira elli kuruş", "$100'den" -> "yüz dolardan",
    "25 €" -> "yirmi beş avro", "10,5 GBP" -> "on sterlin elli peni"."""
    m = metin
    for desen in (_PARA_UZUN_ONDALIK, _PARA_ARDINDA):
        m = desen.sub(lambda e: tutar_oku(e.group(1), e.group(2) or "", e.group(3), e.group(4) or ""), m)
    # "₺10,7 milyon" -> "10,7 milyon lira"; sayıyı sonra ondalık ya da tam sayı kuralı okur.
    m = _PARA_ONUNDE_OLCEKLI.sub(lambda e: f"{e.group(2)} {ek_ekle(PARA_BIRIMLERI[e.group(1)][0], e.group(3) or '')}",
                                 m)
    return _PARA_ONUNDE.sub(_onunde_oku, m)


# Numara rakam rakam (07.12.2026, tr-tts-norm-bench): "Başvuru numaranız 20261114" büyük sayı ("yirmi
# milyon…") okunuyordu.
# "numara" sözcüğünden hemen sonra gelen ve en az 5 rakamlı ya da boşluk/tireyle gruplu dizi; gruplar virgülle ayrılır
# ("7340 1129 58" → "yedi üç dört sıfır, bir bir iki dokuz, beş sekiz"). Kapı ve daire numarası gibi kısa
# sayılar değişmez.
_NUMARA = re.compile(r"\b(numara(?:sı|nız|nızı|mız|mızı|yı|m|n|)\s*:?\s+)(\d+(?:[ \t]?[-–][ \t]?\d+|[ \t]\d+)*)(?![\d.,]\d|\d)",
                     re.IGNORECASE)


def _numara_oku(e: re.Match) -> str:
    gruplar = re.findall(r"\d+", e.group(2))
    if len(gruplar) == 1 and len(gruplar[0]) < 5:
        return e.group(0)
    return e.group(1) + ", ".join(rakamlari_tek_tek(g) for g in gruplar)


def numaralari_oku(metin: str) -> str:
    """"Müşteri numaranız 004512" -> "Müşteri numaranız sıfır sıfır dört beş bir iki"."""
    return _NUMARA.sub(_numara_oku, metin)


# --------------------------------------------------------------------------
# Sıra sayısının öteki yazımları (normalize adım 2b): "7.sınıf", "3.sü", "3 üncü", "1., 2. ve 3.", "5.-8."
# --------------------------------------------------------------------------

_SAYI = r"([1-9]\d{0,2}(?:\.\d{3})+|[1-9]\d*)"
_ONU = r"(?<![\w%₺$€£/])(?<!\d[.,])"
_AD_EKI = (r"(?:l[ae]r)?(?:[ıiuü][mn][ıiuü]z|s?[ıiuü])?(?:n?[dt][ae](?:n|ki\w*|y[ıi][mz]|s[ıi]n(?:[ıi]z)?|d[ıi]r)?"
           r"|n?[ıiuü]n|[yn]?[ae]|[yn]?[ıiuü]|yl[ae])?")
_AY_ADI = r"(?:oca[kğ]|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralı[kğ])"
# "7.sınıf", "90.dakikada", "22.ve 23.": bitişik kelime yalnız bu listedeyse sıra sayısı sayılır. Liste kapalıdır, çünkü
# başka kelime çoğu kez sayının eki, birim ya da yeni cümledir ("ayın 15.inde", "5.kg", "borcunuz 250.lütfen").
_SIRA_ADI = re.compile(
    r"(?!ayn[aı]|turna|yarına)"
    r"(?:(?:sınıf|sıra|kat|dakika|hafta|gün|ay|yıl|yüzyıl|binyıl|yy|dönem|sezon|lig|tur|gru[pb]|maç|gol|set|yarı|raunt"
    r"|çeyre[kğ]|eta[pb]|bölüm|madde|fıkra|ben[td]|kısım|kısm|cil[td]|baskı|sayı|sayfa|paragraf|ünite|ders|sınav"
    r"|kita[pb]|seri|nesil|kuşa[kğ]|taksit|soka[kğ]|cadde|bölge|daire|basama[kğ]|kademe|seviye|derece|aşama|adım|sefer"
    rf"|defa|kez|kere|el|olimpiyat|gişe|doz){_AD_EKI}|ol(?:du\w*|muş\w*|arak|an)"
    r"|(?:ve|veya|ya da|ile|ila|ilâ)(?=\s+\d+\.(?!\d))|km(?=['’](?!l)))(?!\w)")
_BITISIK = re.compile(_ONU + _SAYI + r"\.(?=([^\W\d_]{2,})(?!\w|@|\.[a-zçğıöşü]))")
_DOSYA = re.compile(r"(?:pdf|docx?|xlsx?|pptx?|jpe?g|png|gif|zip|rar|txt|csv)$", re.I)
# Bitişik yazımda sayıyı miktar yapan devam: "30.gün içinde", "3.ayda bir", "2.yıl garanti", "12.daire 5, Kadıköy"
_MIKTAR = re.compile(
    r"(?:gün|ay|yıl|hafta|dakika)\s+(?:içinde|sonra|önce|boyunca|garanti|vade|ücretsiz|taahhüt|süre|kaldı|geçti)"
    r"|(?:gün|ay|yıl|hafta|dakika)d[ae]\s+bir\b|hafta\s+(?:sonu|içi)"
    r"|(?:kat|daire|blok|madde|fıkra|ben[td]|bölüm|cilt|sayı|sayfa|ders|sıra)\s*(?::\s*)?\d+"
    r"(?![\d'’]|[.,:-]\w|\.?\s+[a-zçğıöşü])")
# Önündeki söz sayıyı numara ya da miktar yapıyorsa sıra sayısı değildir: "No:12.daire 5", "Tablo 3. - 8. sınıf",
# "ilk 3.gün". "3.kat 5.daire"deki kat ise kendi sıra sayısını almıştır.
_NUMARA_ADI = re.compile(
    r"(?<!\d\.)(?<!\d\.\s)(?<!\w)(?:no\.?|numara|kat|daire|kapı|oda|peron|koltuk|madde|cilt|sayı|bölüm|sayfa|tablo"
    r"|şekil|grafik|resim|ek|sezon|ünite|salon|saat|yaş\w*|yüzde|ilk|son|her|toplam|en az|en çok"
    r"|günde|haftada|ayda|yılda)\s*:?\s*$")
_ETIKET = re.compile(r"\b(?:[^\W\d_]|md|mad|sf|ss|sy|cad|mah|sk|sok|dk)\.\s*$")        # "C. 3., 2. baskı", "s. 5.-8."

# "3üncü", "4'ncü", "3 üncü", "68. nci", "2.ci", "2ci"
_NC = r"[ıiuü]?nc[ıiuü]"
_SIRA_EKLI = re.compile(
    _ONU + _SAYI + rf"(\.?['’]?(?:{_NC}|c[ıiuü])|\.? {_NC})"
    r"(s[ıiuü]\w{0,7}|l[ıiuü][kğ]\w*|l[ae]r\w*|[dt][ae]\w{0,3}|y\w{1,3}|n[ıiuü]n)?(?!\w)")
# "Kolyede 5 inci var": ayrı "inci" yalnız madde, sınıf gibi bir addan önce ya da "5 inci ve 6 ncı" dizisinde ektir
_INCI_EK = re.compile(
    r"\s+(?:madde|fıkra|ben[dt]|bölüm|kısım|kısm|sınıf|cümle|paragraf|dönem|yüzyıl|derece|sıra|kat|gün|yıl)"
    rf"{_AD_EKI}(?!\w)|(?:,|\s+(?:ve|veya|ile|ila|ilâ))\s+\d+\s?['’]?{_NC}(?!\w)")
# "3.sü", "1.'sinde", "1.liği". İki biçim asıl sayıyla da kurulur, onlar için sıralama sözü aranır:
# ünlüyle biten sayı + "si" ("her ay 20.sinde", "3 kişiden 2.si") ve birden büyük sayı + "lik" ("5.lik damacana").
_IYELIK = re.compile(
    _ONU + _SAYI + r"\.['’]?([sS][ıiuü](?:n(?:[ıiuü]n?|[ae]|d[ae](?:n|ki\w*)?)|yl[ae]|yd[ıiuü]|d[ıiuü]r)?"
    r"|[lL][ıiuü](?:ğ\w+|k(?:l[ae]\w*|t[ae]n?)?))(?!\w)")
_YARIS = r"\b(?<!\d\s)(?:türkiye|dünya|avrupa|balkan|olimpiyat|lig|turnuva|şampiyona|yarışma|sıralama|sezon"
_SI_ONCE = re.compile(
    _YARIS + r"|gru[pb]u?|sınıf|okul|il|ilçe|festival|fuar|şenlik|kongre|liste)(?:l[ae]r)?(?:['’]?n?[ıiuü]n)?\s+$")
_SI_SONRA = re.compile(r"\s+(?:düzenlen|gerçekleştiril)")
# Dizide öteki öge sıra sayısıysa bu da öyledir: "1.si pahalı, 2.si küçük", "ligin 3.sü ve 6.sı"
_DIZI = re.compile(r"(?:\b1\.['’]?|\bbirinci)(?:s[iı]|lik)\b|\b[34589]\.['’]?s[ıiuü]\s*(?:,|ve|ile)\s+$")
_LIK_BOY = re.compile(r"\W{1,3}(?:ve\s+)?(?:[4-9]|\d\d+)\.?['’]?l[ıiuü]k")              # "1.lik, 5.lik ve 10.luk"
_LIK_ONCE = re.compile(_YARIS + r")\w*\s+$")
_LIK_SONRA = re.compile(r"(?:\W{1,3}(?:ve\s+)?\d+\.['’]?l[ıiuü]\w+)*\s+(?:gibi\s+)?(?:maç|ödül|kupası|karşılaşma"
                        r"|mücadele|müsabaka|derece|unvan|madalya|kürsü|elde\b|kazan(?:dı|an|mış|ma))")
_LIK_EYLEM = re.compile(r"(?:\s+\d+\.['’]?l[ıiuü]ğ[ae])?\s+(?:yüksel|gerile|yetin|bitir|tamamla|kapat)")

_NOKTALI_ARALIK = re.compile(
    r"(?<![\w.,/–-])([1-9]\d{0,2})\.[ \t]?[-–][ \t]?([1-9]\d{0,2})\."
    rf"(?=,|\s+(?!(?i:{_AY_ADI}|lira|tl|dolar|euro|avro)\b)([^\W\d_]+))")
_CAG = re.compile(r"(?:yüzyıl|binyıl|bin$|asır|yy)")
# "N.," yalnız ardından gelen bir "N. kelime" ile sıra sayısıdır: "1., 2. ve 3. sınıf", ama "Kira 15.000., aidat"
_VIRGULLU = re.compile(r"(?<![\w./%₺$€£])(?<!\d[.,])([1-9]\d{0,2}(?:\.\d{3})*)\.(?=,(?!\d+(?![\d.]))"
                       r"[^!?\n]{0,80}?(?<![\d.])(?<!\d,)\d+(?:\.\d{3})*(?:\.\s+[a-zçğıöşü]|['’][ıiuü]?nc[ıiuü]))")


def _sirali_yaz(sayi: str, kuyruk: str = "") -> str:
    """("3", "sü") -> "3'üncüsü". Sayı rakam kalır ki sonraki kurallar ("90+3", aralık, "C. 3.,") onu görsün."""
    deger = sayiyi_coz(sayi)
    sira = sira_oku(deger)
    ek, uymayan = re.fullmatch(r"(.*?)(ki\w*|ken)?", kuyruk).groups()              # "-ki", "-ken" ses uyumuna girmez
    return f"{sayi}'{sira[len(sayi_oku(deger)):]}{eki_uydur(sira, ek) if ek else ''}{uymayan or ''}"


def _oncesi(e: re.Match) -> str:
    return turkce_kucuk(e.string[max(0, e.start() - 24):e.start()])


def _sonrasi(e: re.Match) -> str:
    return turkce_kucuk(e.string[e.end():e.end() + 40])


def _bitisik_ayir(e: re.Match) -> str:
    kelime, sonra, deger = e.group(2), _sonrasi(e), sayiyi_coz(e.group(1))
    if deger <= 31 and re.fullmatch(_AY_ADI + _AD_EKI, turkce_kucuk(kelime)):
        return e.group(1) + " "                      # "29.ekimde"
    if _SIRA_ADI.match(sonra):
        miktar = (_MIKTAR.match(e.string, e.end()) or _NUMARA_ADI.search(_oncesi(e))
                  or deger > 9 and sonra.startswith("derece")                      # "180.derecede"
                  or deger > 12 and sonra.startswith("sınıf")                      # "notum 70.sınıf ortalaması"
                  or deger > 120 and re.match(r"taksit|hafta|ay|ol", sonra)        # "borcum 350.hafta başı öderim"
                  or 1000 <= deger < 2100 and re.match(r"yıl|sezon|dönem", sonra))  # "2025.yılında"
        return e.group(0) + ("" if miktar else " ")
    # Büyük harfli ad yalnız ayrılır: "100.Yıl", "30.Muğla"
    ad = len(kelime) > 2 and kelime[0].isupper() and kelime[1:].islower() and not _DOSYA.match(kelime)
    return e.group(0) + (" " if ad else "")


def _ekli_yaz(e: re.Match) -> str:
    if e.group(1) + e.group(2).replace("’", "'") == _sirali_yaz(e.group(1)):
        return e.group(0)                            # "10'uncudaki": doğru yazım, sonraki kurallar okur
    if e.group(2).lstrip(".") == " inci" and not (e.group(3) is None and _INCI_EK.match(e.string, e.end())):
        return e.group(0)
    return _sirali_yaz(e.group(1), e.group(3) or "")


def _iyelik_yaz(e: re.Match) -> str:
    sayi, ek, deger = e.group(1), turkce_kucuk(e.group(2)), sayiyi_coz(e.group(1))
    once, sonra = _oncesi(e), _sonrasi(e)
    dizi = deger < 10 and _DIZI.search(once) and not re.search(r"\bay", once)
    if ek[0] == "s":
        if sayi_oku(deger)[-1] in _UNLULER:
            sirali = dizi or _SI_ONCE.search(once) or len(ek) == 2 and _SI_SONRA.match(sonra)
        else:
            sirali = ek != "su" or eki_uydur(sira_oku(deger), ek) == ek            # "3.su faturası"
    else:
        ekli = len(ek) > 3 and (_LIK_ONCE.search(once) or _LIK_EYLEM.match(sonra))
        sirali = deger == 1 and not _LIK_BOY.match(sonra) or deger < 4 and dizi or _LIK_SONRA.match(sonra) or ekli
    return _sirali_yaz(sayi, ek) if sirali else e.group(0)


def _noktali_aralik_yaz(e: re.Match) -> str:
    a, b, ad = int(e.group(1)), int(e.group(2)), e.group(3) or ""
    baslik = ad[:1].isupper() and not _SIRA_ADI.match(turkce_kucuk(ad))            # "3.-5. Sonra gelin"
    cag, once = _CAG.match(ad), _oncesi(e)
    if baslik or not cag and (a > b or _ETIKET.search(once)) or _NUMARA_ADI.search(once):
        return e.group(0)
    return f"{_sirali_yaz(e.group(1))} ile {_sirali_yaz(e.group(2))}"


def _virgullu_yaz(e: re.Match) -> str:
    once = _oncesi(e)
    if _NUMARA_ADI.search(once) or _ETIKET.search(once):
        return e.group(0)
    return _sirali_yaz(e.group(1))


# Büyük harften önce: "3. Lig'de" sıra sayısıdır, "Skor 2. Lig bitti" ve "1. Şube 2. Kart" değildir. Cümle sonu ve
# liste numarası da böyle yazılır; sıra sayısı yalnız öbek ya da komşusu bunu gösteriyorsa okunur, gerisi asıl sayıdır.
_BUYUK = "A-ZÇĞİÖŞÜÂÎÛ"
_KELIME = rf"[{_BUYUK}][^\W\d_]*(?:-[^\W\d_]+)*"
_BUYUK_ONCE = re.compile(
    r"(?<![\w.,:/@%₺$€£'’–-])(?<!\d[ \u00a0])(?<![–-][ \u00a0])([1-9]\d{0,3})\.[ \u00a0]+"
    rf"(?=({_KELIME}(?:[ \u00a0](?:ve[ \u00a0])?{_KELIME}){{0,6}})(['’]?)[ \u00a0]?([^\W\d_]*))")
_DURUM = r"(?:n?[ıiuü]n?|[yn]?[ae]|n?[dt][ae](?:n|ki\w*)?|yl[ae]|nce)?(?!\w)"       # "Mahkemesinde", "Hâkimliğince"
# Başında sıra sayısıyla anılan kurum, birlik ve olaylar: (en büyük sıra, öbek)
_KURUM = re.compile(
    r"(?:(?:asliye|sulh|ağır ceza|aile|iş|idare|vergi|tüketici|çocuk|kadastro|icra|fikr[iî]|infaz)(?: \w+){0,6}?"
    r" (?:mahkemesi|h[aâ]kimliği)|icra (?:dairesi|müdürlüğü)|(?:hukuk|ceza|idari dava) dairesi|noter(?:i|liği))"
    + _DURUM)
_SIRALI_OBEK = [(ust, re.compile(desen + _DURUM)) for ust, desen in (
    (999, r"(?:(?:zırhlı|piyade|komando|mekanize|topçu|motorlu|hudut|jandarma|eğitim) ){1,3}(?:tümen|tugay|alay)[ıi]?"
          r"(?: komutanlığı)?|(?:kolordu|ordu) komutanlığı"),
    (99, r"ana jet üssü|ana jet üs(?: komutanlığı)?|kalkınma planı|yargı paketi"
         r"|dönem (?:\w+ )?milletvekil(?:i|leri)"),
    (6, r"(?:genel )?(?:dahiliye|cerrahi|kadın doğum|ortopedi|göz|iç hastalıkları) (?:servisi|kliniği|polikliniği)"),
    (3, r"dünya savaşı|amatör (?:küme|lig)|boğaz köprüsü|çevre yolu"
        r"|derece (?:arkeolojik |doğal |kentsel )?sit(?: alanı)?"
        r"|basamak yoğun bakım(?: ünitesi)?|dönem veli toplantısı"),
    (2, r"meşrutiyet|inönü (?:savaşı|muharebesi|zaferi)|viyana kuşatması|balkan savaşı"),
    (9, r"haçlı seferi|organize sanayi(?: bölgesi)?|(?:küçük )?sanayi sitesi|etap konutları"),
    (99, r"(?:uluslararası|ulusal|geleneksel|olağan(?:üstü)?)(?: \w+){0,6}? (?:kongresi|kurultayı|festivali|fuarı|genel"
         r" kurulu?|sempozyumu|şenliği|konferansı|zirvesi|yarışması|çalıştayı|bienali|güreşleri"
         r"|haftası|günleri|karnavalı|turnuvası|olimpiyatı|forumu|oyunları)"),
)]
_ETKINLIK = re.compile(
    r"(?:\w+ ){1,6}?(?:festivali|kongresi|kurultayı|fuarı|maratonu|sempozyumu|olimpiyatları|oyunları"
    r"|şampiyonası|ödülleri|şûrası|güreşleri|bisiklet turu)" + _DURUM)
_ETKINLIK_ONU = re.compile(
    r"(?:['’][dt][ae]|\bbu (?:yıl|sene|ay|hafta)(?:ki)?|\bdüzenlenen|\byapıla(?:n|cak)|\bmilli takım)\s$")
_CUMHURBASKANI = re.compile(
    r"cumhurbaşkanı (?:\w+ ){0,3}?"
    r"(?:(inönü)|(bayar)|(gürsel)|(sunay)|(korutürk)|(evren)|(özal)|(demirel)|(sezer)|(gül))\b")
_YIL_ADI = re.compile(
    r"yıl (?:\w+ ){0,2}(?:mahallesi|caddesi|sokağı|bulvarı|marşı|parkı|üniversitesi|(?:ilk|orta)?okulu|lisesi|yurdu"
    rf"|stadı|köprüsü|meydanı|hastanesi|kültür merkezi){_DURUM}")
# Önündeki tamlayanla sıra sayısı olan adlar: "Kanunun 5. Maddesi", "Beethoven'ın 9. Senfonisi"
_IYELIKLI_AD = re.compile(
    r"(?:maddesi|bölümü|ligi|dönemi|bölgesi|kısmı|fıkrası|bendi|cildi|baskısı|sezonu|haftası|yılı|yıl dönümü"
    r"|senfoni(?:si)?|(?:\w+ )?konçertosu"
    r"|cumhurbaşkanı|başbakanı|başkanı|genel (?:başkanı|sekreteri)|padişahı|kongresi|kurultayı|olağan \w+)" + _DURUM)
_LIG_ONU = re.compile(
    r"(?:\bsezon\w*|\b(?:tff|trendyol|kadınlar|erkekler|(?:fut|voley|basket|hent)bol)|\byeniden|\btekrar|\bkez)\s$")
_TAKIM_ONU = re.compile(r"\btakım\w*\s$")
_KURUM_ONU = re.compile(r"\b(?:karayolları|dsi|orman|vakıflar|meteoroloji|ptt)\s(?:genel\s)?$")
_YARGI_ONU = re.compile(r"\b(?:danıştay|yargıtay|sayıştay)\s$")
# "ABD'nin", "Kanunun"; emir kipi ("tıklayın") değil
_TAMLAYAN = re.compile(
    r"(?<!\w)(?!(?:kadın|altın|yarın|bütün|basın|yakın|gelin|metin|yasin|mersin|aydın|artvin|bugün)\s)"
    r"[^\W\d_]*(?:['’][ns]?|[^\W\d_]{2}n|[^\W\d_]{2}[^\W\d_y])[ıiuü]n\s$")
_ADRES_ONU = re.compile(r"(?:mah(?:\.|allesi\w*)?|adres\w*|sokak adı)\s*[:,]?\s*$")
_HUKUMDAR = re.compile(
    r"(?:selim|mura[dt]|mehme[td]|ahme[td]|mustafa|osman|mahmu[dt]|süleyman|george|james|richard|edward|charles|henry"
    r"|louis|elizabeth|petro|nikola[yi]?|benedi[ck]t(?:us)?|jean paul|leo)$")
# Bugün kişi ya da yer adı olarak az kullanılanlar: "2. Bayezid yaptırdı" ("5. Beyazıt'ta inin" değil)
_ESKI_HUKUMDAR = re.compile(
    r"(?:bayez[iı][dt]"
    r"|abdülhami[dt]|abdülmeci[dt]|(?:alaeddin )?keykubad|(?:gıyaseddin )?keyhüsrev|kılıç ?arslan"
    r"|wilhelm|friedrich|napolyon|aleksandr?|katerina|ramses|theodosius|justinianus)"
    r"(?: (?:külliyesi|camii?|köprüsü|sarayı|türbesi)\w*)?$")
_UNVAN_SONU = re.compile(r"\b(?:sultan|padişah|kral|kraliçe|papa|çar|imparator|şah|hükümdar)[ıi]?\s$")
_DEVRI = re.compile(r"(?:dönemi(?!z|m)|devri|tahta$|tahttan?$|saltanat)")
_UYARINCA = re.compile(r"(?:uyarınca|gereği|kapsamında|hükmü)")
_BASLIK = re.compile(
    r"(?:bölüm|madde|ünite|adım|soru|oturum|ders|perde|cilt|kısım|hafta|gün|dönem|aşama|gündem maddesi)$")
# Önündeki söz sayıyı kendine çekiyorsa cümle orada biter: "Karar 5. Asliye", "Yüzde 3. Dünya"
_MIKTAR_ONCE = re.compile(
    r"(?:(?<!\w)(?:no|numara|sayı|kod|şifre|puan|skor|sonu[cç]|tutar|bor[cç]|bakiye|süre|saat|yaş|kat|kapı|oda|daire"
    r"|gişe|vezne|banko|salon|sıra|toplam|kalan|kişi|rakam|oran|dahili\w*|yaralı|ölü|miktar"
    r"|madde|soru|adım|örnek|tablo|şekil|ek|vaka|masa|koridor|blok|pencere|hol|cilt|bölüm|ünite|sayfa|slayt|konu)"
    r"(?:s?[ıiuü](?:[nm][ıiuü]z)?|[nm][ıiuü]z)?"
    r"|(?<!\w)(?:s\.|yüzde)|\bolarak|\bkalan \w+|\bson \w+|\bsadece|\byalnız(?:ca)?"
    r"|(?<!\w)(?:yarın|bugün|akşam|sabah|gece|öğle(?:n|den sonra)?|hava|kilosu))\s*:?\s*$")
# Aynı cümlede değeri henüz söylenmemiş bir ölçü: "Yaş sınırı 18. Ulusal Festival", "Duruşma saati yarın 10. Aile"
_BEKLEYEN_OLCU = re.compile(
    r"\b(?:sayı(?!l)|saat|puan|skor|oran|toplam|tutar|sınır|limit|kontenjan|mevcu|kapasite|fiyat|ücret|bilet|not[ıuim]"
    r"|fark|vade|gecikme|taksit|cevap|cevab|yanıt|kayb|kayıp|yaralı"
    r"|tutukla|gözaltı|yatak|büyüklü|derece|hız|stant|peron"
    r"|hane|fatura|temettü|hattı|dahili|sayfa|gol|galibiyet|madalya|adet"
    r"|miktar|kira|aidat|metrekare|brüt|mesafe|sıcaklı|enflasyon|dolar|euro|oyu)[^\W\d_]*[^\d]*$"
    r"|\b(?:ayın|başına|ise|tam|az|fazla|yaklaşık|henüz|bin|artı"
    r"|(?:eş|oğl|kız|anne|baba)[ıiuü]?m)\s$|\d(?:,| ve) (?:\w+ ){0,2}$")
_YENI_CUMLE = re.compile(r".*[.!?;\n•*]", re.S)
_NUMARALI = re.compile(
    r"(?<![\w.,:/-])(\d{1,3})\.[ \u00a0]+(?!(?:ve|veya|ya|ile)\b)([^\W\d_]*)(?:[ \u00a0]([A-ZÇĞİÖŞÜ][^\W\d_]*))?")
_SATIR_BASI = re.compile(r"(?m)^[ \t*•-]*(\d{1,2})[.)-][ \u00a0*]")
_KUCUK_SAYI = re.compile(r"(?<![\w.,/–-])\d{1,3}(?![\w.–-])")


def buyuk_harften_once_sira(metin: str) -> list:
    """Büyük harfli bir addan önceki açık sıra sayılarının eşleşmeleri: "3. Lig'de", "5. Asliye Hukuk Mahkemesi",
    "2. Dünya Savaşı". normalize() bunları sıra sayısı okur, dogrula() okunuşta sıra eki arar."""
    hepsi, adlar = list(_BUYUK_ONCE.finditer(metin)), {}
    if not hepsi:
        return []
    for m in _NUMARALI.finditer(metin):
        adlar.setdefault(int(m.group(1)), set()).add(_kisa_ad(m))
    satirlar = {m.start(1): int(m.group(1)) for m in _SATIR_BASI.finditer(metin)}
    numaralar = set(satirlar.values())
    return [e for e in hepsi if not _liste_mi(e, adlar, numaralar if e.start() in satirlar else ())
            and _buyukte_sira_mi(e)]


def _kisa_ad(m: re.Match) -> tuple:
    """Numaradan sonraki ilk iki kelimenin başı: "5. Asliye Hukuk" ile "6. Asliye Hukuk" aynıdır."""
    return turkce_kucuk(m.group(2))[:5], turkce_kucuk(m.group(3) or "")[:5]


def _liste_mi(e: re.Match, adlar: dict, satirlar) -> bool:
    """Bir eksiği ya da bir fazlası başka bir kelimeyle ya da kendi satırının başında duruyorsa, ya da 1'den kendisine
    kadar bütün sayılar metinde varsa liste numarasıdır: "1. Şube 2. Kart". "1. Adım: … 2. Adım: …" değildir."""
    n = int(e.group(1))
    ad = _NUMARALI.match(e.string, e.start())
    if ad and (adlar.get(n - 1, set()) | adlar.get(n + 1, set())) - {_kisa_ad(ad)}:
        return True
    if _BASLIK.match(turkce_kucuk(e.group(2))):
        return False
    return n - 1 in satirlar or n + 1 in satirlar or 2 < n < 30 and all(k in adlar for k in range(1, n))


def _buyukte_sira_mi(e: re.Match) -> bool:
    ham = _YENI_CUMLE.sub("", e.string[max(0, e.start() - 90):e.start()])
    once, obek, deger = turkce_kucuk(ham), turkce_kucuk(e.group(2)).replace("\u00a0", " "), int(e.group(1))
    devam, son = turkce_kucuk(e.group(4)), e.end() + len(obek)
    bas = e.start()
    while bas and e.string[bas - 1] in " \t":
        bas -= 1
    basta = not bas or e.string[bas - 1] == "\n"
    if bas and e.string[bas - 1] == "?":
        return False                                 # "Kaç gün sürem var? 7. İcra Dairesi'ne başvurun"
    if _BEKLEYEN_OLCU.search(once) or _MIKTAR_ONCE.search(turkce_kucuk(e.string[max(0, e.start() - 30):e.start()])):
        return False
    if re.match(r"(?:sokak|sokağ|cadde)(?!\w)", obek):
        ekli = e.group(3) and " " not in obek and not 1800 <= deger < 2100 and deger not in (110, 112, 153, 155)
        return bool(_ADRES_ONU.search(once) or ekli and "yıl" not in once)
    if deger < 100 and _KURUM.match(obek):
        return obek != "noteri" or not devam.startswith(("ara", "sor", "ziyaret"))      # "Belge 3. Noteri arayın"
    if (_KURUM_ONU.search(once) and obek.startswith("bölge müdürlüğü")
            or _YARGI_ONU.search(once) and re.match(r"daire|\w+ dairesi", obek)):
        return deger < 40
    if _BASLIK.match(obek) and re.match(r":\s+[^\W\d]", e.string[son:son + 9]):
        return basta
    if _KUCUK_SAYI.search(ham) or e.group(2).split()[0].isupper():
        return False                                 # "Fenerbahçe 3, Beşiktaş 1. Lig'de", "FAİZ 3. DÖNEM"
    if deger < 200 and _TAMLAYAN.search(once) and _IYELIKLI_AD.match(obek):
        return True
    if any(deger <= ust and desen.match(obek) for ust, desen in _SIRALI_OBEK):
        return True
    if obek.startswith(("kırkpınar", "tarihi kırkpınar")):
        return 600 < deger < 999
    if deger > 200:
        return False
    if _YIL_ADI.match(obek):
        return deger % 5 == 0
    if _ETKINLIK.match(obek):
        return deger > 9 and basta or bool(_TAMLAYAN.search(once) or _ETKINLIK_ONU.search(once))
    baskan = _CUMHURBASKANI.match(obek)
    if baskan:
        return baskan.lastindex == deger - 1         # "11. Cumhurbaşkanı Abdullah Gül"
    if deger < 21 and (_ESKI_HUKUMDAR.match(obek) and (devam or e.group(3))
                       or _HUKUMDAR.match(obek) and (_UNVAN_SONU.search(once) or _DEVRI.match(devam))):
        return True
    if obek == "madde" and _UYARINCA.match(devam):
        return True
    return (obek.startswith("lig") and deger < 4
            and bool(_LIG_ONU.search(once) or e.group(3) and _TAKIM_ONU.search(once)))


def _buyukte_yaz(metin: str) -> str:
    parcalar, son = [], 0
    for e in buyuk_harften_once_sira(metin):
        parcalar += [metin[son:e.start()], _sirali_yaz(e.group(1)), " "]
        son = e.end()
    return "".join(parcalar) + metin[son:]


def sira_yazimlarini_ac(metin: str) -> str:
    """Sıra sayısını sonraki kuralların okuduğu biçimde yazar: "7.sınıf" -> "7. sınıf", "3 üncü" -> "3'üncü",
    "3.sü" -> "3'üncüsü", "1., 2. ve 3." -> "1'inci, 2. ve 3.", "5.-8. sıra" -> "5'inci ile 8'inci sıra",
    "3. Lig" -> "3'üncü Lig"."""
    m = _SIRA_EKLI.sub(_ekli_yaz, metin)
    m = _BITISIK.sub(_bitisik_ayir, _IYELIK.sub(_iyelik_yaz, m))
    m = _VIRGULLU.sub(_virgullu_yaz, _NOKTALI_ARALIK.sub(_noktali_aralik_yaz, m))
    return _buyukte_yaz(m)
