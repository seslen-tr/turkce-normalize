"""
Kaynakta olmayan, bu pakette eklenen özelliklerin testleri.

Her sınıf README'deki bir başlığa karşılık gelir. Yanlış pozitif testleri
(dokunulmaması gerekenler) en az doğru dönüşümler kadar önemlidir: TTS'te
yanlış okunmuş bir kelime, hiç okunmamış bir kelimeden kötüdür.
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

from turkce_normalize import bulunma_eki, normalize, ondalik_oku, roma_coz, sayi_oku


class RomaRakamlari(unittest.TestCase):
    def test_yuzyil(self):
        self.assertEqual(normalize("XX. yüzyıl"), "yirminci yüzyıl")
        self.assertEqual(normalize("XIX. yüzyılda yaşadı."), "on dokuzuncu yüzyılda yaşadı.")

    def test_hukumdar_sirasi(self):
        self.assertEqual(normalize("II. Abdülhamit"), "ikinci Abdülhamit")
        self.assertEqual(normalize("III. Selim tahta çıktı."), "üçüncü Selim tahta çıktı.")
        self.assertEqual(normalize("I. Dünya Savaşı"), "birinci Dünya Savaşı")
        self.assertEqual(normalize("Sultan V. Mehmet"), "Sultan beşinci Mehmet")

    def test_cozumleme(self):
        self.assertEqual(roma_coz("MCMXCIX"), 1999)
        self.assertEqual(roma_coz("MMMM"), 4000)
        self.assertEqual(roma_coz("XIV"), 14)

    def test_yanlis_pozitif_yok(self):
        # Soru eki, disk, isim baş harfi, noktasız kullanım
        self.assertEqual(normalize("GELDİ MI. Evet."), "GELDİ MI. Evet.")
        self.assertEqual(normalize("Bu bir CD. Sonra bakarız."), "Bu bir cede. Sonra bakarız.")
        self.assertEqual(normalize("Mehmet V. Delibaş geldi."), "Mehmet V. Delibaş geldi.")
        self.assertEqual(normalize("DİL. sonra", kisaltma_harf_harf=False), "DİL. sonra")  # İ Roma harfi değil
        self.assertEqual(normalize("Bölüm IIII. kısım"), "Bölüm IIII. kısım")  # geçersiz Roma rakamı
        # Büyük harfli kelime ardından yalnızca küçük, hükümdar sırası gibi sayılar
        self.assertEqual(normalize("Not: MD. Ahmet"), "Not: mede. Ahmet")  # sıra sayısı değil, kısaltma


class Kesirler(unittest.TestCase):
    def test_ozel_kesirler(self):
        self.assertEqual(normalize("1/2 kilo un"), "yarım kilo un")
        self.assertEqual(normalize("1/4 saat"), "çeyrek saat")
        self.assertEqual(normalize("3/4 oranında"), "dörtte üç oranında")
        self.assertEqual(normalize("2/3 çoğunluk"), "üçte iki çoğunluk")

    def test_unlu_ve_unsuz_uyumu(self):
        self.assertEqual(normalize("1/5"), "beşte bir")
        self.assertEqual(normalize("1/6"), "altıda bir")
        self.assertEqual(normalize("1/10"), "onda bir")
        self.assertEqual(normalize("3/40"), "kırkta üç")
        self.assertEqual(normalize("7/8"), "sekizde yedi")
        self.assertEqual(normalize("1/9"), "dokuzda bir")
        self.assertEqual(normalize("1/100"), "yüzde bir")
        self.assertEqual(normalize("1/1000"), "binde bir")

    def test_bulunma_eki(self):
        beklenen = {"bir": "de", "iki": "de", "üç": "te", "dört": "te", "beş": "te", "altı": "da",
                    "yedi": "de", "sekiz": "de", "dokuz": "da", "on": "da", "kırk": "ta",
                    "altmış": "ta", "yetmiş": "te", "doksan": "da", "yüz": "de", "milyon": "da"}
        for kelime, ek in beklenen.items():
            with self.subTest(kelime=kelime):
                self.assertEqual(bulunma_eki(kelime), ek)

    def test_tam_sayili_kesir(self):
        self.assertEqual(normalize("2 1/2 kilo"), "iki buçuk kilo")
        self.assertEqual(normalize("3 3/4 metre"), "üç tam dörtte üç metre")
        self.assertEqual(normalize("½ ekmek, 2½ saat"), "yarım ekmek, iki buçuk saat")

    def test_ek_almis_kesir(self):
        self.assertEqual(normalize("Bütçenin 3/4'ü harcandı."), "Bütçenin dörtte üçü harcandı.")

    def test_tarih_olcek_ve_adres_bozulmaz(self):
        self.assertEqual(normalize("15/03/2026"), "on beş mart iki bin yirmi altı")
        self.assertEqual(normalize("1/25.000 ölçekli"), "yirmi beş binde bir ölçekli")
        self.assertEqual(normalize("1:1000 ölçekli"), "binde bir ölçekli")
        self.assertEqual(normalize("No: 5/7"), "No: beş bölü yedi")
        # Payı paydasından büyük olan kesir sayılmaz
        self.assertEqual(normalize("15/03 tarihinde"), "on beş/üç tarihinde")

    def test_kesir_olmayan_egik_cizgi(self):
        # issue #3: karar numarası, 7/24 ve son kullanma tarihi kesir okunuyordu
        self.assertEqual(normalize("2012/3165 sayılı karar"), "iki bin on iki bölü üç bin yüz altmış beş sayılı karar")
        self.assertEqual(normalize("2019/1 sayılı genelge"), "iki bin on dokuz bölü bir sayılı genelge")
        self.assertEqual(normalize("100/200"), "yüz bölü iki yüz")
        self.assertEqual(normalize("7/24 hizmet"), "yedi yirmi dört hizmet")
        self.assertEqual(normalize("7/24'te açık"), "yedi yirmi dörtte açık")
        self.assertEqual(normalize("24/7'de"), "yirmi dört yedide")
        self.assertEqual(normalize("Kartınız 12/29'a kadar geçerli."), "Kartınız on iki yirmi dokuza kadar geçerli.")
        self.assertEqual(normalize("son kullanma tarihi 11/28"), "son kullanma tarihi on bir yirmi sekiz")
        self.assertEqual(normalize("12/29 tarihine kadar geçerli"), "on iki yirmi dokuz tarihine kadar geçerli")
        # başı sıfırlı ay ve dört haneli yıl ("sıfır üç/yirmi yedi", "on iki bölü iki bin yirmi yedi" okunuyordu)
        self.assertEqual(normalize("SKT: 03/27"), "sekate: üç yirmi yedi")
        self.assertEqual(normalize("Kartınız 03/27'ye kadar geçerli."), "Kartınız üç yirmi yediye kadar geçerli.")
        self.assertEqual(normalize("son kullanma tarihi 01/30"), "son kullanma tarihi bir otuz")
        self.assertEqual(normalize("SKT: 12/2027"), "sekate: aralık iki bin yirmi yedi")
        self.assertEqual(normalize("SKT: 03/2027"), "sekate: mart iki bin yirmi yedi")
        self.assertEqual(normalize("SKT:03/27"), "sekate:üç yirmi yedi")
        self.assertEqual(normalize("SKT: 1/2030"), "sekate: ocak iki bin otuz")         # ölçek değil
        self.assertEqual(normalize("son kullanma 1/2030"), "son kullanma ocak iki bin otuz")
        self.assertEqual(normalize("Haritanın ölçeği 1/2000"), "Haritanın ölçeği iki binde bir")
        self.assertEqual(normalize("Geçerlilik ölçeği 1/5000"), "Geçerlilik ölçeği beş binde bir")   # yıl değil
        self.assertEqual(normalize("Geçerlilik ölçeği 1/2000"), "Geçerlilik ölçeği iki binde bir")
        self.assertEqual(normalize("Kapı No: 3/12 geçerli."), "Kapı No: üç bölü on iki geçerli.")
        self.assertEqual(normalize("Kartınız 12/2027'ye kadar geçerli."),
                         "Kartınız aralık iki bin yirmi yediye kadar geçerli.")
        self.assertEqual(normalize("03/27"), "sıfır üç/yirmi yedi")   # bağlam yoksa eskisi gibi
        self.assertEqual(normalize("640/480 çözünürlük"), "altı yüz kırk bölü dört yüz seksen çözünürlük")
        # bağlam yoksa kesir kalır; payda 10'un kuvvetiyse de
        self.assertEqual(normalize("12/29"), "yirmi dokuzda on iki")
        self.assertEqual(normalize("1/16 final"), "on altıda bir final")
        self.assertEqual(normalize("1/1000"), "binde bir")

    def test_kesir_eki_uyar(self):
        # ek okunuşun son sözcüğüne uyar ("üçte ikiü", "on ikia" çıkıyordu)
        self.assertEqual(normalize("1/3'ü"), "üçte biri")
        self.assertEqual(normalize("1/8'i"), "sekizde biri")
        # ünlüyle biten okunuştan sonra iyelik eki: "üçte ikisi", "üçte ikiyi" değil
        self.assertEqual(normalize("Bütçenin 2/3'ü harcandı."), "Bütçenin üçte ikisi harcandı.")
        self.assertEqual(normalize("Oyların 2/3'ünü aldı."), "Oyların üçte ikisini aldı.")
        self.assertEqual(normalize("2/5'i"), "beşte ikisi")
        self.assertEqual(normalize("7/24'e"), "yedi yirmi dörde")


class Araliklar(unittest.TestCase):
    def test_kucuk_sayilar(self):
        self.assertEqual(normalize("3-5 kişi geldi."), "üç beş kişi geldi.")
        self.assertEqual(normalize("10–20 dakika"), "on yirmi dakika")

    def test_buyuk_aralik(self):
        self.assertEqual(normalize("2020-2025 yılları arasında"),
                         "iki bin yirmi ile iki bin yirmi beş yılları arasında")
        self.assertEqual(normalize("1.000-2.000 TL"), "bin ile iki bin lira")

    def test_sira_ve_yuzde_araligi(self):
        self.assertEqual(normalize("3-5. maddeler"), "üçüncü ile beşinci maddeler")
        self.assertEqual(normalize("%10-20 indirim"), "yüzde on ile yirmi indirim")

    def test_saat_ve_tarih_araligi(self):
        self.assertEqual(normalize("14:30-15:30 arası"), "on dört otuz ile on beş otuz arası")
        self.assertEqual(normalize("01.03.2026-05.03.2026"),
                         "bir mart iki bin yirmi altı ile beş mart iki bin yirmi altı")

    def test_eksi_sayi(self):
        self.assertEqual(normalize("-5 derece"), "eksi beş derece")
        self.assertEqual(normalize("Sıcaklık -12,5 oldu."), "Sıcaklık eksi on iki virgül beş oldu.")

    def test_ekli_eksi_sayi(self):
        for yazi, okunus in [
            ("Hava -5'e düştü.", "Hava eksi beşe düştü."),
            ("Gece -5'ten -10'a indi.", "Gece eksi beşten eksi ona indi."),
            ("Otopark -2'de.", "Otopark eksi ikide."),
            ("Sıcaklık gece -5'e düşecek.", "Sıcaklık gece eksi beşe düşecek."),
            ("Faiz -0,5'te sabit.", "Faiz eksi sıfır virgül beşte sabit."),
            ("Hava -5'ten -10'a indi, Erzurum-Kars yolu kapandı.",
             "Hava eksi beşten eksi ona indi, Erzurum Kars yolu kapandı."),
            ("Yarın -10'lara varan soğuklar var.", "Yarın eksi onlara varan soğuklar var."),
            ("Sıcaklık -12,5’e geriledi.", "Sıcaklık eksi on iki virgül beşe geriledi."),
            ("Otopark (-1'inci kat)", "Otopark (eksi birinci kat)"),
            ("-2 nci kat", "eksi ikinci kat"),
            ("AVM'nin -2'nci katında", "avemenin eksi ikinci katında"),
            ("-1., -2. ve -3. katlar", "eksi birinci, eksi ikinci ve eksi üçüncü katlar"),
            # tire eksi değil ya da belirsiz
            ("-7'de gel.", "yedide gel."),
            ("-1998'de doğdum.", "bin dokuz yüz doksan sekizde doğdum."),
            ("-8'inci sınıfa gidiyorum.", "sekizinci sınıfa gidiyorum."),
            ("80'li -90'lı yıllar", "seksenli doksanlı yıllar"),
            ("Kat planı:\n-2'nci kat: yazılım", "Kat planı: ikinci kat: yazılım"),
            ("Kadıköy -3'üncü kat", "Kadıköy üçüncü kat"),
            ("Hava güzel -5'te buluşalım.", "Hava güzel beşte buluşalım."),
            ("Bakiye -15'inde yatacak.", "Bakiye on beşinde yatacak."),
            ("Otopark -3'e kadar geçerli.", "Otopark üçe kadar geçerli."),
            ("Hava -3'e kadar açık.", "Hava üçe kadar açık."),
            ("Güneşli ama hava -5'te.", "Güneşli ama hava eksi beşte."),
            ("Sıcaklık hızla -5'e düştü.", "Sıcaklık hızla eksi beşe düştü."),
            ("Hava -14'teyken çalıştılar.", "Hava eksi on dörtteyken çalıştılar."),
            ("Temmuzda sıcaklık gölgede -44'ü gördü.", "Temmuzda sıcaklık gölgede kırk dördü gördü."),
            ("Hava korsanlığında sanık sayısı -13'e çıktı.", "Hava korsanlığında sanık sayısı on üçe çıktı."),
            ("Bakiye -3'e bölündü.", "Bakiye üçe bölündü."),
            ("Fırın sıcaklığı -200'e ayarlayın.", "Fırın sıcaklığı iki yüze ayarlayın."),
            ("Dondurucu sıcaklığı -18'e ayarlayın.", "Dondurucu sıcaklığı eksi on sekize ayarlayın."),
            ("Asansörle -7'ye çıkın.", "Asansörle yediye çıkın."),
            ("Asansörle -2'ye inin.", "Asansörle eksi ikiye inin."),
            ("Otopark ücretsiz -8'den sonra ücretli.", "Otopark ücretsiz sekizden sonra ücretli."),
            ("Otoparkta 20 araç -5'i yeni- vardı.", "Otoparkta yirmi araç beşi yeni vardı."),
            ("F-16'lar", "fe on altılar"),
            ("Skor 3-1'e geldi.", "Skor üç bire geldi."),
            ("5-10'a kadar", "beş ona kadar"),
        ]:
            with self.subTest(yazi=yazi):
                self.assertEqual(normalize(yazi), okunus)

    def test_bozulmamasi_gerekenler(self):
        self.assertEqual(normalize("0212-555-44-33"),
                         "sıfır iki bir iki beş beş beş dört dört üç üç")
        self.assertEqual(normalize("Skor 3-1 bitti."), "Skor üç bir bitti.")       # a ≥ b: aralık değil
        self.assertRegex(normalize("TR33 0006 1005 9700 6410 0000 01"), r"^tere üç üç sıfır")
        self.assertEqual(normalize("Pafta G22-b-14c-2d"), "Pafta ge yirmi iki be on dört ce iki de")


class Kisaltmalar(unittest.TestCase):
    def test_harf_harf(self):
        self.assertEqual(normalize("TBMM toplandı."), "tebememe toplandı.")
        self.assertEqual(normalize("TRT haberleri"), "terete haberleri")
        self.assertEqual(normalize("AKP ve CHP"), "akape ve cehepe")
        self.assertEqual(normalize("ÖSYM sınavı"), "öseyeme sınavı")
        self.assertEqual(normalize("ĞÜŞ"), "yumuşak ge üşe")

    def test_harfleri_oku_bitisik(self):
        from turkce_normalize import harfleri_oku
        self.assertEqual(harfleri_oku("TBMM"), "tebememe")
        self.assertEqual(harfleri_oku("TR"), "tere")
        self.assertEqual(harfleri_oku("XQ"), "iks kü")          # ünsüzle biten harf adından sonra ayrılır
        self.assertEqual(harfleri_oku("AĞ"), "a yumuşak ge")    # iki sözcüklü harf adı ayrı
        self.assertEqual(normalize("WWF ve XQ"), "çift ve çift ve fe ve iks kü")

    def test_ek_okunusa_baglanir(self):
        self.assertEqual(normalize("TBMM'de oylama"), "tebememede oylama")
        self.assertEqual(normalize("ABD'li yetkili"), "abedeli yetkili")
        self.assertEqual(normalize("TBMM'DE"), "tebememede")

    def test_kelime_gibi_okunanlar(self):
        self.assertEqual(normalize("NATO'ya katıldı."), "natoya katıldı.")
        self.assertEqual(normalize("ASELSAN ve TÜBİTAK"), "aselsan ve tübitak")
        self.assertEqual(normalize("AFAD, TOKİ, ODTÜ"), "afad, toki, odtü")

    def test_sozlukteki_kisaltma_once_gelir(self):
        self.assertEqual(normalize("%18 KDV"), "yüzde on sekiz katma değer vergisi")
        self.assertEqual(normalize("100 TL"), "yüz lira")

    def test_dokunulmamasi_gerekenler(self):
        self.assertEqual(normalize("UYARI: kapı açık"), "UYARI: kapı açık")
        self.assertEqual(normalize("GELDİ MI?"), "GELDİ MI?")
        self.assertEqual(normalize("ANKARA büyükşehir"), "ANKARA büyükşehir")    # 6+ harf
        self.assertEqual(normalize("Henry VIII"), "Henry sekizinci")            # Roma rakamı harf harf okunmaz
        self.assertEqual(normalize("APIyi çağır"), "APIyi çağır")               # ek almış kelime
        self.assertEqual(normalize("TBMM", kisaltma_harf_harf=False), "TBMM")


class EpostaVeAdres(unittest.TestCase):
    def test_eposta(self):
        self.assertEqual(normalize("ali.veli@ornek.com.tr"),
                         "ali nokta veli et ornek nokta kom nokta tere")
        self.assertEqual(normalize("Yazın: destek_2@site.org."),
                         "Yazın: destek alt çizgi iki et site nokta org.")

    def test_url(self):
        self.assertEqual(normalize("https://www.ornek.gov.tr/harita"),
                         "ornek nokta gov nokta tere bölü harita")
        self.assertEqual(normalize("Bkz. http://site.com/a/b-c?x=1&y=2."),
                         "Bkz. site nokta kom bölü a bölü be tire ce.")

    def test_semasiz_alan_adi(self):
        self.assertEqual(normalize("Detay için ornek.com.tr adresine bakın."),
                         "Detay için ornek nokta kom nokta tere adresine bakın.")

    def test_adres_parcalarina_telaffuz_uygulanir(self):
        # Adres sözlükten ÖNCE parçalanır ("api." kalıbı bozulmaz), parçalar
        # sonra sözlükten geçer: "api" -> "ey pi ay", "pdf" -> "pe de fe".
        self.assertEqual(normalize("api.ornek.com"), "ey pi ay nokta ornek nokta kom")
        self.assertEqual(normalize("https://ornek.com/rapor.pdf"),
                         "ornek nokta kom bölü rapor nokta pe de fe")

    def test_uzanti_okunusu(self):
        # "com" Türkçe harflerle okunuyordu (model "c"yi "dʒ" söylüyor, 17.11.2026): yerleşik okunuşlar
        self.assertEqual(normalize("github.com"), "githab nokta kom")
        self.assertEqual(normalize("ornek.io ve ornek.ai"), "ornek nokta ay o ve ornek nokta ey ay")
        # ünlüsüz yol parçası harf harf ("tr" okunamıyordu)
        self.assertEqual(normalize("github.com/seslen-tr"), "githab nokta kom bölü seslen tire tere")

    def test_sayi_ve_kisaltma_sanilmaz(self):
        # Noktalı kısaltmalar ve büyük harfli uzantılar alan adı sayılmaz
        self.assertEqual(normalize("vb. şeyler"), "ve benzeri şeyler")
        self.assertEqual(normalize("ABC A.Ş. merkezi"), "abece anonim şirketi merkezi")
        self.assertEqual(normalize("Oraya gittim.De ki"), "Oraya gittim.De ki")


class Simgeler(unittest.TestCase):
    def test_islemler(self):
        self.assertEqual(normalize("2+2=4"), "iki artı iki eşittir dört")
        self.assertEqual(normalize("3 + 5 = 8"), "üç artı beş eşittir sekiz")

    def test_ve_isareti(self):
        self.assertEqual(normalize("Ar-Ge & Pazarlama"), "Ar Ge ve Pazarlama")   # sözcük içi tire duraklama değil (0.1.4)

    def test_derece(self):
        self.assertEqual(normalize("Hava 25°C, gece -3 °C."), "Hava yirmi beş derece, gece eksi üç derece.")
        self.assertEqual(normalize("Ateş 38,5°C'ye çıktı."), "Ateş otuz sekiz virgül beş dereceye çıktı.")
        self.assertEqual(normalize("45° açı"), "kırk beş derece açı")

    def test_arti_eksi(self):
        self.assertEqual(normalize("±0,5 mm"), "artı eksi sıfır virgül beş milimetre")

    def test_telefon_onekindeki_arti_degismez(self):
        self.assertTrue(normalize("+90 hattı").startswith("+"))


class Iyilestirmeler(unittest.TestCase):
    """Kaynaktaki küçük hataların düzeltmeleri."""

    def test_ondalikta_bastaki_sifir(self):
        # Kaynakta 3,05 "üç virgül beş" okunuyordu, yani 3,5.
        self.assertEqual(ondalik_oku(3, "05"), "üç virgül sıfır beş")
        self.assertEqual(normalize("3,05 metre"), "üç virgül sıfır beş metre")
        self.assertEqual(ondalik_oku(3, "50"), "üç virgül elli")      # 0.1.11'e dek "üç virgül beş"

    def test_milyonluk_olcek_unlu_uyumu(self):
        self.assertEqual(normalize("1:1.000.000 ölçek"), "bir milyonda bir ölçek")

    def test_eksi_koordinat(self):
        self.assertEqual(normalize("-12.3456, 45.6789"),
                         "enlem eksi on iki virgül üç dört beş altı, boylam kırk beş virgül altı yedi sekiz dokuz")

    def test_utm_dilim_tekrari(self):
        self.assertEqual(normalize("UTM 35 dilimi"), "u te me otuz beşinci dilimi")
        self.assertEqual(normalize("UTM 35N"), "u te me otuz beşinci dilim kuzey")

    def test_cok_buyuk_sayi(self):
        self.assertEqual(sayi_oku(10 ** 18), "bir kentilyon")
        self.assertEqual(sayi_oku(10 ** 24), "bir " + " ".join(["sıfır"] * 24))


class KomutSatiri(unittest.TestCase):
    def test_modul_olarak_calisir(self):
        kok = Path(__file__).resolve().parent.parent
        sonuc = subprocess.run(
            [sys.executable, "-m", "turkce_normalize", "Toplantı 14:30'da."],
            cwd=kok, capture_output=True, encoding="utf-8",
            env=dict(os.environ, PYTHONUTF8="1"),
        )
        self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
        self.assertEqual(sonuc.stdout.strip(), "Toplantı on dört otuzda.")


if __name__ == "__main__":
    unittest.main()


class Eklenenler(unittest.TestCase):
    """03.10: K "ka", ekli kesir, noktalı ondalık/saat, sürüm, 24/7, skor, ISO ve tireli tarih."""

    def test_k_harfi(self):
        self.assertEqual(normalize("PKK ve TDK"), "pekaka ve tedeka")

    def test_ekli_kesir(self):
        self.assertEqual(normalize("Pastanın 1/2'si, 1/4'ü ve 3/4'ü kaldı."),
                         "Pastanın yarısı, çeyreği ve dörtte üçü kaldı.")
        self.assertEqual(normalize("1/2'sini aldım"), "yarısını aldım")

    def test_noktali_ondalik_ve_saat(self):
        self.assertEqual(normalize("3.5 milyon"), "üç virgül beş milyon")
        self.assertEqual(normalize("3.500 lira"), "üç bin beş yüz lira")
        self.assertEqual(normalize("Saat 14.30'da"), "Saat on dört otuzda")
        self.assertEqual(normalize("pi 3.14"), "pi üç virgül on dört")

    def test_surum(self):
        self.assertEqual(normalize("1.2.3 sürümü"), "bir nokta iki nokta üç sürümü")
        self.assertEqual(normalize("1.250.000 kişi"), "bir milyon iki yüz elli bin kişi")

    def test_24_7_skor_tarih(self):
        self.assertEqual(normalize("24/7 açık"), "yirmi dört yedi açık")
        self.assertEqual(normalize("Maç 3-1 bitti."), "Maç üç bir bitti.")
        self.assertEqual(normalize("2026-10-03"), "üç ekim iki bin yirmi altı")
        self.assertEqual(normalize("03-10-2026"), "üç ekim iki bin yirmi altı")

    def test_yuzde_cumle_sonu(self):
        self.assertEqual(normalize("KDV %18."), "katma değer vergisi yüzde on sekiz.")
        self.assertEqual(normalize("%1.250 arttı"), "yüzde bin iki yüz elli arttı")

    def test_yuzde_noktali_ondalik(self):
        # Düz sayıdaki gibi: noktadan sonra 1-2 rakam ondalıktır ("%3.5" "yüzde üç.beş" okunuyordu)
        self.assertEqual(normalize("Faiz oranı %3.5 oldu."), "Faiz oranı yüzde üç virgül beş oldu.")
        self.assertEqual(normalize("%12.75 arttı"), "yüzde on iki virgül yetmiş beş arttı")
        self.assertEqual(normalize("%3.50"), "yüzde üç virgül elli")
        self.assertEqual(normalize("%0.5'lik"), "yüzde sıfır virgül beşlik")

    def test_yuzde_isareti_sonda(self):
        # İngilizce usulü "15%": işaret okunmadan kalıyordu ("on beş%")
        self.assertEqual(normalize("Prim 15% arttı."), "Prim yüzde on beş arttı.")
        self.assertEqual(normalize("Prim 15 % arttı."), "Prim yüzde on beş arttı.")
        self.assertEqual(normalize("2.5% faiz"), "yüzde iki virgül beş faiz")
        self.assertEqual(normalize("14%'ü"), "yüzde on dördü")
        self.assertEqual(normalize("10-20% indirim"), "yüzde on ile yirmi indirim")


class ParaEki(unittest.TestCase):
    """Ek "TL"ye göre yazılır (TL'den, TL'ye); okunuşta lira / kuruşa uymalı."""

    def test_lira(self):
        self.assertEqual(normalize("20 TL'ye"), "yirmi liraya")
        self.assertEqual(normalize("100 TL'yi"), "yüz lirayı")
        self.assertEqual(normalize("50 TL'lik"), "elli liralık")
        self.assertEqual(normalize("200 TL'nin"), "iki yüz liranın")
        self.assertEqual(normalize("5 ₺'den"), "beş liradan")

    def test_try(self):
        self.assertEqual(normalize("3.250,50 TRY"), "üç bin iki yüz elli lira elli kuruş")
        self.assertEqual(normalize("100 TRY'den"), "yüz liradan")
        self.assertEqual(normalize("USD/TRY kuru"), "dolar/lira kuru")
        self.assertEqual(normalize("Bakiyeniz 100. TRY olarak"), normalize("Bakiyeniz 100. TL olarak"))

    def test_uzun_ondalik(self):
        # ikiden çok ondalık kuruş değildir (kur, kWh fiyatı)
        self.assertEqual(normalize("42,8512 TRY'den"), "kırk iki virgül sekiz bin beş yüz on iki liradan")
        self.assertEqual(normalize("42.8512 TL"), "kırk iki virgül sekiz bin beş yüz on iki lira")
        self.assertEqual(normalize("0,0025 USD"), "sıfır virgül sıfır sıfır yirmi beş dolar")

    def test_kurus(self):
        self.assertEqual(normalize("10,50 TL'den"), "on lira elli kuruştan")
        self.assertEqual(normalize("5,25 TL'yi"), "beş lira yirmi beş kuruşu")
        self.assertEqual(normalize("1,50 TL'si"), "bir lira elli kuruşu")
        self.assertEqual(normalize("Fiyatı 3.499,90 TL'den 2.750 TL'ye düştü."),
                         "Fiyatı üç bin dört yüz doksan dokuz lira doksan kuruştan iki bin yedi yüz elli liraya düştü.")

    def test_noktali_kurus(self):
        # noktadan sonra 1-2 rakam kuruştur; binlik ayırıcı sanılınca tutar yüz katına çıkıyordu
        self.assertEqual(normalize("Toplam borcunuz 2450.75 TL."),
                         "Toplam borcunuz iki bin dört yüz elli lira yetmiş beş kuruş.")
        self.assertEqual(normalize("12.50₺'den"), "on iki lira elli kuruştan")
        self.assertEqual(normalize("1.250 TL"), "bin iki yüz elli lira")  # üç rakam binliktir

    def test_tek_haneli_kurus(self):
        self.assertEqual(normalize("1,5 TL"), "bir lira elli kuruş")
        self.assertEqual(normalize("1.5 TL"), "bir lira elli kuruş")
        self.assertEqual(normalize("1,05 TL"), "bir lira beş kuruş")

    def test_kurus_sinirlari(self):
        self.assertEqual(normalize("0.99 TL"), "doksan dokuz kuruş")  # tam kısım sıfırsa lira söylenmez
        self.assertEqual(normalize("0,50 TL'ye"), "elli kuruşa")
        self.assertEqual(normalize("0 TL"), "sıfır lira")
        self.assertEqual(normalize("99.9 TL"), "doksan dokuz lira doksan kuruş")
        self.assertEqual(normalize("1.250,5 TL"), "bin iki yüz elli lira elli kuruş")
        # üç rakamlı gruplar binlik kalır
        self.assertEqual(normalize("1.250 TL"), "bin iki yüz elli lira")
        self.assertEqual(normalize("12.500 TL"), "on iki bin beş yüz lira")
        self.assertEqual(normalize("1.000.000 TL"), "bir milyon lira")

    def test_doviz(self):
        # simge ardında ya da önünde; alt birim sent / peni; avro TDK yazımı
        self.assertEqual(normalize("100 $"), "yüz dolar")
        self.assertEqual(normalize("$100'den"), "yüz dolardan")
        self.assertEqual(normalize("25 € ödedi"), "yirmi beş avro ödedi")
        self.assertEqual(normalize("1.250,50 EUR'dan"), "bin iki yüz elli avro elli sentten")
        self.assertEqual(normalize("10,5 GBP'den"), "on sterlin elli peniden")
        self.assertEqual(normalize("10 £"), "on sterlin")
        self.assertEqual(normalize("2450.75 $"), "iki bin dört yüz elli dolar yetmiş beş sent")
        self.assertEqual(normalize("$2,450.75"), "iki bin dört yüz elli dolar yetmiş beş sent")  # İngilizce yazım
        self.assertEqual(normalize("€1.250,50"), "bin iki yüz elli avro elli sent")
        self.assertEqual(normalize("0.99 €"), "doksan dokuz sent")
        self.assertEqual(normalize("$5, $10 ve $20."), "beş dolar, on dolar ve yirmi dolar.")
        self.assertEqual(normalize("1,5 milyon $"), "bir virgül beş milyon dolar")
        self.assertEqual(normalize("EUR/USD paritesi"), "avro/dolar paritesi")

    def test_doviz_eki(self):
        # önde simgede ek sayıya göre yazılır ("25'e"); okunuşta birime uydurulur
        self.assertEqual(normalize("€25'e"), "yirmi beş avroya")
        self.assertEqual(normalize("€25'in"), "yirmi beş avronun")
        self.assertEqual(normalize("$5'te"), "beş dolarda")
        self.assertEqual(normalize("$2'ye"), "iki dolara")
        self.assertEqual(normalize("5 €'ya"), "beş avroya")

    def test_onde_simge_ve_olcek(self):
        # birim ölçekten sonra söylenir, virgül ondalıktır (issue #3: "on lira yetmiş kuruş milyon")
        self.assertEqual(normalize("₺10,7 milyon maliyetle"), "on virgül yedi milyon lira maliyetle")
        self.assertEqual(normalize("₺5 milyar"), "beş milyar lira")
        self.assertEqual(normalize("yılda ₺500 milyon tasarruf"), "yılda beş yüz milyon lira tasarruf")
        self.assertEqual(normalize("₺1.250 milyon"), "bin iki yüz elli milyon lira")
        self.assertEqual(normalize("₺3 milyar 750 milyon"), "üç milyar yedi yüz elli milyon lira")
        self.assertEqual(normalize("$1,5 milyar"), "bir virgül beş milyar dolar")
        self.assertEqual(normalize("$1.5 milyar"), "bir virgül beş milyar dolar")
        self.assertEqual(normalize("₺10 bin"), "on bin lira")
        self.assertEqual(normalize("₺5 MİLYON"), "beş MİLYON lira")
        # ek ölçeğe yazılır, okunuşta birime geçer
        self.assertEqual(normalize("₺5 milyarlık"), "beş milyar liralık")
        self.assertEqual(normalize("€2 milyon'a"), "iki milyon avroya")
        self.assertEqual(normalize("₺5 milyon'dan"), "beş milyon liradan")
        # ölçeksiz tutar eskisi gibi
        self.assertEqual(normalize("₺1.250,50"), "bin iki yüz elli lira elli kuruş")

    def test_zaten_uyumlu(self):
        self.assertEqual(normalize("3.500 lira'dan"), "üç bin beş yüz liradan")


class YabanciAdlar(unittest.TestCase):
    def test_kisi(self):
        self.assertEqual(normalize("Michael Jackson'ın şarkıları"), "Maykıl Ceksının şarkıları")
        self.assertEqual(normalize("Johannes, Sophie ve Kenji"), "Yohannes, Sofi ve Kenci")

    def test_yer_ve_marka(self):
        self.assertEqual(normalize("New York'tan döndü."), "Nevyorktan döndü.")
        self.assertEqual(normalize("Steve Jobs iPhone'u tanıttı."), "Stiv Cobs Ayfonu tanıttı.")

    def test_turkce_ad_dokunulmaz(self):
        self.assertEqual(normalize("Can ve Mark geldi."), "Can ve Mark geldi.")
        self.assertEqual(normalize("Billur"), "Billur")       # "bill" sözcük içinde değişmez


class SaatVeSifir(unittest.TestCase):
    """17.11.2026 (Turkish TTS Arena cümleleri): "saat" sözcüğü olmadan noktalı saat ondalık, kodun baştaki sıfırı
    düşüyordu; g / mg / ml birim okunmuyordu."""

    def test_noktali_saat_ekli_ve_sifirli(self):
        self.assertEqual(normalize("İlk otobüs 06.45'te kalkar."), "İlk otobüs altı kırk beşte kalkar.")
        self.assertEqual(normalize("En geç 13.45'te gel."), "En geç on üç kırk beşte gel.")
        self.assertEqual(normalize("12.30'da buluşalım."), "on iki otuzda buluşalım.")
        self.assertEqual(normalize("10.00'a kadar açık."), "ona kadar açık.")
        self.assertEqual(normalize("06.45"), "altı kırk beş")

    def test_ondalik_ve_surum_saat_sanilmaz(self):
        self.assertEqual(normalize("3.14 sayısı"), "üç virgül on dört sayısı")
        self.assertEqual(normalize("1.25'e indi."), "bir virgül yirmi beşe indi.")
        self.assertEqual(normalize("Sürüm 2.75 çıktı."), "Sürüm iki nokta yetmiş beş çıktı.")

    def test_bastaki_sifir(self):
        self.assertEqual(normalize("TR-042 kodu"), "tere sıfır kırk iki kodu")
        self.assertEqual(normalize("Kod 007"), "Kod sıfır sıfır yedi")
        self.assertEqual(normalize("0 hata"), "sıfır hata")
        self.assertEqual(normalize("1.275 TL"), "bin iki yüz yetmiş beş lira")
        self.assertEqual(normalize("15/03 tarihinde"), "on beş/üç tarihinde")

    def test_dort_yumusar(self):
        # sayı adlarından yalnız "dört" ünlüyle başlayan ekte yumuşar (önceden "dörte", "dörtü")
        self.assertEqual(normalize("4'e"), "dörde")
        self.assertEqual(normalize("%14'ü"), "yüzde on dördü")
        self.assertEqual(normalize("3.14'e"), "üç virgül on dörde")
        self.assertEqual(normalize("104'ü"), "yüz dördü")
        self.assertEqual(normalize("4'te"), "dörtte")
        self.assertEqual(normalize("40'a"), "kırka")
        self.assertEqual(normalize("3'e"), "üçe")

    def test_ekli_ve_yalin_roma(self):
        # önceden olduğu gibi kalıyordu ("IVe", "XIVün"); bölüm sözcüğünden sonra asıl, özel addan sonra sıra sayısı
        self.assertEqual(normalize("IV'e kadar"), "dörde kadar")
        self.assertEqual(normalize("Bölüm III'te"), "Bölüm üçte")
        self.assertEqual(normalize("Faz II'ye geçtik."), "Faz ikiye geçtik.")
        self.assertEqual(normalize("Tip II diyabet"), "Tip iki diyabet")
        self.assertEqual(normalize("Louis XIV'ün sarayı"), "Lui on dördüncünün sarayı")
        self.assertEqual(normalize("Murat IV'ü"), "Murat dördüncüyü")
        self.assertEqual(normalize("Henri IV geldi."), "Henri dördüncü geldi.")
        # dokunulmaz: tek harf bağlamsız, kara liste, noktalı baş harf
        self.assertEqual(normalize("X'e oy"), "Xe oy")
        self.assertEqual(normalize("CV'ni gönder"), "ceveni gönder")
        self.assertEqual(normalize("Mehmet V. Delibaş"), "Mehmet V. Delibaş")

    def test_milattan_once_sonra(self):
        # 20.11.2026: "M.Ö." yazıldığı gibi kalıyor, "MÖ" harf harf "meö" okunuyordu
        self.assertEqual(normalize("Troya M.Ö. 1200 yılında yandı."), "Troya milattan önce bin iki yüz yılında yandı.")
        self.assertEqual(normalize("Roma M.S. 476’da çöktü."), "Roma milattan sonra dört yüz yetmiş altıda çöktü.")
        self.assertEqual(normalize("MÖ 3000’de yazı bulundu."), "milattan önce üç binde yazı bulundu.")
        self.assertEqual(normalize("MS hastalığı"), "mese hastalığı")              # tek başına "MS" açılmaz

    def test_gram_birimleri(self):
        self.assertEqual(normalize("250 g un"), "iki yüz elli gram un")
        self.assertEqual(normalize("5 mg"), "beş miligram")
        self.assertEqual(normalize("200 ml"), "iki yüz mililitre")

    def test_numara_rakam_rakam(self):
        # 07.12.2026 tr-tts-norm-bench: uzun numara büyük sayı okunuyordu ("yirmi milyon iki yüz…")
        self.assertEqual(normalize("Başvuru numaranız 20261114."),
                         "Başvuru numaranız iki sıfır iki altı bir bir bir dört.")
        self.assertEqual(normalize("Müşteri numaranız 004512."), "Müşteri numaranız sıfır sıfır dört beş bir iki.")
        self.assertEqual(normalize("Kargo takip numaranız 7340 1129 58."),
                         "Kargo takip numaranız yedi üç dört sıfır, bir bir iki dokuz, beş sekiz.")
        self.assertEqual(normalize("Poliçe numaranız 2024-118734."),
                         "Poliçe numaranız iki sıfır iki dört, bir bir sekiz yedi üç dört.")
        # kısa sayılar ve numara sözcüğünden uzak sayılar değişmez
        self.assertEqual(normalize("Kapı numarası 12"), "Kapı numarası on iki")
        self.assertEqual(normalize("numarası 2024 yılında verildi"), "numarası iki bin yirmi dört yılında verildi")

    def test_yuzde_noktali_ve_sonda(self):
        # 07.12.2026: "%3.5" → "yüzde üç.beş", "15%" → "on beş%" okunuyordu
        self.assertEqual(normalize("Faiz oranı %3.5 olarak güncellendi."), "Faiz oranı yüzde üç virgül beş olarak güncellendi.")
        self.assertEqual(normalize("%1.25 faiz"), "yüzde bir virgül yirmi beş faiz")
        self.assertEqual(normalize("%1.250 arttı"), "yüzde bin iki yüz elli arttı")
        self.assertEqual(normalize("KDV %18."), "katma değer vergisi yüzde on sekiz.")
        self.assertEqual(normalize("Prim tutarınız 15% arttı."), "Prim tutarınız yüzde on beş arttı.")
        self.assertEqual(normalize("50%'si bitti"), "yüzde ellisi bitti")

    def test_okunusu_yazili_kisaltmalar(self):
        # 08.12.2026: COVID "covıd", FIFA "fıfa", BIST "beısete", QR "küre" okunuyordu
        self.assertEqual(normalize("COVID'e yakalandı."), "kovide yakalandı.")
        self.assertEqual(normalize("FIFA ve UNICEF açıkladı."), "fifa ve yunisef açıkladı.")
        self.assertEqual(normalize("BIST 100 yükseldi."), "bist yüz yükseldi.")
        self.assertEqual(normalize("QR kodu okut."), "kü ar kodu okut.")
        self.assertEqual(normalize("CEO'yu VIP salonda gördüm."), "si i oyu vi ay pi salonda gördüm.")
        self.assertEqual(normalize("KAP'a bildirdi."), "kapa bildirdi.")
        # harf harf ve kelime gibi okunanlar değişmez; büyük harfli cümle kısaltma sayılmaz
        self.assertEqual(normalize("MEB ve NATO'ya göre"), "meebe ve natoya göre")
        self.assertEqual(normalize("HABER: POS CİHAZI ARIZALI"), "HABER: POS CİHAZI ARIZALI")
