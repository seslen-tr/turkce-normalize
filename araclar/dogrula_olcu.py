"""dogrula() ölçümü: tr-tts-norm-bench ve turkce-tts-sinav üzerinde.

Kullanım:
    python araclar/dogrula_olcu.py --bench <tr-tts-norm-bench> --sinav <turkce-tts-sinav> [--ayrinti]

Veri:
    https://github.com/dorukdumlu/tr-tts-norm-bench  (data/tr_customer_lines.jsonl, results/*.jsonl)
    https://github.com/seslen-tr/turkce-tts-sinav    (turkce_tts_sinav/veri/normalizasyon.tsv)

Satırlar:
    A  bench'in kabul ettiği okunuşlardan reddedilen
    B  bench girdilerinde normalize() çıktısından reddedilen
    C  bench'teki sistem çıktıları, bench'in `numbers` etiketine göre (sayılar doğru mu)
    D  kabul edilen okunuşlarda bir sayı kelimesi silinince ya da değişince kabul edilen
    E  sınavın kabul ettiği okunuşlardan reddedilen
    F  sınav girdilerinde normalize() çıktısından reddedilen
    Sonda C'deki yanlış kabuller nedenlerine göre gruplanır.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from turkce_normalize import normalize  # noqa: E402
from turkce_normalize.dogrula import degerler, dogrula  # noqa: E402

SAYI_KELIMELERI = ["bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on", "yirmi", "otuz", "kırk",
                   "elli", "altmış", "yetmiş", "seksen", "doksan", "yüz", "bin", "milyon", "virgül", "buçuk", "kuruş",
                   "lira"]


def jsonl_oku(yol):
    with open(yol, encoding="utf-8") as f:
        return [json.loads(satir) for satir in f if satir.strip()]


def bench_okunuslari(satirlar, ayrinti):
    toplam = red = 0
    for r in satirlar:
        for s in r["spoken"]:
            toplam += 1
            if not dogrula(r["text"], s):
                red += 1
                ayrinti and print(f"  A red {r['id']}: {r['text']!r} -> {s!r}")
    print(f"A. bench'in kabul ettiği okunuşlardan reddedilen: {red}/{toplam}")


def bench_normalize(satirlar, ayrinti):
    red = 0
    for r in satirlar:
        cikti = normalize(r["text"])
        if not dogrula(r["text"], cikti):
            red += 1
            ayrinti and print(f"  B red {r['id']}: {r['text']!r} -> {cikti!r}")
    print(f"B. bench'te normalize() çıktısından reddedilen: {red}/{len(satirlar)}")


def yanlis_kabul_nedeni(cikti, beklenen):
    if re.search(r"\d", cikti):
        return "okunuşta rakam kalmış"
    if degerler(cikti) == degerler(beklenen):
        return "değerler beklenenle aynı (kelime seçimi: sıra sayısı, ek, simge)"
    if degerler(cikti).replace("_", "") == degerler(beklenen).replace("_", ""):
        return "rakam grupları farklı okunmuş (kod sayı gibi, gruplar birleşmiş ya da bölünmüş)"
    return "diğer"


def sistem_ciktilari(bench, ayrinti):
    dogru_kabul = dogru_red = yanlis_red = 0
    yanlis_kabuller = collections.defaultdict(list)
    for yol in sorted(glob.glob(os.path.join(bench, "results", "*.jsonl"))):
        sistem = os.path.basename(yol)[:-len(".jsonl")]
        for o in jsonl_oku(yol):
            kabul = dogrula(o["text"], o["output"])
            if o["numbers"] and kabul:
                dogru_kabul += 1
            elif o["numbers"]:
                dogru_red += 1
                ayrinti and print(f"  C sayıları doğru, red {sistem} {o['id']}: {o['output']!r}")
            elif kabul:
                neden = yanlis_kabul_nedeni(o["output"], o["expected"])
                yanlis_kabuller[neden].append((sistem, o))
            else:
                yanlis_red += 1
    yanlis_kabul = sum(len(v) for v in yanlis_kabuller.values())
    print(f"C. sayıları doğru sistem çıktılarından reddedilen: {dogru_red}/{dogru_kabul + dogru_red}")
    print(f"   sayıları yanlış sistem çıktılarından kabul edilen: {yanlis_kabul}/{yanlis_kabul + yanlis_red}")
    return yanlis_kabuller


def degisimler(satirlar, ayrinti):
    toplam = kabul = 0
    for r in satirlar:
        for s in r["spoken"]:
            kelimeler = s.split(" ")
            taban = degerler(s)
            for i, k in enumerate(kelimeler):
                kok = next((w for w in SAYI_KELIMELERI if k.lower().startswith(w)), None)
                if not kok:
                    continue
                adaylar = [kelimeler[:i] + kelimeler[i + 1:]]  # kelimeyi sil
                if kok in SAYI_KELIMELERI[:8]:  # bir..sekiz: bir sonraki rakam
                    sonraki = SAYI_KELIMELERI[SAYI_KELIMELERI.index(kok) + 1]
                    adaylar.append(kelimeler[:i] + [sonraki + k[len(kok):]] + kelimeler[i + 1:])
                for aday in adaylar:
                    metin = " ".join(aday)
                    if degerler(metin) == taban:
                        continue
                    toplam += 1
                    if dogrula(r["text"], metin):
                        kabul += 1
                        ayrinti and print(f"  D kabul {r['id']}: {metin!r}")
    print(f"D. değeri değişen okunuşlardan kabul edilen: {kabul}/{toplam}")


def sinav(sinav_dizini, ayrinti):
    yol = os.path.join(sinav_dizini, "turkce_tts_sinav", "veri", "normalizasyon.tsv")
    okunus_toplam = okunus_red = normalize_red = girdi = 0
    with open(yol, encoding="utf-8") as f:
        for satir in f:
            if satir.startswith("#") or not satir.strip():
                continue
            kaynak, okunuslar = satir.rstrip("\n").split("\t")[:2]
            girdi += 1
            for s in (o.strip() for o in okunuslar.split(" | ")):
                okunus_toplam += 1
                if not dogrula(kaynak, s):
                    okunus_red += 1
                    ayrinti and print(f"  E red: {kaynak!r} -> {s!r}")
            if not dogrula(kaynak, normalize(kaynak)):
                normalize_red += 1
                ayrinti and print(f"  F red: {kaynak!r} -> {normalize(kaynak)!r}")
    print(f"E. sınavın kabul ettiği okunuşlardan reddedilen: {okunus_red}/{okunus_toplam}")
    print(f"F. sınavda normalize() çıktısından reddedilen: {normalize_red}/{girdi}")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--bench", required=True, help="tr-tts-norm-bench klasörü")
    p.add_argument("--sinav", help="turkce-tts-sinav klasörü (verilmezse E ve F atlanır)")
    p.add_argument("--ayrinti", action="store_true", help="reddedilen ve kabul edilen örnekleri yaz")
    a = p.parse_args()

    satirlar = jsonl_oku(os.path.join(a.bench, "data", "tr_customer_lines.jsonl"))
    bench_okunuslari(satirlar, a.ayrinti)
    bench_normalize(satirlar, a.ayrinti)
    yanlis_kabuller = sistem_ciktilari(a.bench, a.ayrinti)
    degisimler(satirlar, a.ayrinti)
    if a.sinav:
        sinav(a.sinav, a.ayrinti)

    print("\nSayıları yanlış ama kabul edilen sistem çıktıları, nedene göre:")
    for neden, ornekler in sorted(yanlis_kabuller.items(), key=lambda kv: -len(kv[1])):
        print(f"  {len(ornekler):3d}  {neden}")
        for sistem, o in ornekler[:3]:
            print(f"       {sistem} {o['id']}: {o['text']!r} -> {o['output']!r}")


if __name__ == "__main__":
    main()
