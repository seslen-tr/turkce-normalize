"""dogrula() iç işleri: okunuşu ve kaynağı parçalara ayırma, değer dizisi ve desen üretme."""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from ..sayilar import turkce_kucuk


_BIRLER = {"sıfır": 0, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "dörd": 4, "beş": 5, "altı": 6, "yedi": 7,
           "sekiz": 8, "dokuz": 9}
_ONLAR = {"on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50, "altmış": 60, "yetmiş": 70, "seksen": 80,
          "doksan": 90}
_OLCEKLER = {"bin": 10**3, "milyon": 10**6, "milyar": 10**9, "trilyon": 10**12}
_AYLAR = {"ocak": 1, "ocağ": 1, "şubat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "haziran": 6, "temmuz": 7,
          "ağustos": 8, "eylül": 9, "ekim": 10, "kasım": 11, "aralık": 12, "aralığ": 12}
_ISARETLER = {"yüzde": "%", "virgül": ",", "nokta": ".", "buçuk": ",5", "buçuğ": ",5", "lira": "L", "tl": "L",
              "try": "L", "kuruş": "K"}

# Bir sayı kelimesinden sonra gelebilecek ekler: hâl, iyelik, çoğul, sıra, ek-fiil ("dörde", "yirmi yedide",
# "dördüncü", "onuncusu", "doksanlarda", "beştir", "yüzlük")
_EK = re.compile(
    r"(?:[ıiuü]?nc[ıiuü])?"
    r"(?:[ıiuü]|y[ıiuü]|s[ıiuü]|n?[ıiuü]n|y?[ae]|n[ae]|n[ıiuü]|n?[dt][ae]n?|[dt][ae]ki|l[ıiuü]k|l[ıiuü]|l[ae]r|y?l[ae]"
    r"|[dt][ıiuü]r|y?[ıiuü]m)*"
)
_KOKLER = sorted(
    [(k, "birler" if d < 10 else "onlar", d) for k, d in {**_BIRLER, **_ONLAR}.items()]
    + [("yüz", "yuzler", 100)]
    + [(k, "olcek", d) for k, d in _OLCEKLER.items()]
    + [(k, "ay", d) for k, d in _AYLAR.items()]
    + [(k, "isaret", d) for k, d in _ISARETLER.items()],
    key=lambda k: -len(k[0]),
)
_PARCA = re.compile(r"\d{4}-\d{1,2}-\d{1,2}(?!\d)|\d+(?:[.,:/]\d+)*|[^\W\d_]+|\S")  # önce ISO tarih: "2026-11-14"
_BINLIKLI = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?")
_NOKTALI_ONDALIK = re.compile(r"\d+\.\d{1,2}")  # "2450.75", "3.5": noktadan sonra üç rakam yoksa binlik değildir
_AYRACLAR = r"[.,:/-]"
_ARA = "_"  # art arda söylenen iki sayının arası
_BOSLUK = "_?"


def _kelime(k: str):
    """Sayı kelimesi, ay ya da işaret kelimesi için (tür, değer, ekli_mi); başka bir kelime için None."""
    k = turkce_kucuk(k)
    for kok, tur, deger in _KOKLER:
        if k.startswith(kok) and _EK.fullmatch(k[len(kok):]):
            return tur, deger, k != kok
    return None


def _tur(parca) -> str:
    bilgi = _kelime(parca[1]) if parca[0] == "kelime" else None
    return bilgi[0] if bilgi else ""


