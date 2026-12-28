"""
Türkçe cümle ayırıcı — LLM token akışını cümle cümle TTS'e vermek için.

Doğallık hissinin kaynağı bu: cevabın tamamı bitmeden ilk cümle
seslendirilmeye başlar. Kısaltmalarda ve tarihlerde yanlış bölme yapmaz.

    ayirici = CumleAyirici()
    for parca in llm_akisi:
        for cumle in ayirici.push(parca):
            seslendir(cumle)
    for cumle in ayirici.flush():
        seslendir(cumle)
"""
from __future__ import annotations

import re
from typing import AsyncIterable, AsyncIterator, Iterable, Iterator, List

from .sayilar import _SIRA_ADI, turkce_kucuk

#: Ardından nokta gelince cümleyi bitirmeyen kısaltmalar (küçük harfle).
KISALTMALAR = {
    "dr", "prof", "doç", "av", "sn", "sayın", "no", "tel", "vb", "vs", "vd",
    "bkz", "örn", "ltd", "şti", "mah", "cad", "sok", "apt", "bl", "kat",
}

_SONLANDIRICI = re.compile(r"[.!?…]+[\s\"'»)]*")
_KISALTMA_SONU = re.compile(r"([^\W_]+)\.\s*$")
_SAYI_SONU = re.compile(r"\d\.\s*$")
_YALNIZ_NUMARA = re.compile(r"^\s*\d{1,3}\.[\s\"'“”‘’«»]*$")
# Noktalı baş harf zinciri: "T.C.", "A.Ş.", "M.Ö." (ardından büyük harf ya da rakam gelse de cümle bitmez)
_TEK_HARF = re.compile(r"(?<![^\W_])[^\W\d_]\.$")
_BAS_HARFLER = re.compile(r"(?<![^\W_])(?:[^\W\d_]\.){2,}\s*$")

_PENCERE = 64

#: Bundan kısa cümleler tek başına gönderilmez, sonrakiyle birleşir ("Evet.").
MIN_UZUNLUK = 12


class CumleAyirici:
    """Akış halinde cümle üretir.

    LLM'den gelen token'ları ``push()`` ile besle, dönen listedeki cümleleri
    hemen TTS kuyruğuna at. Akış bitince ``flush()`` çağır.
    """

    def __init__(self, min_uzunluk: int = MIN_UZUNLUK) -> None:
        self.min_uzunluk = min_uzunluk
        self._tampon = ""

    def push(self, parca: str) -> List[str]:
        self._tampon += parca
        cikan: List[str] = []
        ara = 0

        while True:
            eslesme = _SONLANDIRICI.search(self._tampon, ara)
            if not eslesme:
                break

            son = eslesme.end()
            aday = self._tampon[:son]
            # Yalnızca adayın sonu incelenir; bütün tamponu her noktada baştan
            # taramak uzun metinde işi ikinci dereceden yavaşlatır.
            kuyruk = aday[-_PENCERE:]
            kisaltma = _KISALTMA_SONU.search(kuyruk)
            if kisaltma is not None and kisaltma.start() == 0 and aday[-_PENCERE - 1:-_PENCERE].isalnum():
                kisaltma = None      # pencereye sığmayan uzun kelime, kısaltma olamaz

            sonraki = self._tampon[son:son + 1]
            bekle = (
                (kisaltma is not None and turkce_kucuk(kisaltma.group(1)) in KISALTMALAR)  # "Dr. Ayşe"
                or _SAYI_SONU.search(kuyruk) is not None                                   # "15.03.2026"
                or len(aday.strip()) < self.min_uzunluk                                    # "Evet."
                # ardından küçük harf: cümle bitmedi ("XX. yüzyıl", "vb. şeyler"; 0.1.4)
                or (sonraki.isalpha() and sonraki == turkce_kucuk(sonraki) and eslesme.group(0)[0] == ".")
                # yalnız sıra numarası: '2. "Bilmiyorum…"' bölünüp tek başına "iki." okunuyordu (04.11)
                or _YALNIZ_NUMARA.match(aday) is not None
                # noktadan hemen sonra harf: sözcük içi nokta ("T.C.", "A.Ş."): "T." tek başına "te" okunuyordu,
                # "C. kimlik…" ayrı cümle (21.11.2026)
                or (sonraki.isalpha() and eslesme.group(0) == "." and _TEK_HARF.search(kuyruk) is not None)
                or _BAS_HARFLER.search(kuyruk) is not None                                 # "M.Ö. 300"
            )

            if bekle:
                ara = son            # bu noktayı atla, bir sonrakine bak
                continue

            cikan.append(aday.strip())
            self._tampon = self._tampon[son:]
            ara = 0
        return cikan

    def flush(self) -> List[str]:
        """Akış bittiğinde tamponda kalanı verir."""
        kalan = self._tampon.strip()
        self._tampon = ""
        return [kalan] if kalan else []


def cumleleri_ayir(metin: str, min_uzunluk: int = MIN_UZUNLUK) -> List[str]:
    """Tek parça metni cümlelere böler."""
    ayirici = CumleAyirici(min_uzunluk)
    return ayirici.push(metin) + ayirici.flush()


