"""
dogrula(): okunuştaki değerlerin kaynaktaki rakamlarla karşılaştırılması.

Aynı değerleri söyleyen her okunuş kabul edilmeli, tek bir değeri farklı olan okunuş reddedilmeli. Bilinen sınırlar
da test edilir; biri düzelirse test kırılır ve modül başındaki not güncellenir.
"""
import unittest

from turkce_normalize import normalize
from turkce_normalize.dogrula import degerler, dogrula


class AyniDegerler(unittest.TestCase):
    def test_kabul(self):
        ornekler = [
            ("Borcunuz 3.250 TL.", "Borcunuz üç bin iki yüz elli lira."),
            ("Saat 14:30'da.", "Saat on dört buçukta."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli lira elli kuruş."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli virgül elli lira."),
            ("Kartınızdan 0,75 TL kesildi.", "Kartınızdan yetmiş beş kuruş kesildi."),
            ("Limitiniz 2,5 milyon TL.", "Limitiniz iki milyon beş yüz bin lira."),
            ("Limitiniz 2,5 milyon TL.", "Limitiniz iki buçuk milyon lira."),
            ("Ekstreniz 05.02.2027'de kesilecek.", "Ekstreniz beş şubat iki bin yirmi yedide kesilecek."),
            ("Saat 17:00'ye kadar.", "Saat on yediye kadar."),
            ("Sizi 14.30'da arayacağız.", "Sizi on dört buçukta arayacağız."),
            ("Çağrı merkezi 0850 222 0 333.", "Çağrı merkezi sıfır sekiz beş sıfır iki iki iki sıfır üç üç üç."),
            ("Çağrı merkezi 0850 222 0 333.", "Çağrı merkezi sıfır sekiz yüz elli, iki yüz yirmi iki, sıfır, üç yüz"
                                              " otuz üç."),
            ("Dışarısı -3 °C.", "Dışarısı eksi üç derece."),
            ("Faiz %3,5'ten %3,25'e indi.", "Faiz yüzde üç buçuktan yüzde üç virgül yirmi beşe indi."),
            ("2 bin 240 TL ceza.", "İki bin iki yüz kırk lira ceza."),
            ("Dahili 1234.", "Dahili on iki otuz dört."),
            ("Sonu 4521 ile biten kartınız.", "Sonu dört beş iki bir ile biten kartınız."),
            ("Görüşmeniz 10:15'te.", "Görüşmeniz on on beşte."),
            ("₺500 milyon tasarruf", "beş yüz milyon lira tasarruf"),
            # PR #4'teki inceleme: tr-tts-norm-bench'in kabul ettiği okunuşlar
            ("Başvurunuz 2026-11-14 tarihinde alındı.",
             "Başvurunuz on dört kasım iki bin yirmi altı tarihinde alındı."),
            ("Prim tutarınız 15% arttı.", "Prim tutarınız yüzde on beş arttı."),
            ("Toplam borcunuz 2450.75 TL.", "Toplam borcunuz iki bin dört yüz elli lira yetmiş beş kuruş."),
            ("Faiz oranı %3,49 olarak güncellendi.", "Faiz oranı yüzde üç virgül dört dokuz olarak güncellendi."),
            ("Dolar kuru 34,75 seviyesinde.", "Dolar kuru otuz dört virgül yedi beş seviyesinde."),
            ("Komisyon oranı % 0,25.", "Komisyon oranı yüzde sıfır virgül iki beş."),
            ("Faiz oranı %3.5 olarak güncellendi.", "Faiz oranı yüzde üç nokta beş olarak güncellendi."),
            ("Ortalama bekleme süresi 1.5 dakika.", "Ortalama bekleme süresi bir buçuk dakika."),
            ("Kartınızın son dört hanesi 0042.", "Kartınızın son dört hanesi sıfır sıfır kırk iki."),
            ("Ekstreniz 05 Şubat'ta kesilecek.", "Ekstreniz beş şubatta kesilecek."),
            ("Bu noktada 3 TL ödendi.", "Bu noktada üç lira ödendi."),
            ("±0,5 mm", "artı eksi sıfır virgül beş milimetre"),
            ("Kart ve/veya hesap 250 TL.", "Kart ve/veya hesap iki yüz elli lira."),
            ("532 123", "beş yüz otuz iki yüz yirmi üç"),
            ("532 123", "beş yüz otuz iki, yüz yirmi üç"),
        ]
        for kaynak, okunus in ornekler:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertTrue(dogrula(kaynak, okunus))


