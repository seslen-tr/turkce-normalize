"""dogrula() sıra sayısı denetimi: "3. taksit" "üçüncü taksit" diye söylenir, "üç taksit" diye değil.

Değer dizisinden ayrı bir adımdır ve yalnız reddeder: değerleri tutmayan bir okunuşu kabul ettiremez. Hangi sıra
sayılarına bakmadığı ``dogrula`` modülünün başındaki sınırlarda yazılı.
"""
from __future__ import annotations

import re
from collections import Counter

from ..sayilar import sira_oku, turkce_kucuk
from .cozumleme import _EK, _kelime

_SIRA_EKI = r"[ıiuü]?nc[ıiuü]"
# Sayının önünde harf, rakam, ayraç ya da para işareti olmamalı ("166/1. madde", "n11.com"). "10 000. ziyaretçi"de 000
# ayrı bir sayı değildir.
_ONU_BOS = r"(?<![\w.,:/@%₺$€£])(?!(?<=\d[ \u00a0])\d{3}\b)"
# "3. taksit", "1.000. müşteri": noktadan sonra küçük harfli bir kelime gelir. Dört haneli düz sayı kod olabilir
# ("Kodunuz 4821. bu kodu paylaşmayın"); "3. e-Devlet", "3. iPhone" ve "3. banka.com" yeni bir cümledir.
_NOKTALI = re.compile(_ONU_BOS + r"(\d{1,3}(?:\.\d{3}){0,4})\.[ \u00a0]+([a-zçğıöşüâîû]{2,})(?![\w-]|[.:@/]\w)")
# "3'üncü", "3üncü", "5 inci", "68. nci"
_EKLI = re.compile(_ONU_BOS + rf"(\d{{1,3}}(?:\.\d{{3}}){{1,4}}|\d{{1,15}})\.?[ \u00a0]?['’]?({_SIRA_EKI}[^\W\d_]*)")
# Numaralı liste maddesi: satır başında ya da noktalama, "ve", "veya"dan sonra. "1. ve 2. taksit" madde değildir.
# "\s\W*" ve {0,60}: "\s+\W*" ve sınırsız "*" uzun boşluk, "- - -" ve "(((" dizilerinde karesel yavaşlıyordu.
_MADDE = re.compile(
    r"(?:^|[\n.:;,(–-]|\bve|\bveya)[ \u00a0\t•*(>-]{0,60}(?<!\d)(\d{1,2})\.\s(?!\s*(?:ve|veya|ile|ila)\b)\W*(\w+)"
)


def _sira_ekli(ek: str) -> bool:
    """Sıra ekiyle başlayan bir ek mi: "üncü", "uncusu"? Uzun kelimelere bakılmaz, _EK onlarda çok yavaşlar."""
    return len(ek) < 16 and re.match(_SIRA_EKI, ek) is not None and _EK.fullmatch(ek) is not None


def _soylenenler(metin: str) -> Counter:
    """Sıra ekli sayı kelimelerinin değerleri: "on ikinci ve yüzüncü" → 2 ve 100. Ek ayrı da yazılabilir ("beş inci",
    "beş'inci"); normalize() "5 inci"yi böyle okur. Rakamlar da ayrı kelimedir: "birlikte 50 inci"de "inci"
    "birlikte"nin eki değildir."""
    degerler: Counter = Counter()
    kelimeler = re.findall(r"\d+|[^\W\d_]+", turkce_kucuk(metin))
    for kelime, sonraki in zip(kelimeler, kelimeler[1:] + [""]):
        bilgi = _kelime(kelime)
        if bilgi and bilgi[0] in ("birler", "onlar", "yuzler", "olcek") \
                and (re.search(_SIRA_EKI, kelime) or _sira_ekli(sonraki)):
            degerler[bilgi[1]] += 1
    return degerler


def _liste_maddeleri(kaynak: str) -> set:
    """Numaralı listedeki sayıların yerleri. "1. kimlik, 2. ikametgâh" "bir, kimlik, iki, ikametgâh" diye de okunur;
    aynı kelimeyi sayan "1. taksit ..., 2. taksit ..." liste değildir."""
    maddeler = [(int(e.group(1)), turkce_kucuk(e.group(2))[:4], e.start(1)) for e in _MADDE.finditer(kaynak)]
    yerler = set()
    for (n, kelime, yer), (sonraki_n, sonraki_kelime, sonraki_yer) in zip(maddeler, maddeler[1:]):
        if sonraki_n == n + 1 and kelime != sonraki_kelime:
            yerler |= {yer, sonraki_yer}
    return yerler


def _yazilanlar(kaynak: str) -> list:
    """Kaynakta rakamla yazılmış açık sıra sayıları."""
    sayilar = [e.group(1) for e in _EKLI.finditer(turkce_kucuk(kaynak)) if _sira_ekli(e.group(2))]
    liste = _liste_maddeleri(kaynak)
    for e in _NOKTALI.finditer(kaynak):
        bilgi = _kelime(e.group(2))
        tarih = bilgi is not None and bilgi[0] == "ay"  # "15. ağustos"
        if not tarih and e.start(1) not in liste and not re.match(_SIRA_EKI, e.group(2)):
            sayilar.append(e.group(1))
    return [int(s.replace(".", "")) for s in sayilar]


def siralar_tutar(kaynak: str, okunus: str) -> bool:
    """Kaynaktaki her açık sıra sayısı okunuşta sıra ekiyle söyleniyor mu?"""
    beklenen = _soylenenler(kaynak)
    for n in _yazilanlar(kaynak):
        beklenen += _soylenenler(sira_oku(n))
    return not beklenen - _soylenenler(okunus)