def cumle_akisi(akis: Iterable[str], min_uzunluk: int = MIN_UZUNLUK) -> Iterator[str]:
    """Parça akışını (ör. LLM stream'i) cümle akışına çevirir."""
    ayirici = CumleAyirici(min_uzunluk)
    for parca in akis:
        yield from ayirici.push(parca)
    yield from ayirici.flush()


async def cumle_akisi_async(akis: AsyncIterable[str], min_uzunluk: int = MIN_UZUNLUK) -> AsyncIterator[str]:
    """``cumle_akisi`` ile aynı, async akışlar için."""
    ayirici = CumleAyirici(min_uzunluk)
    async for parca in akis:
        for cumle in ayirici.push(parca):
            yield cumle
    for cumle in ayirici.flush():
        yield cumle


# normalize() "yüzde 31. İSKİ" ve "8. Dr. Ali" gibi cümle sonlarında sonraki kelimeyi okurken küçük harfe çevirir (4, 14
# ve 16. adım); 17. adım da sayıyı sıra sayısı sanırdı. Cümle sonu olduğu belli olan sayı o adıma dek bir imle
# (Unicode'un metinde kullanılmayan karakteri) tutulur. Belli olmayan sıra sayısı kalır: "47. ABD Başkanı".
CUMLE_SONU_IMI = "\ufdd0"
_BUYUKTEN_ONCE = re.compile(r"(?<![\w.,])(\d+(?:[.,:]\d+)*)\.(?=\s+([A-ZÇĞİÖŞÜÂÎÛ][^\n]{0,80}))")
_ADRES_PARA = re.compile(r"(?:cad|cd|sok|sk|blv|apt)\.|(?:cadde|sokak|sokağ|yıl|tl|try|usd|eur|gbp)(?!\w)")
_ETKINLIK_ADI = re.compile(
    r"(?:[^\W_][\w'’-]*\.?\s+){1,8}?(?:(?:zirve|kupa|şampiyona|turnuva|toplantı|koşu|gece|buluşma)s|fuar|festival"
    r"|kongre|kurultay|çalıştay|konferans|ödül|şenli|oyun|gün|sempozyum|forum|yarış|olimpiyat|anma|maraton|seminer"
    r"|sergi|kamp|okul)")
_CUMLE_BASI = re.compile(r"(?:dr|prof|doç|av|sn|op|uzm)\.|[ıi]s[bs]n(?!\w)")
_MIKTARDAN_SONRA = re.compile(
    r"(?:%|(?<!\w)(?:yüzde|binde|no|((?:sayı|not|puan|bakiye|saat|numara|tutar|ücret|kod|şifre|s[ıi]fre|parola|oran|yaş"
    r"|süre|büyüklüğ|hakk|fiyat|borc|aded|miktar|sıcaklığ|skor|ortalama|dakika|nüfus)"
    r"(?:s?[ıiuü]|([ıiuü]?[nm][ıiuü]z)))))(:?)[ \t]*$")
_DUZ_YAZI = re.compile(r"[,'’]|(?<!\w)(?:ve|ile)(?!\w)", re.I)
# Unvandan önce: "Kişi sayısı 8. Dr. Ali" cümle sonu; "Türkiye'nin 9. Prof. Dr." ve metin başındaki "2. Dr." değil
_YENI_SOZ = re.compile(r"[^\s.!?:;](?<![ıiuü]n)\s+$")


def cumle_sonunu_imle(metin: str) -> str:
    """Büyük harften önceki "N."yi, cümle sonu ya da liste numarası olduğu belliyse, noktadan sonra imler."""
    metin, liste, onceki = metin.replace(CUMLE_SONU_IMI, ""), set(), None
    for e in _BUYUKTEN_ONCE.finditer(metin):             # liste: "1. SMS 2. KDV"; değil: "1. TBMM'nin açılışı 2. TBMM"
        ad = re.match(r"\w+", turkce_kucuk(e.group(2))).group(0)
        ara = metin[onceki[0].end():e.start()] if onceki else ""
        once = metin[max(0, e.start() - 9):e.start()].rstrip(" \t")[-1:]
        if (onceki and e.group(1) == str(int(onceki[0].group(1)) + 1)
                and ad != onceki[1] and len(ara.split()) < 5 and (onceki[2] or not _DUZ_YAZI.search(ara))):
            liste.update((onceki[0].start(), e.start()))
            onceki = (e, ad, onceki[2])
        else:
            onceki = (e, ad, once == ":") if e.group(1) == "1" and once in ("", "\n", ":") else None
        onceki = None if _SIRA_ADI.match(ad) else onceki

    def imle(e: re.Match) -> str:
        sonra, once = turkce_kucuk(e.group(2)), turkce_kucuk(metin[max(0, e.start() - 30):e.start()])
        miktar = _MIKTARDAN_SONRA.search(once)
        son = not _ADRES_PARA.match(sonra) and (
            e.start() in liste or not re.fullmatch(r"\d+|\d{1,3}(?:\.\d{3})+", e.group(1))
            or miktar and (miktar.group(2) or miktar.group(3) or not _SIRA_ADI.match(sonra))
            and (not miktar.group(1) or miktar.group(3) or e.group(1) not in ("1", "2", "3", "4"))
            or _CUMLE_BASI.match(sonra) and _YENI_SOZ.search(once) and not _ETKINLIK_ADI.match(sonra))
        return e.group(0) + (CUMLE_SONU_IMI if son else "")

    return _BUYUKTEN_ONCE.sub(imle, metin)
