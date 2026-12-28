"""Kısaltma tabloları: açılımı okunanlar, kelime gibi okunanlar, okunuşu açıkça yazılanlar ve büyük harfle yazılsa
da kısaltma sayılmayan sıradan kelimeler. 08.12.2026'da normalize.py'den ayrıldı (700 satır sınırı); davranış aynı,
eski içe aktarmalar (``from turkce_normalize.normalize import KISALTMALAR``) çalışmaya devam eder."""
from __future__ import annotations

KISALTMALAR = {
    "KDV": "katma değer vergisi", "ÖTV": "özel tüketim vergisi",
    "A.Ş.": "anonim şirketi", "Ltd.": "limited", "Şti.": "şirketi",
    "Dr.": "doktor", "Prof.": "profesör", "Doç.": "doçent", "Av.": "avukat",
    "Sn.": "sayın", "No.": "numara", "Tel.": "telefon", "Fax.": "faks",
    "Mah.": "mahallesi", "Cad.": "caddesi", "Sok.": "sokak", "Apt.": "apartmanı",
    "vb.": "ve benzeri", "vs.": "vesaire", "vd.": "ve diğerleri", "bkz.": "bakınız",
    "örn.": "örneğin", "TL": "lira", "TRY": "lira", "USD": "dolar", "EUR": "avro", "GBP": "sterlin",
    "₺": "lira", "$": "dolar", "€": "avro", "£": "sterlin",  # sayısız simge: "1,5 milyon $"
    # "te ce" ayrık okununca tanıyıcı "100." yazıyordu; bitişik "tece" "TC" (21.11.2026)
    "T.C.": "tece", "TCKN": "tece kimlik numarası", "IBAN": "i ban",
    "M.Ö.": "milattan önce", "M.S.": "milattan sonra", "MÖ": "milattan önce",   # "MS" tek başına başka şey de olur
}

BIRIMLER = {
    "km": "kilometre", "cm": "santimetre", "mm": "milimetre",
    "kg": "kilogram", "gr": "gram", "lt": "litre",
    "m²": "metrekare", "m2": "metrekare", "m³": "metreküp",
    "sa.": "saat", "dk.": "dakika", "sn.": "saniye",
}

#: Büyük harfle yazılıp KELİME gibi okunan kısaltmalar. Harf harf okunmaz,
#: Türkçe küçük harfe çevrilir ki model de hecelemeye kalkmasın
#: ("NATO'ya" -> "natoya"). Listeye eklemek serbesttir:
#:     KELIME_GIBI_OKUNANLAR.add("TEKNOFEST")
KELIME_GIBI_OKUNANLAR = {
    # Kurumlar
    "AFAD", "ASKİ", "BEDAŞ", "BOTAŞ", "BUSKİ", "EGO", "İSKİ", "İŞKUR", "İZSU",
    "MİT", "ODTÜ", "RTÜK", "SEDAŞ", "TEDAŞ", "TEİAŞ", "TOKİ", "TÜİK", "YÖK",
    "KOSGEB", "MÜSİAD", "TÜBİTAK", "TÜSİAD", "TÜPRAŞ", "TÜRKSAT",
    # Savunma sanayii ve şirketler
    "ASELSAN", "HAVELSAN", "ROKETSAN", "TOGG",
    # Uluslararası
    "NATO", "NASA", "UEFA",   # FIFA, UNESCO, UNICEF, OPEC, COVID: OKUNUSU_YAZILI
}

#: Tamamı büyük harfle yazıldığında kısaltma SANILMAMASI gereken sıradan
#: kelimeler (başlık, uyarı, büyük harfli cümle). Kısaltma kuralı yalnızca 2–5
#: harfli tokenlara baktığı için liste kısa kelimelerden oluşur.
BILINEN_KELIMELER = {
    # Bağlaçlar, edatlar, soru ekleri
    "VE", "VEYA", "İLE", "YA", "DA", "DE", "Kİ", "MI", "Mİ", "MU", "MÜ", "AMA",
    "FAKAT", "ANCAK", "ÇÜNKÜ", "GİBİ", "İÇİN", "KADAR", "SONRA", "ÖNCE", "HEM",
    # Zamirler ve sık kelimeler
    "BU", "ŞU", "BEN", "SEN", "BİZ", "SİZ", "ONLAR", "HER", "HİÇ", "NE", "NASIL",
    "NEDEN", "NİÇİN", "KİM", "NERDE", "VAR", "YOK", "EVET", "HAYIR", "TAMAM",
    "ÇOK", "AZ", "EN", "DAHA", "İYİ", "KÖTÜ", "BÜYÜK", "KÜÇÜK", "YENİ", "ESKİ",
    "İLK", "SON", "ŞİMDİ", "BUGÜN", "YARIN", "DÜN", "SAAT", "GÜN", "AY", "YIL",
    "HAFTA", "ADET",
    # Sayılar
    "BİR", "İKİ", "ÜÇ", "DÖRT", "BEŞ", "ALTI", "YEDİ", "SEKİZ", "DOKUZ", "ON",
    "YÜZ", "BİN",
    # Arayüz ve tabela kelimeleri
    "UYARI", "DİKKAT", "NOT", "HATA", "BİLGİ", "ACİL", "YASAK", "ÖZEL", "GİRİŞ",
    "ÇIKIŞ", "KAYIT", "ARA", "SİL", "EKLE", "İPTAL", "ONAY", "DUR", "GİT", "GEL",
    "BAK", "AÇ", "KAPAT", "AÇIK", "BAŞLA", "BİTTİ", "HABER", "FİYAT", "SATIŞ",
    "KİRA", "SORU", "CEVAP", "ÖRNEK", "KONU", "ÖZET", "SONUÇ", "AMAÇ",
}

#: Okunuşu ne harf harf ne de Türkçe kelime gibi doğru çıkan kısaltmalar. Anahtar yazıldığı gibi büyük harf, değer
#: kulağa doğru gelen yazım; ek kesmeden sonra uydurulur ("COVID'e" → "kovide"). 08.12.2026: COVID "covıd", FIFA
#: "fıfa", BIST "beısete", QR "küre" okunuyordu (yabancı kısaltmada büyük I Türkçe ı'ya çevriliyordu). Bağlama göre
#: anlamı değişenler (MS, BT) bilerek yok. Listeye eklemek serbesttir: OKUNUSU_YAZILI["NFC"] = "en ef si"
OKUNUSU_YAZILI = {
    # medya
    "AA": "a a", "İHA": "iha", "CNN": "si en en", "BBC": "bi bi si",
    # ekonomi
    "IMF": "ay em ef", "BIST": "bist", "KAP": "kap", "OECD": "o e ce de", "OPEC": "opek",
    # sağlık
    "COVID": "kovid", "AIDS": "eyds", "MR": "emar",
    # günlük hayat ve teknoloji
    "QR": "kü ar", "SIM": "sim", "POS": "pos", "CEO": "si i o", "VIP": "vi ay pi",
    # uluslararası
    "WHO": "dabılyu eyç o", "UNICEF": "yunisef", "UNESCO": "unesko", "FIFA": "fifa",
}