def _parcalar(metin: str) -> list:
    """("sayi", "1.250,50"), ("kelime", "lira"), ("simge", "%"); tutardan önceki ₺ tutarın sonrasına geçer."""
    parcalar, araliklar = [], []
    for m in _PARCA.finditer(metin):
        p = m.group()
        tur = "sayi" if p[0].isdigit() else "kelime" if p[0].isalpha() or p[0] == "_" else "simge"
        parcalar.append((tur, p))
        araliklar.append(m.span())
    cikti, i = [], 0
    while i < len(parcalar):
        tur, p = parcalar[i]
        if p in "-−" and tur == "simge":
            bas, son = araliklar[i]
            # eksi işareti öncesinden ayrık, sonrasındaki sayıya bitişiktir: "Dışarısı -3"; "18-24" ya da
            # "2008 - 2009" aralığı, "COVID-19" değil
            bitisik = i + 1 < len(parcalar) and parcalar[i + 1][0] == "sayi" and araliklar[i + 1][0] == son
            ayrik = bas == 0 or metin[bas - 1].isspace() or metin[bas - 1] in "(["
            if bitisik and ayrik and (not cikti or cikti[-1][0] != "sayi"):
                cikti.append(("simge", "-"))
            i += 1
            continue
        if p == "%" and tur == "simge" and i > 0 and parcalar[i - 1][0] == "sayi" and cikti and cikti[-1][0] == "sayi" \
                and cikti[-2:-1] != [("simge", "%")]:
            # sonraki yüzde işareti sayının önüne geçer: "15%" "%15" gibi "yüzde on beş" okunur
            cikti.insert(len(cikti) - 1, ("simge", "%"))
            i += 1
            continue
        if p == "₺" and i + 1 < len(parcalar) and parcalar[i + 1][0] == "sayi":
            j = i + 2
            while j < len(parcalar) and _tur(parcalar[j]) == "olcek":
                j += 1
            cikti.extend(parcalar[i + 1:j])
            cikti.append(("simge", "₺"))
            i = j
            continue
        cikti.append(parcalar[i])
        i += 1
    return cikti


class _Kelimeler:
    """Sayı kelimelerini değere çevirir: "bin dokuz yüz yetmiş beş" 1975, "on on beş" 10 ve 15."""

    def __init__(self, yaz, secimler: int = 0):
        self.yaz = yaz
        # "otuz iki yüz yirmi" 30 ve 220 de olabilir, 32 ve 120 de: k'inci böyle "yüz"ün okunuşunu secimler'in k'inci
        # biti seçer; sayac kaç tane olduğunu sayar
        self.secimler, self.sayac = secimler, 0
        self.acik = False
        self.toplam = self.blok = 0
        self.son_tur = self.son_deger = None
        self.son_olcek = None
        self.kesir = False  # "virgül"den sonraki sayı: "iki virgül beş milyon" 2,5 ve bir milyon

    def kapat(self):
        if self.acik:
            self.yaz(str(self.toplam + self.blok))
            self.kesir = False
        self.acik = False
        self.toplam = self.blok = 0
        self.son_tur = self.son_deger = self.son_olcek = None

    def baslat(self):
        self.kapat()
        self.acik = True

    def ekle(self, tur: str, deger: int, ekli: bool):
        if tur == "birler" and deger == 0:
            self.kapat()
            self.yaz("0")
            return
        if tur == "birler":
            if not self.acik or self.blok % 10 or self.son_tur == "birler":
                self.baslat()
            self.blok += deger
        elif tur == "onlar":
            if not self.acik or self.blok % 100:
                self.baslat()
            self.blok += deger
        elif tur == "yuzler":
            belirsiz = self.acik and self.blok >= 10 and self.son_tur == "birler"
            yeni = belirsiz and bool(self.secimler >> self.sayac & 1)
            self.sayac += belirsiz
            if yeni:
                self.baslat()
                self.blok = 100
            elif belirsiz:
                # "doksan iki yüz" 90 ve 200 (yeni değilse) ya da 92 ve 100 (yeniyse)
                birler = self.son_deger
                self.blok -= birler
                self.kapat()
                self.acik, self.blok = True, birler * 100
            elif self.acik and self.blok < 10:
                self.blok = (self.blok or 1) * 100
            else:
                self.baslat()
                self.blok = 100
        elif tur == "olcek":
            if not self.acik or self.kesir or (self.son_olcek is not None and deger >= self.son_olcek):
                self.baslat()
            self.toplam += (self.blok or 1) * deger
            self.blok = 0
            self.son_olcek = deger
        self.son_tur, self.son_deger = tur, deger
        if ekli:
            self.kapat()