class FarkliDeger(unittest.TestCase):
    def test_red(self):
        ornekler = [
            ("Borcunuz 3.250 TL.", "Borcunuz üç iki yüz elli lira."),
            ("Borcunuz 3250 TL.", "Borcunuz üç iki yüz elli lira."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli lira."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli kuruş elli lira."),
            ("Kartınızdan 0,75 TL kesildi.", "Kartınızdan yetmiş beş lira kesildi."),
            ("Ekstreniz 05.02.2027'de kesilecek.", "Ekstreniz beş mart iki bin yirmi yedide kesilecek."),
            ("Saat 17:00'ye kadar.", "Saat on yedi buçuğa kadar."),
            ("Görüşmeniz 10:15'te.", "Görüşmeniz on bir beşte."),
            ("Dışarısı -3 °C.", "Dışarısı üç derece."),
            ("Aylık faiz %4,25.", "Aylık faiz dört virgül yirmi beş."),
            ("Limitiniz 45.000 TL.", "Limitiniz kırk beş sıfır sıfır sıfır lira."),
            ("Nüfus 1.250.000.", "Nüfus bir milyon iki yüz elli."),
            # 0.1.11'in issue #3'teki okunuşları
            ("₺10,7 milyon", "on lira yetmiş kuruş milyon"),
            ("₺5 milyar", "beş lira milyar"),
            ("2012/3165 sayılı", "üç bin yüz altmış beşte iki bin on iki sayılı"),
            ("7/24 hizmet", "yirmi dörtte yedi hizmet"),
            ("3.250,00 TRY", "üç bin iki yüz elli virgül sıfır tereye"),
            # nokta binlik sayılıp gruplar birleşiyordu (PR #4'teki inceleme ve bench'teki sistem çıktıları)
            ("Toplam borcunuz 2450.75 TL.", "Toplam borcunuz iki yüz kırk beş bin yetmiş beş lira."),
            ("Toplam borcunuz 2450.75 TL.", "Toplam borcunuz iki bin dört yüz elli yetmiş beş lira."),
            ("Doğum tarihiniz 14.03.1988 mi?",
             "Doğum tarihiniz on dört milyon otuz bir bin dokuz yüz seksen sekiz mi?"),
            ("Sizi saat 14.45'te arayacağız.", "Sizi saat bin dört yüz kırk beşte arayacağız."),
            ("Faiz oranı %3.5.", "Faiz oranı yüzde otuz beş."),
            ("Ortalama bekleme süresi 1.5 dakika.", "Ortalama bekleme süresi on beş dakika."),
            # baştaki sıfırlar düşüyordu
            ("Kartınızın son dört hanesi 0042.", "Kartınızın son dört hanesi kırk iki."),
            ("Dahili numaramız 007.", "Dahili numaramız yedi."),
            ("Tutar 3,05 TL.", "Tutar üç virgül beş lira."),
            # okunuşta rakam kaldı
            ("Doğum tarihiniz 14.03.1988 mi?", "Doğum tarihiniz 14.03.1988 mi?"),
            ("Toplantı 16:30'da.", "Toplantı on altı 30'da."),
            # okunuşta simge kaldı
            ("Size %15 indirim tanımlandı.", "Size %on beş indirim tanımlandı."),
            ("Bakiyeniz 250 TL.", "Bakiyeniz iki yüz elli ₺."),
        ]
        for kaynak, okunus in ornekler:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertFalse(dogrula(kaynak, okunus))


