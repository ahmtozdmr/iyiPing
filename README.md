# iyiPing

![iyiPing ekranı](ekran.png)

Excel'den yapıştırılan cihazları sürekli pingleyen, açık portlarına bakan küçük bir Windows
programı. Tek bir exe'dir; kurulum ve yönetici hakkı gerekmez.
[iyi](https://iyi.dev) 0.22.0 ile, Windows'un hazır arayüzü üzerine yazıldı.

## Kullanım

1. [Releases](https://github.com/ahmtozdmr/iyiPing/releases) sayfasındaki zip'i açıp `iyiPing.exe`'yi çalıştırın.
2. Excel'de hostname ve IP sütunlarını kopyalayıp programda Ctrl+V'ye basın.
3. Elle eklemek için üstteki alana `hostname`, `IP`, `hostname,IP` ya da `10.0.0.0/24` yazıp Enter'a basın.

- **Yapıştırma:** IP satırın neresinde olursa olsun alınır, kalan yazı ad olur: `10.0.0.1 – Kamera 1`,
  `Kamera 1 (10.0.0.1)`. Boş satırlar atlanır.
- **Subnet:** /20 ile /32 arası; bütün adresler listeye eklenir.
- **Renkler:** yeşil erişiliyor, turuncu olası sorunlu, kırmızı erişilemiyor, gri bekliyor.
- **Göster:** yalnız erişilenleri, erişilemeyenleri ya da olası sorunluları listeler. Olası sorunlu,
  yanıt veren ama son 20 pingde kaybı olan ya da açık bir portu kapanan cihazdır.
- **Portlar...:** kontrol edilecek portlar. Standart 20 port hazır gelir; `activemq: 61616` yazarak
  kendi portunuzu adıyla eklersiniz. Yanıt veren cihazların portlarına dakikada bir bakılır;
  sağ tıktaki "Portları şimdi kontrol et" beklemeden bakar.
- **Sütunlar:** sütun ekler, çıkarır. Başlığa basınca sıralar.
- **Kopyala (Ctrl+C):** seçili satırları, seçim yoksa görünenlerin hepsini Excel'e yapıştırılacak
  biçimde kopyalar. `00123` gibi adlar bozulmaz.
- **Dışa aktar...:** görünen listeyi `.xlsx` ya da `.csv` olarak kaydeder.
- **İçe aktar...:** bir Excel dosyasındaki (`.xlsx`, `.xlsm`) bütün IP adreslerini, hangi sütunda ve
  sayfada olurlarsa olsunlar listeye ekler. Sonra **Dışa aktar...** aynı dosyanın bir kopyasını verir:
  erişilen IP'lerin hücresi yeşil, olası sorunlularınki turuncu, erişilemeyenlerinki kırmızıdır, geri kalan her şey aynı kalır.
  Dosyayı pencereye sürükleyip bırakmak da olur.
  Birden çok IP sütunu varsa hangilerinin pingleneceğini sorar; gateway gibi adresi satırdan satıra
  tekrar eden sütunlar işaretsiz gelir. Listenizde zaten renk varsa, dışa aktarırken "satırlardaki eski
  renkleri silerek" seçeneği yalnız sonuçların rengini bırakır.
  Özgün dosyaya dokunulmaz. Birden çok IP'li hücre en kötüsünün rengini alır.
  Eski `.xls` ve parolalı dosyalar açılmaz.
- **Yeni sürüm:** program açılırken GitHub'daki son sürüme bakar, daha yenisi varsa sağ üstte bağlantısını
  gösterir. Kendiliğinden bir şey indirmez; internet yoksa sessizce geçer.
- Delete seçili satırları siler. Aynı cihaz ikinci kez eklenmez.

Port kontrolü bağlantı kurup hemen kapatır; büyük bir ağda güvenlik yazılımları bunu port taraması
sayabilir. İstemezseniz "Portları kontrol et" işaretini kaldırın.

Alt satır ilk turun durumunu gösterir: "Kontrol ediliyor: 340 / 4094 (%8)", her adres en az bir kez
denenince "Tamamlandı: 4094 / 4094". Sonra kontrol seçilen aralıkla sürer; "Sıfırla" baştan saydırır.

Bir ping 2 saniye, bir port 1 saniye içinde yanıt vermezse başarısız sayılır. Yalnız IPv4.
Saniyede en çok 1000 ping gönderilir; daha uzun listede aralık kendiliğinden uzar.
Sütun, port ve aralık seçimleri değişirse exe'nin yanındaki `iyiPing.ini`'ye yazılır; liste saklanmaz.

## Derleme (Linux)

`iyi` 0.22.0, `clang`, `lld`, `llvm` ve `mingw-w64-x86-64-dev` ile:

    ./build.sh iyiPing.exe --release -O s

Testler (export ve book testleri Python ve openpyxl ister):

    iyi run test/hosts_test.iyi
    iyi run test/ports_test.iyi
    iyi run test/config_test.iyi
    iyi run test/export_test.iyi | python3 test/check_export.py
    iyi build test/book_test.iyi -o book_test && python3 test/check_book.py ./book_test
    iyi run test/version_test.iyi

| Dosya | İçindeki |
| --- | --- |
| `main.iyi` | ana pencere |
| `port_list.iyi`, `column_list.iyi`, `small_window.iyi` | portlar ve sütun seçimi pencereleri |
| `win.iyi`, `system.iyi` | Windows çağrıları |
| `version.iyi`, `win/update.c` | yeni sürüm kontrolü |
| `device.iyi`, `column.iyi` | bir cihazın sayaçları ve tablodaki metinleri |
| `ping.iyi`, `ports.iyi` | pingler ve port kontrolü |
| `hosts.iyi` | yapıştırılan metni ve subnet'i okuma |
| `export.iyi` | Excel panosu, xlsx, csv |
| `book.iyi` | içe aktarılan Excel'i okuma ve boyama |
| `config.iyi` | `iyiPing.ini` |
| `modul/std/icmp.iyi` | ping'i gönderen ICMP modülü |

## Lisans

[MIT](LICENSE)