def _sayi(p: str):
    """Yazılı bir tutarın değeri ("1.250,50", "2,5", "15"); tarih, saat ya da başka bir parça için None."""
    if _BINLIKLI.fullmatch(p):
        p = p.replace(".", "")
    elif re.search(r"[.:/-]", p) or p.count(",") > 1:
        return None
    try:
        return Decimal(p.replace(",", "."))
    except InvalidOperation:
        return None


def _yalin(p: str) -> str:
    """Rakamla yazılmış parçanın değer dizisi, her rakam korunur: "1.250,50" → "1250,50", "05.02.2027" →
    "05_02_2027"."""
    if _BINLIKLI.fullmatch(p):
        return p.replace(".", "")
    return re.sub(r"[.:/-]", _ARA, p)


def _lira_mi(parca) -> bool:
    if parca[0] == "simge":
        return parca[1] == "₺"
    bilgi = _kelime(parca[1]) if parca[0] == "kelime" else None
    return bilgi is not None and bilgi[0] == "isaret" and bilgi[1] == "L"


def _bol(secenek: str, kod: bool) -> str:
    """Bir rakam dizisinin düzenli ifadesi; kod her yerinden bölünebilir."""
    if not kod:
        return re.escape(secenek)
    return _BOSLUK.join(re.escape(r) for r in secenek)


def _grup(g: str, kesir: bool, kod: bool):
    """Bir rakam grubunun söylenebilecek biçimleri ve rakamlarının ayrı ayrı söylenip söylenemeyeceği.

    Ondalık kısım baştaki sıfırıyla söylenir ("3,05" üç virgül beş değildir) ve rakam rakam da okunabilir ("3,49" →
    "üç virgül dört dokuz"). Öteki gruplarda baştaki sıfır okunmayabilir ("05.02" → "beş şubat"), sıfırlardan oluşan
    grup hiç okunmayabilir ("17:00" → "on yedi").
    """
    secenekler = {g} if kesir else {g, str(int(g))}
    if int(g) == 0:
        secenekler.add("")
    return secenekler, kesir or kod or (len(g) > 1 and g.startswith("0"))


def _okunuslar(p: str, kod: bool, para: bool = False) -> str:
    """Rakamla yazılmış bir parçanın söylenebileceği biçimlerin düzenli ifadesi; para: tutar ya da yüzde."""
    if _BINLIKLI.fullmatch(p):
        tam, _, kesir = p.replace(".", "").partition(",")
        return re.escape(tam) + ("," + re.escape(kesir) if kesir else "")
    gruplar, ayraclar = re.split(_AYRACLAR, p), re.findall(_AYRACLAR, p)
    if len(gruplar) == 1:
        # baştaki sıfır yalnız iki haneli sayıda düşebilir ("05 Şubat", "09"); "0042", "046" kodun parçasıdır
        secenekler = {p, str(int(p))} if len(p) == 2 else {p}
        grup_kod = kod or (len(p) > 1 and p.startswith("0"))
        return "(?:" + "|".join(_bol(s, grup_kod) for s in sorted(secenekler, key=len, reverse=True)) + ")"
    ikili = len(gruplar) == 2 and ayraclar[0] in ".:"
    saat = ikili and not para and len(gruplar[1]) == 2 and int(gruplar[0]) <= 24 and int(gruplar[1]) < 60
    siralar = [list(range(len(gruplar)))]
    tarih = len(gruplar) == 3 and ayraclar[0] == ayraclar[1] and ayraclar[0] in "./-"
    if tarih and ayraclar[0] == "-" and len(gruplar[0]) == 4:
        siralar.append([2, 1, 0])  # ISO tarih gün, ay, yıl okunur: "2026-11-14" → "on dört kasım iki bin yirmi altı"
    elif tarih and 0 < int(gruplar[0]) <= 12 and int(gruplar[1]) <= 12:
        siralar.append([1, 0, 2])
    if ikili and ayraclar[0] == ".":
        # "9.6", "2450.75" ondalıktır; saat ("14.30") olabilecekse iki sayı olarak da okunabilir
        siralar = (siralar if saat else []) + [[0, 1, -1]]
    cikti = []
    for sira in siralar:
        ayrac = None
        if sira[-1] == -1:
            sira, ayrac = sira[:-1], ","
        bolumler = []
        for k, i in enumerate(sira):
            ara = (ayrac or ayraclar[k - 1]) if k else ""
            kesir = ara == ","
            secenekler, grup_kod = _grup(gruplar[i], kesir, kod)
            if saat and ayrac is None and i == 1 and gruplar[1] == "30":
                secenekler.add(",5")  # "14:30" → "on dört buçuk"
            if not k:
                ayirac = ""
            elif ayrac == ",":
                ayirac = "[,.]"  # noktalı ondalık "virgül" ya da "nokta" ile okunur: "üç nokta beş"
            elif ara == ",":
                ayirac = ","
            elif ara == ".":
                ayirac = "[_.]"  # "3.5.1" → "üç nokta beş nokta bir" de olabilir
            else:
                ayirac = _ARA
            sirali = sorted(secenekler, key=len, reverse=True)
            bolumler.append(
                "(?:"
                + "|".join(ayirac + _bol(s, grup_kod) if s[:1].isdigit() else re.escape(s) for s in sirali)
                + ")"
            )
        cikti.append("".join(bolumler))
    return "(?:" + "|".join(cikti) + ")"


