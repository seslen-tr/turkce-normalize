"""
turkce-normalize — TTS için Türkçe metin normalizasyonu.

Sayıları, tarihleri, saatleri, para tutarlarını, kısaltmaları, Roma
rakamlarını, kesirleri, e-posta ve web adreslerini Türkçe okunuşlarına
çevirir. Bağımlılığı yoktur.

    >>> from turkce_normalize import normalize
    >>> normalize("Toplantı 14:30'da, %18 KDV dahil 1.250,50 ₺.")
    'Toplantı on dört otuzda, yüzde on sekiz katma değer vergisi dahil bin iki yüz elli lira elli kuruş.'
"""
from .belge import okunur_metin, paragraflar, uzun_cumleyi_bol, virgulden_bol
from .cografi import cografi_uygula
from .cumle import CumleAyirici, cumle_akisi, cumle_akisi_async, cumleleri_ayir
from .dogrula import dogrula
from .isaretler import (
    EN_UZUN_DURAKLAMA, VARSAYILAN_DURAKLAMA, Parca,
    isaret_var, isaretleri_ayir, isaretleri_temizle,
)
from .normalize import (
    BILINEN_KELIMELER, BIRIMLER, KELIME_GIBI_OKUNANLAR, KISALTMALAR, OKUNUSU_YAZILI, ROMA_KARA_LISTE,
    araliklari_oku, eposta_ve_adres_oku, kesirleri_oku, kisaltmalari_oku,
    normalize, roma_coz, simgeleri_oku,
)
from .sayilar import (
    HARF_OKUNUSU, bulunma_eki, harf_oku, harfleri_oku, ondalik_oku, rakamlari_tek_tek, roma_ekli_oku, saat_oku,
    sayi_oku, sayiyi_coz, sira_oku, tam_sayi_oku, turkce_buyuk, turkce_kucuk,
)
from .teknik import BIRIM_OKUNUSU, TEKNIK_KISALTMALAR, TEKNIK_TERIMLER, teknik_uygula
from .telaffuz import CBS_TERIMLERI, VARSAYILAN_SOZLUK, YABANCI_ADLAR, sozluk_birlestir, telaffuz_uygula

__version__ = "0.1.15"

__all__ = [
    "normalize",
    # okunuş kontrolü
    "dogrula",
    # belge (Markdown / HTML → okunur metin)
    "okunur_metin", "paragraflar", "uzun_cumleyi_bol", "virgulden_bol",
    # teknik metin
    "teknik_uygula", "TEKNIK_KISALTMALAR", "TEKNIK_TERIMLER", "BIRIM_OKUNUSU",
    # sayılar
    "sayi_oku", "sira_oku", "ondalik_oku", "rakamlari_tek_tek", "sayiyi_coz",
    "bulunma_eki", "harf_oku", "harfleri_oku", "roma_ekli_oku", "saat_oku", "tam_sayi_oku", "turkce_buyuk", "turkce_kucuk", "HARF_OKUNUSU",
    # alt adımlar
    "cografi_uygula", "telaffuz_uygula", "eposta_ve_adres_oku", "simgeleri_oku",
    "kesirleri_oku", "araliklari_oku", "kisaltmalari_oku", "roma_coz",
    # sözlükler
    "KISALTMALAR", "BIRIMLER", "KELIME_GIBI_OKUNANLAR", "BILINEN_KELIMELER", "OKUNUSU_YAZILI",
    "ROMA_KARA_LISTE", "CBS_TERIMLERI", "YABANCI_ADLAR", "VARSAYILAN_SOZLUK", "sozluk_birlestir",
    # cümle ayırıcı
    "CumleAyirici", "cumleleri_ayir", "cumle_akisi", "cumle_akisi_async",
    # işaretler
    "Parca", "isaretleri_ayir", "isaret_var", "isaretleri_temizle",
    "VARSAYILAN_DURAKLAMA", "EN_UZUN_DURAKLAMA",
    "__version__",
]
