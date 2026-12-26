"""
dogrula(): okunuştaki değerlerin kaynaktaki rakamlarla karşılaştırılması.

Aynı değerleri söyleyen her okunuş kabul edilmeli, tek bir değeri farklı olan okunuş reddedilmeli. Bilinen sınırlar
da test edilir; biri düzelirse test kırılır ve modül başındaki not güncellenir.
"""
import time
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


class SiraSayilari(unittest.TestCase):
    """Açık bir sıra sayısı sıra ekiyle söylenir; belirsiz olanda iki okunuş da tutar."""

    def test_sira_eki_eksik(self):
        for kaynak, okunus in [
            ("Kredinizin 3. taksiti gecikmiş.", "Kredinizin üç taksiti gecikmiş."),
            ("Kredinizin 3. taksiti gecikmiş.", "Kredinizin üç. taksiti gecikmiş."),
            ("Ofisimiz binanın 12. katında.", "Ofisimiz binanın on iki katında."),
            ("Yarışmada 3'üncü oldu.", "Yarışmada üç oldu."),
            ("Kanunun 5 inci maddesi", "Kanunun beş maddesi"),
            ("1.000. müşterimiz", "bin müşterimiz"),
            ("3-5. maddeler", "üç ile beş maddeler"),
            ("2. ve 3. taksitler", "ikinci ve üç taksitler"),
            ("Otopark -2. katta.", "Otopark eksi iki katta."),
            ("YARIŞMADA 3'ÜNCÜ OLDU.", "YARIŞMADA ÜÇ OLDU."),
            ("Müzik okulu (5. sınıf)", "Müzik okulu beş sınıf"),
            ("3. taksit: 750 TL.", "üç taksit yedi yüz elli lira."),
            ("Yarın 2027 3. taksit ödenecek.", "Yarın iki bin yirmi yedi üç taksit ödenecek."),
            ("1. ve 2. taksit", "bir ve iki taksit"),
            ("Plan: 1. taksit 100 TL, 2. taksit 90 TL.", "Plan: bir taksit yüz lira, iki taksit doksan lira."),
            ("Üçüncü kez 3. taksit", "üçüncü kez üç taksit"),  # öteki "üçüncü" bunu kapatmaz
            ("Üçüncü taksit", "üç taksit"),
            ("5’inci kat", "beş kat"),
            ("5\u00a0inci kat", "beş kat"),
            ("3üncüsü", "üçü"),
            ("bu yüzden 3 üncü kez", "bu yüzden üç kez"),
            ("Merhaba.\n\n2. taksitiniz ödendi.\n", "Merhaba. iki taksitiniz ödendi."),
        ]:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertFalse(dogrula(kaynak, okunus))

    def test_kabul(self):
        for kaynak, okunus in [
            ("Kredinizin 3. taksiti gecikmiş.", "Kredinizin üçüncü taksiti gecikmiş."),
            ("Kanunun 5 inci maddesi", "Kanunun beş inci maddesi"),  # normalize() böyle okur
            ("1.250'nci şubemiz", "bin iki yüz ellinci şubemiz"),
            ("100 bininci abonemiz", "yüz bininci abonemiz"),
            ("03. taksit", "üçüncü taksit"),
            ("0. gün", "sıfırıncı gün"),
            ("Otopark -2. katta.", "Otopark eksi ikinci katta."),
            ("68. nci sezon", "altmış sekizinci sezon"),
            ("3'üncü incir festivali", "üçüncü incir festivali"),
            ("2'nci kartınız", "iki'nci kartınız"),
            ("YARIŞMADA 3'ÜNCÜ OLDU.", "YARIŞMADA ÜÇÜNCÜ OLDU."),
            ("1.000.000. aracını üretti", "bir milyonuncu aracını üretti"),
            ("10 000. ziyaretçimiz", "on bininci ziyaretçimiz"),
            ("1., 2. ve 3. taksit", "bir., ikinci ve üçüncü taksit"),  # normalize() böyle okur
            ("3. Noterlik", "üç noterlik"),  # büyük harften önce belirsiz
            ("TMK 166/1. maddesi", "te me ka yüz altmış altı bölü bir maddesi"),
            ("yüklenici ile birlikte 50 inci maddedeki", "yüklenici ile birlikte ellinci maddedeki"),
            ("bu yüzden 3 üncü kez", "bu yüzden üçüncü kez"),  # "yüzden" + "üncü" = "yüzüncü" değildir
            ("biri 5'inci katta", "biri beşinci katta"),
        ]:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertTrue(dogrula(kaynak, okunus))

    def test_sira_sayisi_olmayan(self):
        for kaynak, okunus in [
            ("Kodunuz 4821. Kimseyle paylaşmayın.", "Kodunuz dört sekiz iki bir. Kimseyle paylaşmayın."),
            ("Kodunuz 4821. bu kodu paylaşmayın", "kodunuz kırk sekiz yirmi bir. bu kodu paylaşmayın"),
            ("Kalan adet 3. iPhone siparişiniz hazır.", "Kalan adet üç. iPhone siparişiniz hazır."),
            ("Kalan hak 3. e-Devlet şifrenizi girin.", "Kalan hak üç. e-Devlet şifrenizi girin."),
            ("Borcunuz ₺250. Ödemek ister misiniz?", "Borcunuz iki yüz elli lira. Ödemek ister misiniz?"),
            ("Siparişi n11.com üzerinden verdim.", "Siparişi en on bir nokta kom üzerinden verdim."),
            ("Kalan borcunuz 450. www.banka.com.tr adresinden ödeyin.",
             "Kalan borcunuz dört yüz elli. banka nokta com nokta tr adresinden ödeyin."),
            ("Belgeler:\n1. kimlik\n2. ikametgâh", "Belgeler: bir, kimlik; iki, ikametgâh"),
            ("Belgeler: 1. kimlik, 2. ikametgâh", "Belgeler: bir, kimlik, iki, ikametgâh"),
            ("Belgeler:\n- 1. T.C. kimlik\n- 2. ikametgâh", "Belgeler: bir, te ce kimlik; iki, ikametgâh"),
            ("2. ikametgâh\n3. gelir belgesi", "iki, ikametgâh; üç, gelir belgesi"),
            ("Belgeler – 1. kimlik, 2. ikametgâh", "Belgeler: bir, kimlik, iki, ikametgâh"),
            ("(1. kimlik; 2. ruhsat ve 3. ehliyet)", "bir, kimlik; iki, ruhsat ve üç, ehliyet"),
            ("1. uygulamayı açın. 2. Girişe basın.", "bir, uygulamayı açın. iki, girişe basın."),
            ("Kalan hak 3. destek@banka.com adresine yazın.", "Kalan hak üç. destek et banka com adresine yazın."),
            ("Artış %20. bu oran sabit", "artış yüzde yirmi. bu oran sabit"),
            ("Saat 14:30. bekliyoruz", "saat on dört otuz. bekliyoruz"),
            ("Madde 5. a) Alıcı öder.", "Madde beş. a, Alıcı öder."),
            ("5 incir", "beş incir"),
            ("Tarih 5. ocak 2027", "Tarih beş ocak iki bin yirmi yedi"),
            ("Sırada 5.", "Sırada beş."),
        ]:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertTrue(dogrula(kaynak, okunus))


    def test_uzun_ek_yavaslatmaz(self):
        bas = time.perf_counter()
        dogrula("3'üncü" + "ın" * 40 + "x", "üç " + "ıncı" + "ın" * 40 + "x")
        self.assertLess(time.perf_counter() - bas, 1)

    def test_uzun_dizi_yavaslatmaz(self):
        for dizi in (" ", "\n", "\t", "- ", "("):
            with self.subTest(dizi=dizi):
                bas = time.perf_counter()
                self.assertTrue(dogrula("1." + dizi * 8000, "bir"))
                self.assertLess(time.perf_counter() - bas, 1)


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
        self.assertTrue(
            dogrula("Kargo numaranız 7340 1129", "Kargo numaranız yedi bin üç yüz kırk, bin yüz yirmi dokuz")
        )

    def test_kesir_ve_roma_rakami_okunmaz(self):
        self.assertFalse(dogrula("3/4 su bardağı", "dörtte üç su bardağı"))
        self.assertFalse(dogrula("1/2 kilo", "yarım kilo"))
        self.assertFalse(dogrula("XX. yüzyıl", "yirminci yüzyıl"))


if __name__ == "__main__":
    unittest.main()