def _kod_mu(parcalar, i) -> bool:
    """parcalar[i]'deki sayı, istenen büyüklükte gruplarla okunabilecek bir kod mu?"""
    p = parcalar[i][1]
    if re.search(_AYRACLAR, p):
        return False  # "3.250", "1.250,50", tarih ya da saat: parçalarına _okunuslar() bakar
    once = parcalar[i - 1] if i > 0 else None
    if once is not None and once[0] == "simge" and once[1] in "%₺":
        return False
    sonra = parcalar[i + 1] if i + 1 < len(parcalar) else None
    if sonra is not None:
        if sonra[0] == "simge" and sonra[1] in "%₺":
            return False
        if _tur(sonra) in ("olcek", "isaret"):
            return False  # "250 TL", "3 bin", "15 kuruş"
    return True


class _Soylenen:
    """Okunuşun değerlerini toplar; art arda söylenen iki sayının arasına ayraç koyar."""

    def __init__(self):
        self.bolumler: list = []

    def __call__(self, s: str):
        if self.bolumler and self.bolumler[-1][-1:].isdigit() and s[:1].isdigit():
            self.bolumler.append(_ARA)
        self.bolumler.append(s)

    def metin(self) -> str:
        return "".join(self.bolumler)


def _yuru(parcalar, soylenen: bool, birlesik: bool = True, secimler: int = 0, sayac: list | None = None) -> str:
    """Okunuşun değer dizisi ya da yazılı metnin okunuşlarının düzenli ifadesi; sayac'a belirsiz "yüz" sayısı
    eklenir."""
    if soylenen:
        topla = _Soylenen()
        yaz = topla
    else:
        cikti: list = []

        def yaz(s):
            cikti.append(re.escape(s))
    kelimeler = _Kelimeler(yaz, secimler)
    i = 0
    while i < len(parcalar):
        tur, p = parcalar[i]
        if tur == "sayi":
            kelimeler.kapat()
            if soylenen:
                yaz(_yalin(p))
                i += 1
            else:
                i = _yazili_tutar(parcalar, i, cikti, birlesik)
            continue
        bilgi = _kelime(p) if tur == "kelime" else None
        if bilgi is None:
            kelimeler.kapat()
            if tur == "simge" and p in "%-₺±":
                yaz({"%": "%", "-": "-", "₺": "L", "±": "-"}[p])  # "±0,5" → "artı eksi sıfır virgül beş"
            elif tur == "kelime" and turkce_kucuk(p) == "eksi" and i + 1 < len(parcalar):
                yaz("-")
            i += 1
            continue
        ktur, deger, ekli = bilgi
        if deger == "." and not (kelimeler.acik and not ekli and i + 1 < len(parcalar)
                                 and _tur(parcalar[i + 1]) in ("birler", "onlar", "yuzler")):
            # "nokta" yalnız iki sayının arasında ondalık ya da sürüm noktasıdır; "bu noktada" sıradan kelime
            kelimeler.kapat()
            i += 1
            continue
        if ktur in ("ay", "isaret"):
            kelimeler.kapat()
            yaz(str(deger))
            kelimeler.kesir = deger in (",", ".")
        else:
            kelimeler.ekle(ktur, deger, ekli)
        i += 1
    kelimeler.kapat()
    if sayac is not None:
        sayac.append(kelimeler.sayac)
    return topla.metin() if soylenen else _BOSLUK.join(cikti)


