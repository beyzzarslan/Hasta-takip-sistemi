# Hasta Takip ve Klinik Yönetim Sistemi

Hastanelerde yatan ve ayakta tedavi gören hastaların takibi, tetkik süreçlerinin yönetimi, hiyerarşik klinik organizasyonu, anlık vital bulgu izleme, klinik komutların geri alınması (Undo) ve harici tıbbi cihazların sisteme entegrasyonu için **Python 3** ile geliştirilmiş, **7 adet GoF Tasarım Kalıbı** içeren komut satırı (CLI) uygulamasıdır.

## Projenin Amacı

Gerçek hastane ortamlarında tetkik türleri, ek bakım hizmetleri, tıbbi cihaz formatları ve klinik kurallar sık değişir. Bu projenin amacı; tüm bu bileşenleri **Açık/Kapalı Prensibi (Open/Closed Principle)** doğrultusunda mevcut kodu bozmadan genişletilebilir, gevşek bağlı ve birim testlerle doğrulanabilir bir mimariyle tasarlamaktır.

Tüm kalıplar herhangi bir dış çerçeve (framework) kullanılmadan, Python'un yerleşik `abc` (`ABC`, `abstractmethod`) modülü ile saf Python olarak yazılmıştır.

---

## Kullanılan Tasarım Kalıpları ve Seçilme Nedenleri

| Kalıp | Grup | Dosya | Sistemdeki Yeri ve Seçilme Nedeni |
| :--- | :--- | :--- | :--- |
| **Factory Method** | Yaratımsal | `tetkik_factory.py` | Kan tahlili, radyoloji ve poliklinik muayene kayıtlarının parametreleri, ön hazırlık kuralları ve ücretleri farklıdır. Her tetkik kendi fabrika sınıfıyla üretilir; hasta takip kodu somut tetkik sınıflarına bağımlı kalmaz. |
| **Composite** | Yapısal | `klinik_composite.py` | **Hastane → Bölüm → Oda → Yatak** hiyerarşisini temsil eder. Dolu/boş yatak sayısı, doluluk oranı ve toplam maliyet hem tek bir yatağa (`Yatak`) hem de üst birimlere (`BirimGrup`) aynı arayüzle (`KlinikBirim`) özyinelemeli olarak sorulabilir. |
| **Decorator** | Yapısal | `bakim_decorator.py` | Standart yatışın üzerine çalışma zamanında **Refakatçi, Özel Hemşire, Telemetrik EKG, Özel Diyet** gibi ek hizmetlerin dinamik olarak eklenmesini sağlar; kalıtımla kombinasyon patlamasını önler. |
| **Adapter** | Yapısal | `cihaz_adapter.py` | Farklı veri formatlarına ve metot imzalarına sahip harici tıbbi cihazları (`EskiMonitorCihazi`, `HariciBluetoothSensor`) sistemin beklediği `VitalSensor` arayüzüne uyarlayarak `VitalMonitor` ile sorunsuz çalışmasını sağlar. |
| **Observer** | Davranışsal | `vital_observer.py` | Hastanın nabız, tansiyon ve SpO2 değerleri kritik eşiği aştığında sorumlu doktor, servis hemşiresi ve acil çağrı birimine otomatik uyarı iletir; yeni bildirim kanalları gevşek bağlı eklenir. |
| **State** | Davranışsal | `hasta_state.py`, `hasta_context.py` | Hastanın **Kabul Edildi, Müşahedede, Yoğun Bakımda, Taburcu Edildi** durumları arasındaki tıbbi geçiş kurallarını (ör. yoğun bakımdan direkt taburcu engeli, taburcu hastaya tetkik engeli) ayrı durum sınıflarında yönetir. |
| **Command** | Davranışsal | `komut_command.py` | Tetkik istemi, ek bakım ekleme ve durum değiştirme gibi klinik işlemleri komut nesnelerine dönüştürür. `KlinikKomutYoneticisi` sayesinde yapılan işlemler **geri alınabilir (Undo)** ve tüm işlem geçmişi (log) tutulur. |

---

## Değişikliğe Uyum (Açık/Kapalı Prensibi - OCP)

`degisiklikler.py` modülü, mevcut sınıflara dokunmadan yalnızca yeni sınıflar eklenerek sistemin nasıl genişletilebildiğini gösterir:

| Olası Kapsam Değişikliği | Karşılayan Kalıp | Eklenen Sınıf(lar) |
| :--- | :--- | :--- |
| Yeni tetkik türü (MR) | Factory Method | `MrTetkik`, `MrFactory` |
| Yeni uyarı kanalı (Mobil Bildirim) | Observer | `MobilBildirim` |
| Yeni ek bakım hizmeti (Fizik Tedavi) | Decorator | `FizikTedavi` |
| 24 saat stabil kalınca otomatik taburcu | State | `StabilGozlem` |
| Yeni birim düzeni (İzole Yoğun Bakım) | Composite | `IzoleYogunBakim` |

---

## Proje Dosya Yapısı

```text
├── main.py                # Simülasyon ve etkileşimli komut satırı (CLI) menüsü
├── tetkik_factory.py      # Factory Method: Tetkik ve muayene oluşturucuları
├── klinik_composite.py    # Composite: Hastane -> Bölüm -> Oda -> Yatak hiyerarşisi
├── bakim_decorator.py     # Decorator: Dinamik ek bakım ve takip hizmetleri
├── vital_observer.py      # Observer: Vital bulgu monitörü ve alarm gözlemcileri
├── hasta_state.py         # State: Hasta yatış durumları ve tıbbi kurallar
├── hasta_context.py       # State Context: Hasta sınıfı
├── komut_command.py       # Command: Klinik işlem komutları, Undo ve işlem logları
├── cihaz_adapter.py       # Adapter: Harici tıbbi cihaz ve Bluetooth sensör uyarlayıcıları
├── degisiklikler.py       # OCP: Mevcut koda dokunmadan eklenen genişletme sınıfları
├── test_sistem.py         # Tüm kalıpları doğrulayan unittest birim testleri
└── .gitignore             # Python önbellek (__pycache__, *.pyc) dışlama kuralları
```

---

## Kurulum ve Çalıştırma

Proje harici bağımlılık gerektirmez; **Python 3.8+** yüklü herhangi bir ortamda doğrudan çalışır.

### 1. Uygulamayı Çalıştırma
```bash
python main.py
```
Uygulama önce 7 tasarım kalıbını ve değişikliğe uyum senaryolarını çalıştırır, ardından etkileşimli komut satırı menüsünü sunar.

### 2. Birim Testlerini Çalıştırma
```bash
python -m unittest test_sistem.py -v
```
Tüm kalıplar (Factory Method, Decorator, Composite, Observer, State, Command, Adapter) ve OCP uzantıları otomatik olarak doğrulanır.