class Degerler(unittest.TestCase):
    def test_kelimeler_sayiya(self):
        self.assertEqual(degerler("bin dokuz yüz yetmiş beşte"), "1975")
        self.assertEqual(degerler("dördüncü onuncusu"), "4_10")
        self.assertEqual(degerler("artı doksan iki yüz on iki"), "90_212")
        self.assertEqual(degerler("iki virgül beş milyon lira"), "2,5_1000000L")

    def test_art_arda_sayilarin_arasi_korunur(self):
        self.assertEqual(degerler("üç iki yüz elli lira"), "3_250L")
        self.assertEqual(degerler("üç bin iki yüz elli lira"), "3250L")
        self.assertEqual(degerler("on on beşte"), "10_15")
        self.assertEqual(degerler("beş şubat iki bin yirmi yedi"), "5_2_2027")


class NormalizeCiktisi(unittest.TestCase):
    """README'deki örneklerin normalize() okunuşları kontrolden geçer."""

    def test_readme_ornekleri(self):
        for kaynak in [
            "Toplantı 14:30'da, %18 KDV dahil 1.250,50 ₺.",
            "Sözleşme 15.03.2026 tarihinde yenilenecek.",
            "Abdülhamit 1876-1909 arasında hüküm sürdü.",
            "3-5 kişilik ekip -5 derecede çalıştı.",
            "Doğrulama kodunuz 668866",
            # tr-tts-norm-bench'te reddediliyordu
            "Başvurunuz 2026-11-14 tarihinde alındı.",
            "Prim tutarınız 15% arttı.",
            "Toplam borcunuz 2450.75 TL.",
            "Sizi +90 532 123 45 67 numarasından arayacağız.",
        ]:
            with self.subTest(kaynak=kaynak):
                self.assertTrue(dogrula(kaynak, normalize(kaynak)))


class BilinenSinirlar(unittest.TestCase):
    def test_yabanci_alt_birim_okunmaz(self):
        self.assertFalse(dogrula("1 USD = 0,83 EUR", "bir dolar eşittir seksen üç sent"))
        self.assertFalse(dogrula("10,5 GBP", "on sterlin elli peni"))

    def test_duz_rakam_dizisi_gruplanabilir(self):
        self.assertTrue(dogrula("MS 735", "MS yedi otuz beş"))
        self.assertTrue(dogrula("3250 adet", "üç iki yüz elli adet"))

    def test_sayi_gibi_baslayan_kelimeler(self):
        self.assertTrue(dogrula("Ona 3.250 TL ödendi.", "Ona üç bin iki yüz elli lira ödendi."))
        self.assertFalse(dogrula("Ona 3.250 TL ödendi.", "Kendisine üç bin iki yüz elli lira ödendi."))

    def test_yuz_iki_turlu_sayilir(self):
        self.assertEqual(degerler("beş yüz otuz iki yüz yirmi üç"), "530_223")
        self.assertEqual(degerler("beş yüz otuz iki yüz yirmi üç", secimler=1), "532_123")
        self.assertTrue(dogrula("530 223", "beş yüz otuz iki yüz yirmi üç"))

    def test_uslup_denetlenmez(self):
        self.assertTrue(dogrula("Kredinizin 3. taksiti", "Kredinizin üç. taksiti"))
        self.assertTrue(
            dogrula("Kargo numaranız 7340 1129", "Kargo numaranız yedi bin üç yüz kırk, bin yüz yirmi dokuz")
        )

    def test_kesir_ve_roma_rakami_okunmaz(self):
        self.assertFalse(dogrula("3/4 su bardağı", "dörtte üç su bardağı"))
        self.assertFalse(dogrula("1/2 kilo", "yarım kilo"))
        self.assertFalse(dogrula("XX. yüzyıl", "yirminci yüzyıl"))


if __name__ == "__main__":
    unittest.main()