def _yazili_tutar(parcalar, i, cikti, birlesik: bool = True) -> int:
    """parcalar[i]'deki sayının ardındaki ölçek kelimeleri ve lirayla okunuşları; sonraki parçanın sırasını döner."""
    p = parcalar[i][1]
    deger = _sayi(p)
    # "2,5 milyon", "3 milyar 755 milyon", "2 bin 240": tek sayı olarak da söylenir
    k, toplam, son, olcekli = i + 1, Decimal(0), None, False
    d = deger
    while birlesik and d is not None and k < len(parcalar) and parcalar[k][0] == "kelime":
        bilgi = _kelime(parcalar[k][1])
        if not bilgi or bilgi[0] != "olcek" or (son is not None and bilgi[1] >= son):
            break
        toplam += d * bilgi[1]
        son, olcekli, k = bilgi[1], True, k + 1
        d = None
        if k < len(parcalar) and parcalar[k][0] == "sayi":
            sonraki = _sayi(parcalar[k][1])
            olcek_izler = k + 1 < len(parcalar) and _tur(parcalar[k + 1]) == "olcek"
            if sonraki is not None and olcek_izler:
                d, k = sonraki, k + 1
            elif sonraki is not None and sonraki < son:
                toplam += sonraki
                k += 1
                break
    if olcekli:
        yazildigi_gibi, tam = _yuru(parcalar[i:k], soylenen=False, birlesik=False), int(toplam)
        kesir = str(toplam).partition(".")[2].rstrip("0")
        if k < len(parcalar) and _lira_mi(parcalar[k]):
            secenekler = [yazildigi_gibi + _BOSLUK + "L", re.escape(f"{tam}L" if not kesir else f"{tam},{kesir}L")]
            if kesir:
                secenekler.append(re.escape(f"{tam}L{int(kesir.ljust(2, '0')[:2])}K"))
            k += 1
        else:
            secenekler = [yazildigi_gibi] + ([re.escape(str(tam))] if not kesir else [])
        cikti.append("(?:" + "|".join(secenekler) + ")")
        return k
    lira = i + 1 < len(parcalar) and _lira_mi(parcalar[i + 1])
    yuzde = i > 0 and parcalar[i - 1] == ("simge", "%")
    temel = _okunuslar(p, _kod_mu(parcalar, i), para=lira or yuzde)
    # ondalıklı tutar: "1.250,50", "0,75", İngilizce yazımla "2450.75" (noktadan sonra iki rakam binlik olamaz)
    ondalik = p.replace(".", "") if _BINLIKLI.fullmatch(p) else p.replace(".", ",") if _NOKTALI_ONDALIK.fullmatch(p) \
        else p
    if lira and re.fullmatch(r"\d+,\d+", ondalik):
        tam, _, kesir = ondalik.partition(",")
        kurus = str(int(kesir.ljust(2, "0")[:2]))
        secenekler = [temel + "L", re.escape(str(int(tam))) + "L" + re.escape(kurus) + "K"]
        if int(tam) == 0:
            secenekler.append(re.escape(kurus) + "K")
        if int(kurus) == 0:
            secenekler.append(re.escape(str(int(tam))) + "L")
        cikti.append("(?:" + "|".join(secenekler) + ")")
        return i + 2
    cikti.append(temel)
    return i + 1
