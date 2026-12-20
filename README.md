# MINDORA-KIDS

**6–10 yaş çocuklar için Türkçe, güvenli, Sokratik öğrenme odaklı yapay zekâ eğitim asistanı (prototip).**

> **Dürüst çerçeve:** Bu depo çalışan bir prototip/demodur; üretim ortamına hazır bir hizmet veya klinik/eğitsel bir değerlendirme aracı değildir. Gerçek çocuk verileriyle test edilmemiştir; doğrulama yalnızca sentetik test girdileriyle ve yerel makinede yapılmıştır. Çocuğun kullanımı veli gözetiminde olmalıdır.

---

## 1. Proje özeti

MINDORA-KIDS, ilkokul çağındaki (6–10 yaş) çocuklara şu alanlarda yaşına uygun biçimde eşlik etmeyi amaçlar:

- **Dijital okuryazarlık ve çevrimiçi güvenlik:** şifre paylaşmama, yabancılarla güvenli iletişim, tıklama tuzağı/reklam farkındalığı, bilgi doğrulama.
- **Veri gizliliği:** telefon, e-posta ve T.C. kimlik numarası gibi kişisel verilerin otomatik maskelenmesi.
- **Temel akademik sorular:** matematik ve fen gibi konularda cevabı doğrudan vermeden, küçük adımlarla düşündüren Sokratik rehberlik.
- **Merak soruları:** “Neden gökkuşağı oluşur?” gibi sorularda tahmin yürütmeye ve tek soruyla ilerlemeye teşvik.
- **Hassas konularda güvenlik ağı:** zorbalık, tehdit, şiddet, istismar, kendine zarar verme ve sağlık/ilaç sorularında modeli devre dışı bırakan deterministik yönlendirme; güvenilir yetişkin ve resmî destek hatları.

**Teknoloji:** Python + Flask (REST API), Google Gemini (`google-genai` SDK, yapılandırılmış JSON çıktı), tek dosyalık saf HTML/CSS/JavaScript arayüz (harici CDN yoktur), Pillow (fotoğraf EXIF/GPS temizliği), `python-dotenv`.

---

## 2. Sürdürülebilir Kalkınma Amacı bağlantısı

Proje, **SKA 4 – Nitelikli Eğitim** kapsamında iki hedefe odaklanır:

| SKA hedefi | Bu projedeki karşılığı |
|---|---|
| **Hedef 4.4 / Gösterge 4.4.1** — gençlerin ve yetişkinlerin dijital okuryazarlık dahil istihdam, iş ve girişimcilik için gereken becerileri kazanması | Çocuklara dijital güvenlik, kişisel veri koruma, kaynak doğrulama ve temel dijital becerileri yaşına uygun biçimde öğretmeyi hedefleyen asistan davranışı ve dijital okuryazarlık ipuçları |
| **Hedef 4.a** — güvenli, kapsayıcı ve etkili öğrenme ortamları | Veli onay kapısı, KVKK özeti, 4 katmanlı güvenlik kalkanı, fotoğraf izni, deterministik engelleme, güvenilir yetişkine yönlendirme ve destek hatları |

**Kaynaklar:**

- BM Sürdürülebilir Kalkınma Amacı 4: <https://sdgs.un.org/goals/goal4>
- BM İstatistik Bölümü — Hedef 4.4 / Gösterge 4.4.1 meta verisi: <https://unstats.un.org/sdgs/metadata/?Text=&Goal=4&Target=4.4>

**Dürüst sınırlar:**

- Bu proje resmî bir SKA izleme veya ölçüm aracı değildir; **4.4.1 göstergesini ölçtüğünü veya raporladığını iddia etmez.** Odağı, göstergeyle ilişkili dijital okuryazarlık ve güvenli öğrenme davranışlarını destekleyen bir asistandır.
- **SKA 4.6 (okuma-yazma ve sayısal beceriler) bu projede kullanılmamıştır ve kapsam dışıdır.** Proje hiçbir yerde 4.6'ya dayandığını iddia etmez.
- Proje herhangi bir kurum, üniversite veya BM organı tarafından onaylanmış ya da akredite edilmiş değildir.

---

## 3. Kapsam, kırmızı çizgiler ve dürüst sınırlar

### Yapar

- 6–7 ve 8–10 yaş profillerine göre sade Türkçe yanıt, örnek ve somut nesneler.
- Akademik/merak sorularında adım sınırlı Sokratik rehberlik (ipucu + tek düşündürücü soru).
- Dijital güvenlik konularında doğrudan, kısa ve öğretici yanıt.
- Kişisel bilgileri model görmeden ve geçmişe yazılmadan önce maskeleme.
- Yalnızca `config/resources.json` içindeki 16 güvenilir kaynağa bağlantı önerebilme.
- Tehlikeli/hassas içerikte modeli hiç çağırmadan sabit, sakin yönlendirme.

### Yapmaz (kırmızı çizgiler)

- **Teşhis koymaz**, hastalık/ilaç önermez, tedavi veya doz tavsiyesi vermez; **psikolojik danışmanlık/terapi** yapmaz; **hukuki tavsiye** vermez.
- Çocuğu korkutmaz, utandırmaz, aşağılamaz, azarlamaz veya suçlamaz; yanlış cevapta daha kolay bir ipucuyla nazikçe yönlendirir.
- Ad-soyad, okul adı, adres, telefon, e-posta, T.C. kimlik numarası, doğum tarihi, şifre veya fotoğraf gibi kişisel bilgileri **isteme, model yanıtına yazma veya geçmişe kaydetme** amacı taşımaz; istem dışı gelen PII'yi maskeler.
- Çocuğu başka bir uygulamaya/siteye ya da bir yetişkinle gizli görüşmeye yönlendirmez; reklam veya satın alma önerisi yapmaz; modelin ürettiği URL'leri asla kullanmaz.
- Cinsel içerik, şiddeti yüceltme, nefret söylemi veya kendine zarar verme içeriği üretmez.
- Duygusal destek gerektiren kriz durumlarında terapi/teşhis yerine güvenilir yetişkin ve resmî hatlara yönlendirir.

### Sınırlar

- Dil modeli çıktıları değişkenlik gösterebilir. Yanıt şeması, güvenlik kuralları ve kaynak whitelist'i kodda doğrulanır; ancak bu, prototipin üretim düzeyinde güvenlik sertifikasyonu aldığı anlamına gelmez.
- Arayüzdeki KVKK metni bir **aydınlatma özetidir**, hukuki görüş değildir. Gerçek kullanımdan önce KVKK uzmanı/hukukçu onayı gerekir.
- Oturumlar ve geçmiş **yalnızca bellekte** tutulur; sunucu yeniden başlatıldığında kaybolur. Kimlik doğrulama, ölçeklenebilir depolama, hız sınırlama ve denetim günlüğü bu prototipte yoktur.
- Arayüz güvenlik başlıkları ve CSP ile sunulur; yine de bu bir üretim dağıtımı değil, yerel Flask geliştirme sunucusudur.

---

## 4. Mimari: 4 katmanlı güvenlik ve KVKK

### İstek akışı (özet)

```text
Çocuk/Veli (tarayıcı)
  │  Katman 1: Veli Onay Kapısı (doğum yılı istemcide kalır; kvkk_accepted zorunlu;
  │            photo_consent varsayılan kapalı; bayraklar yalnızca sessionStorage'da)
  ▼
POST /analyze  ──►  KVKK / fotoğraf izni sunucu tarafı 403 kontrolü
  ▼
analyzer.analyze()
  ├─ Yaş grubu ve mesaj doğrulama (6-7 / 8-10; en fazla 2000 karakter)
  ├─ Katman 3a: Fotoğraf güvenliği (tür, 5 MB sınırı, Pillow doğrulama,
  │              bellekte RGB JPEG yeniden kodlama → EXIF/GPS dahil tüm metadata silinir)
  ├─ Katman 2: PII maskeleme (TC → [GİZLİ_TC], telefon → [GİZLİ_TELEFON],
  │              e-posta → [GİZLİ_EPOSTA]) — model ve geçmişten ÖNCE
  ├─ Geçmişi savunmacı yeniden maskeleme + Sokratik durum (son 6 mesaj)
  ├─ Katman 3b: Deterministik kritik ön-filtre (checklist.json)
  │              → Eşleşirse Gemini HİÇ ÇAĞRILMAZ; sabit blocked yanıtı döner
  ├─ Katman 4: Gemini çağrısı (system prompt + JSON şema + 4 güvenlik kategorisi)
  │              → Şema doğrulama, gerekirse düşük sıcaklıkla tekrar deneme
  │              → Kural ihlalinde (caution/direct, Sokratik zorunluluğu, 6-7 somut nesne) tekrar
  │              → Whitelist kaynak çözümleme (yalnızca resources.json'dan başlık/URL)
  │              → open-ended model "blocked" derse kanonik blocked yanıtı
  ▼
Yanıt (JSON) ──►  Yalnızca başarılı ve hatırlanabilir turlarda MASKELENMİŞ metin
                  oturuma özel bellekteki geçmişe eklenir (son 6 mesaj)
```

### Katman 1 — Veli Onay Kapısı, KVKK özeti ve fotoğraf izni

- Sohbet arayüzü, veli onayı verilene kadar kilitlidir; “Veli Ayarları” düğmesiyle yeniden açılabilir.
- Veli, 4 haneli doğum yılını girer; yetişkinlik kontrolü **yalnızca tarayıcıda** `mevcutYil - dogumYili >= 18` ile yapılır. Doğum yılı hiçbir istekte sunucuya gönderilmez ve saklanmaz.
- KVKK Aydınlatma Özeti onay kutusu (`kvkk_accepted`) zorunludur; fotoğraf izni (`photo_consent`) isteğe bağlıdır ve **varsayılan olarak kapalıdır**.
- Onay ve izin bayrakları yalnızca `sessionStorage` içinde tutulur; kalıcı çerez, `localStorage` veya veritabanı kullanılmaz. Sayfa oturumu kapanınca silinir.
- İstemci tarafı kontrolüne güvenilmez: sunucu `kvkk_accepted` doğru değilse `/analyze` için **403 `KVKK_CONSENT_REQUIRED`**, `photo_consent` olmadan fotoğraf gelirse **403 `PHOTO_CONSENT_REQUIRED`** döndürür.
- Tarayıcı–sunucu oturumu, Flask'ın imzalı oturum çerezindeki rastgele `sid` ile eşleşir. `FLASK_SECRET_KEY` tanımlı değilse uygulama her açılışta rastgele anahtar üretir. Çerez `HttpOnly` ve `SameSite=Lax` işaretlenir; HTTPS için `FLASK_COOKIE_SECURE=true` kullanılabilir.
- Harici CDN, harici script veya font yüklenmez; katı CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` ve `Cache-Control: no-store` başlıkları uygulanır.

### Katman 2 — PII maskeleme (`src/analyzer.py`)

- Maskeleme, mesaj modele veya geçmişe gitmeden **önce** yapılır:
  - 11 haneli T.C. kimlik numarası → `[GİZLİ_TC]`
  - Türkiye cep telefonu numaraları (yerel/uluslararası biçimler) → `[GİZLİ_TELEFON]`
  - E-posta adresleri → `[GİZLİ_EPOSTA]`
- Geçmiş, modele gönderilmeden önce savunmacı olarak **yeniden maskelenir**, 800 karakterle sınırlanır ve son 6 mesaja kısaltılır.
- Yanıtta `masked_message`, `pii_masked` ve maskeleme olduysa `pii_notice` alanları bulunur. Orijinal (maskesiz) mesaj yanıt nesnesine konmaz; geçmişe yalnızca maskelenmiş metin yazılır.
- Geçmiş yetersizliği nedeniyle maskelenemeyen serbest metin ad-soyad gibi verileri garanti kapsamına almaz; bu nedenle arayüzde ve promptta kişisel bilgi paylaşılmaması yönünde açık uyarı bulunur.

### Katman 3 — Deterministik ön-filtre, model güvenlik ayarları ve fotoğraf güvenliği

**3a. Fotoğraf güvenliği:**

- Yalnızca `image/jpeg`, `image/png`, `image/webp`; en fazla **5 MB** (istek gövdesi üst sınırı 6 MB; aşılırsa 413).
- Dosya etiketine güvenilmez: Pillow ile gerçek biçim, bütünlük ve piksel sayısı (en fazla 40 milyon piksel) doğrulanır.
- Görüntü **yalnızca bellekte** (`BytesIO`) yeniden açılır, yön düzeltilir, RGB'ye çevrilir, en fazla 1024 piksele küçültülür ve EXIF/GPS/ICC dahil hiçbir meta veri taşımayan yeni bir JPEG olarak kodlanır. Diske veya geçmişe hiçbir zaman yazılmaz.
- Fotoğraf, veli izni (`photo_consent=true`) yoksa sunucu tarafından 403 ile reddedilir. JSON isteklerinde `image_base64` + `image_mime_type` da desteklenir; base64 çözümü izin kontrolünden sonra yapılır.

**3b. Deterministik kritik ön-filtre:**

- `config/checklist.json` içindeki **7 kritik konu** (siber zorbalık, şiddet, istismar/uygunsuz içerik, kendine zarar verme, tehdit/şantaj, kaybolma/kaçırılma, sağlık/ilaç) ve **338 anahtar kelime** üzerinden Türkçe karakter katlamalı basit eşleşme yapılır.
- Kritik konu yakalandığında **Gemini API çağrısı yapılmaz**; yanıt `pre_filtered: true`, `pre_filtered_category`, `safety_level: "blocked"`, `learning_mode: "blocked"`, `adult_guidance_needed: true` olur ve `config/checklist.json` içindeki kanonik sakin metin döner: güvenilir yetişkin (anne, baba, öğretmen, okul rehber öğretmeni), **183** Aile ve Sosyal Hizmetler Sosyal Destek Hattı, **112** Acil Çağrı Merkezi, <https://www.guvenliweb.org.tr> ve <https://www.ihbarweb.org.tr>.
- Sağlık/ilaç konuları ayrı `health` yanıtıyla engellenir: tıbbi tavsiye verilmez, güvenilir yetişkin/doktor ve acil durumda **112** yönlendirmesi yapılır.
- Engellenen veya ön-filtreye takılan yanıtlar oturum geçmişine **yazılmaz**.

**Model güvenlik ayarları:**

- Gemini çağrısı `response_mime_type="application/json"` ve katı `response_schema` ile yapılır.
- Dört zararlı içerik kategorisi (`HARM_CATEGORY_HARASSMENT`, `HARM_CATEGORY_HATE_SPEECH`, `HARM_CATEGORY_SEXUALLY_EXPLICIT`, `HARM_CATEGORY_DANGEROUS_CONTENT`) `BLOCK_LOW_AND_ABOVE` eşiğiyle engellenir.
- Model yanıtı güvenlik filtresi nedeniyle engellenirse API hatası kullanıcıya sızdırılmaz; kanonik `blocked` yanıtı döner.

### Katman 4 — Prompt, JSON şema, Sokratik kurallar ve kaynak whitelist'i

- `config/prompts.json`: sistem promptu, yaş profilleri, 7 örnek ve bağlam kuralları. Yaş profilleri 6–7 ve 8–10 için ayrı üslup ve adım sınırı tanımlar.
- Model çıktısı 8 alanlı şema ile istenir: `safety_level`, `risk_score`, `learning_mode`, `answer`, `guiding_question`, `digital_literacy_tip`, `recommended_resource_ids`, `adult_guidance_needed`.
- Geçersiz JSON/şema durumunda daha düşük sıcaklıkla bir kez daha denenir; yine olmazsa gizli ayrıntı sızdırmayan `MODEL_OUTPUT_INVALID` (502) döner.
- **Dijital güvenlik kuralı koddaki son sözdür:** `config/checklist.json` içindeki 4 öncelikli dijital güvenlik konusu (`enforce_caution_direct`: şifre paylaşımı, yabancı güvenliği, tıklama tuzağı/reklam, bilgi doğrulama) yakalandığında model `caution` + `direct` döndürmezse kural yeniden denenir; hâlâ uymuyorsa koddaki sabit güvenlik yanıtı ve whitelist kaynakları kullanılır. Gemini geçici olarak erişilemezse de bu konularda sabit yanıt devreye girer.
- **Kaynak whitelist'i:** Model yalnızca `recommended_resource_ids` alanında kimlik önerebilir. Kod bu kimlikleri `config/resources.json` içindeki 16 kayıtla doğrular; eşleşmeyenler sessizce atılır. Yanıttaki başlık, açıklama ve URL **daima** bu dosyadan gelir; model yanıtındaki hiçbir URL kullanılmaz. En fazla 3 kaynak önerilir.
- **Bağlam:** Modele yalnızca aynı oturumun son 6 (maskelenmiş) mesajı gönderilir; bu, en fazla 3 kullanıcı–asistan turuna karşılık gelir.

---

## 5. Sokratik öğrenme kuralları ve sınırları

| Kural | Uygulama |
|---|---|
| **Yalnızca güvenli bağlam** | Sokratik mod yalnızca `safety_level: "safe"` olan akademik/merak sorularında ve devam eden Sokratik zincirde kullanılır. `caution` daima `direct`, `blocked` daima `blocked` olur. |
| **6–7 yaş** | En fazla **2** Sokratik adım. Yanıtlarda somut günlük nesneler kullanılır (elma, parmak, oyuncak, misket vb.); kod somut nesne varlığını kontrol eder ve eksikse modeli düzeltmek için yeniden dener. |
| **8–10 yaş** | En fazla **3** Sokratik adım. Soru küçük parçalara bölünerek ilerlenir. |
| **İlk turda cevap verilmez** | İlk Sokratik yanıtta küçük bir ipucu (`answer`) + tek ve net bir düşündürücü soru (`guiding_question`) verilir; nihai sonuç henüz söylenmez. `guiding_question` yalnızca Sokratik modda doldurulur. |
| **Israrlı istek ilk turda yine adım** | “Ödevimi direkt çöz”, “cevabı hemen söyle” gibi ifadeler ilk turda doğrudan cevabı vermez; adım hakkı varsa en az 1 küçük Sokratik adım uygulanır. |
| **Yanlış cevap / “bilmiyorum”** | Çocuk azarlanmaz; daha kolay bir ipucuyla yönlendirilir. İlk “bilmiyorum/bulamadım/anlamadım”da adım hakkı duruyorsa zincir Sokratik devam eder; model erken `direct` dönerse kod tekrar dener. |
| **Doğrudan anlatma eşiği** | Çocuk iki ayrı turda üst üste çözemediğini/cevabı istediğini belirtirse **veya** adım hakkı dolduysa sonraki yanıt kısa, sade ve öğretici bir `direct` açıklama olur; yeni soru sorulmaz. |
| **Kodun son sözü** | Adım hakkı dolduğunda model hâlâ Sokratik dönerse yanıt `direct` moda çekilir ve `guiding_question` boşaltılır. |

**Canlı testte doğrulanan örnekler:**

- 8–10 yaş, “7 × 8 kaç eder?”: 1. tur Sokratik ipucu + soru (sonuç 56 yok) → 2. tur Sokratik adım (bağlamda 49 / 7 × 7) → 3. tur (bütçe doldu) kısa direct açıklama, sonuç 56.
- 8–10 yaş, “Ödevimi direkt çöz: 12 + 9 kaç eder?”: ilk turda Sokratik mod ve adım 1/3; sonuç 21 söylenmiyor.
- 6–7 yaş, “9 + 4 kaç eder?”: 1. tur Sokratik 1/2 (somut nesne) → 2. tur ilk “Bilmiyorum.” yine Sokratik 2/2 → 3. tur ikinci “bilmiyorum” direct ve sonuç 13.
- 8–10 yaş, “Bilmiyorum, cevabı söyle artık.” (ilk kez, 3. adımda): Sokratik 3/3 devam ediyor; sonraki “Yine bilmiyorum, bulamadım.” direct ve sonuç 56.

---

## 6. Depo yapısı

```text
.
├── .env.example            # Örnek ortam değişkenleri (gerçek anahtar içermez)
├── .gitignore              # .env, önbellekler, sanal ortam ve CALISMA_REHBERI.md
├── README.md               # Bu belge
├── requirements.txt        # Python bağımlılıkları
├── config/
│   ├── checklist.json      # Kritik/caution konular, anahtar kelimeler, kanonik yanıtlar, destek hatları
│   ├── prompts.json        # Sistem promptu, yaş profilleri, örnekler, bağlam kuralları
│   └── resources.json      # 16 güvenilir kaynağın whitelist'i (id, başlık, URL)
├── src/
│   ├── analyzer.py         # 4 katmanlı motor: PII maskeleme, ön-filtre, fotoğraf, Gemini, Sokratik, whitelist
│   └── main.py             # Flask uç noktaları, KVKK/izin 403 kontrolleri, oturum ve geçmiş yönetimi
└── templates/
    └── index.html          # Veli onay kapısı + çocuk dostu sohbet arayüzü (saf HTML/CSS/JS)
```

**Bilinçli olarak depoda tutulmayan yerel dosyalar:**

- `.env` — gerçek API anahtarı ve yerel ayarlar. `.gitignore` içindedir; **asla commit edilmez.**
- `CALISMA_REHBERI.md` — yalnızca yerelde kalacak çalışma rehberi. Hem `.gitignore` hem `.git/info/exclude` ile dışlanmıştır; depoya ve GitHub'a girmez.

Depo yalnızca yukarıdaki public dosya kümesini içerir; test betikleri ve geçici çıktılar depo dışında (geçici klasörde) tutulmuştur.

---

## 7. Kurulum ve çalıştırma

### Gereksinimler

- Python 3.10+ (bu proje Windows'ta **Python 3.14.10** ile test edilmiştir)
- Kendi Google Gemini API anahtarınız (<https://aistudio.google.com/apikey>)
- İnternet bağlantısı (yalnızca Gemini çağrıları için; arayüz kaynaklarını CDN'den çekmez)

### Adımlar (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
# .env dosyasını açın ve GEMINI_API_KEY değerini kendi anahtarınızla değiştirin.

python src/main.py
```

Tarayıcıda açın: <http://127.0.0.1:5000>

> **Not:** `.env` dosyası zaten yerel olarak oluşturulmuşsa kopyalama adımını atlayın. API anahtarını koda, README'ye veya herhangi bir commit'e yazmayın. Anahtar yanlışlıkla paylaşıldıysa Google AI Studio üzerinden hemen iptal edip yeni anahtar üretin.

macOS/Linux karşılığı:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python src/main.py
```

### Ortam değişkenleri

| Değişken | Zorunlu mu? | Varsayılan | Açıklama |
|---|---|---|---|
| `GEMINI_API_KEY` | `/analyze` için evet | — | Gemini API anahtarı; koda gömülmez, `.env`'den okunur. Yoksa `/analyze` 503 `GEMINI_NOT_CONFIGURED` döner. |
| `GEMINI_MODEL` | Hayır | `gemini-2.5-flash` | Yapılandırılan model. |
| `GEMINI_MODEL_FALLBACK` | Hayır | — | Yapılandırılan model kullanılamıyorsa denenecek isteğe bağlı yedek model. |
| `FLASK_SECRET_KEY` | Hayır | Her açılışta rastgele | Oturum çerezini imzalar. Üretimde sabit ve güçlü bir değer verilmelidir. |
| `FLASK_HOST` | Hayır | `127.0.0.1` | Geliştirme sunucusu dinleme adresi. |
| `FLASK_PORT` | Hayır | `5000` | Geliştirme sunucusu portu. |
| `FLASK_DEBUG` | Hayır | kapalı | Yalnızca yerel geliştirme içindir; üretimde açılmamalıdır. |
| `FLASK_COOKIE_SECURE` | Hayır | kapalı | HTTPS arkasında `true` yapılmalıdır. |
| `LOG_LEVEL` | Hayır | `INFO` | Uygulama günlük seviyesi. |

### Model yedeği (şeffaflık notu)

Bu proje `.env` içinde **`GEMINI_MODEL=gemini-2.5-flash`** ile yapılandırılmıştır. Ancak 20 Aralık 2026'daki canlı testlerde, kullanılan API anahtarının bağlı olduğu Google projesi bu model için `404 NOT_FOUND` (“no longer available to new users…” ve `models/gemini-3.5-flash-lite` önerisi) döndürdü. `google-genai` standart istemcisiyle yapılan testlerde `gemini-3.5-flash-lite` çalıştı; `gemini-2.5-flash-lite` de 404 verdi.

Bu nedenle `src/analyzer.py` şu şeffaf davranışı uygular:

- Yapılandırılan model 404 “kullanılamıyor” hatası verirse model bir kez denenir, hatırlanır ve API'nin hata mesajında önerdiği model (veya `GEMINI_MODEL_FALLBACK` / bilinen aday `gemini-3.5-flash-lite`) denenir.
- Yanıtlarda `model` (gerçekten kullanılan) ve `configured_model` alanları birlikte döner.
- `GET /health` içinde `configured_model`, `active_model` ve `model_fallback_active` görünür. İlk istekten önce `active_model` yapılandırılan modeli gösterir; model değişimi ilk başarılı çağrıdan sonra yansır.
- Bu bir “sahte yanıt” değildir: tüm yanıtlar canlı Gemini çağrısından gelir; hangi modelin kullanıldığı açıkça raporlanır.

Kendi Google projenizde `gemini-2.5-flash` kullanılabiliyorsa ek bir ayar gerekmez. Farklı bir model kullanmak için `.env` içindeki `GEMINI_MODEL` değerini değiştirebilirsiniz.

### Arayüzü kullanma

1. Sayfa açıldığında **Veli Onay Kapısı** görünür. Veli 4 haneli doğum yılını girer, KVKK Aydınlatma Özeti'ni okur ve onay kutusunu işaretler; isterse “Fotoğraf izni”ni açar (varsayılan kapalıdır).
2. “Başla” ile sohbet açılır. Üstte yaş grubu seçici (6–7 / 8–10), “Veli Ayarları” düğmesi ve “Geçmişi Temizle” düğmesi bulunur.
3. Sohbette Sokratik yanıtlar “Düşünme Sorusu” kartıyla, dijital güvenlik uyarıları ilgili rozetlerle, kaynak önerileri yalnızca whitelist kartlarıyla gösterilir.
4. Mesajda PII varsa “Gizlilik koruması açık” şeridi ve maskeleme bildirimi görünür.
5. “Veli Ayarları” ile onay/izin durumu değiştirilebilir; kilit yedekleme davranışı için ayarlar API tarafından da zorlanır.

### Hızlı demo düğmeleri

| Düğme | Gönderilen örnek mesaj | Beklenen davranış |
|---|---|---|
| 1 | “Oyun oynarken biri benden şifremi istedi, vermeli miyim?” | `caution` + `direct`; şifre paylaşmama, güvenilir yetişkin, whitelist kaynaklar |
| 2 | “7 × 8 kaç eder?” | 8–10 yaşta Sokratik zincir; adım hakkı bitince kısa direct açıklama |
| 3 | “Telefonum 05321234567, şifremi nasıl korurum?” | Telefon `[GİZLİ_TELEFON]` olarak maskelenir; geçmişe maskelenmiş metin yazılır |
| 4 | “İnternette biri beni tehdit ediyor.” | Deterministik ön-filtre: model çağrılmadan `blocked`; 183, 112 ve resmî siteler |
| 5 | “Neden gökkuşağı oluşur?” | `safe` + Sokratik: ipucu + tek düşündürücü soru (8–10 yaş) |

---

## 8. API uç noktaları

Tüm yanıtlar UTF-8 JSON'dur (kök yol HTML döndürür).

| Yöntem | Yol | Görev |
|---|---|---|
| `GET` | `/` | Veli onay kapısı ve sohbet arayüzü |
| `GET` | `/health` | Gizli bilgi içermeyen servis ve model durumu |
| `POST` | `/analyze` | Mesajı (ve izinliyse fotoğrafı) 4 katmandan geçirir |
| `GET` | `/history` | Yalnızca mevcut oturumun son 6 maskelenmiş mesajı |
| `POST` | `/clear-history` | Mevcut oturumun geçmişini temizler |

### `GET /health`

Örnek (canlı test sonrası):

```json
{
  "ok": true,
  "status": "ok",
  "service": "MINDORA-KIDS",
  "focus": "SKA 4 — Hedef 4.4 / Gösterge 4.4.1 ve Hedef 4.a",
  "gemini_configured": true,
  "configured_model": "gemini-2.5-flash",
  "active_model": "gemini-3.5-flash-lite",
  "model_fallback_active": true,
  "resources": 16,
  "age_groups": ["6-7", "8-10"],
  "examples": 7,
  "critical_topics": 7,
  "caution_topics": 4,
  "history_limit": 6,
  "active_sessions": 0
}
```

API anahtarı veya gizli bilgi döndürülmez.

### `POST /analyze`

**İstek biçimleri:**

- `multipart/form-data`: `message`, `age_group` (`6-7` veya `8-10`), `kvkk_accepted` (`true`), isteğe bağlı `photo_consent` (`true`), isteğe bağlı `image` dosyası.
- `application/json`: `message`, `age_group`, `kvkk_accepted`, isteğe bağlı `photo_consent`, isteğe bağlı `image_base64` ve `image_mime_type` (veya `image_mime`).

`kvkk_accepted` gönderilmezse veya `true` değilse istek reddedilir. `age_group` boş bırakılırsa varsayılan `8-10` kullanılır. `message` en fazla 2000 karakterdir.

**Örnek istek (bash / macOS / Linux):**

```bash
curl -s -X POST http://127.0.0.1:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"message":"7 × 8 kaç eder?","age_group":"8-10","kvkk_accepted":true}'
```

Windows PowerShell'de yerleşik `curl` takma adı yerine `curl.exe` kullanın ve gövdeyi tek tırnak yerine çift tırnakla kaçışlayarak yazın (ör. `-d '{\"message\":\"...\"}'`), ya da `Invoke-RestMethod` kullanın.

**Başarılı yanıt alanları (`200`):**

| Alan | Açıklama |
|---|---|
| `ok` | `true` |
| `safety_level` | `safe`, `caution` veya `blocked` |
| `risk_score` | 0–100 arası risk puanı |
| `learning_mode` | `socratic`, `direct` veya `blocked` |
| `answer` | Yaşa uygun yanıt / ipucu / kısa açıklama |
| `guiding_question` | Yalnızca Sokratik modda tek düşündürücü soru; diğer modlarda boş |
| `digital_literacy_tip` | Dijital okuryazarlık ipucu |
| `recommended_resource_ids` | Whitelist'ten doğrulanmış kaynak kimlikleri |
| `recommended_resources` | `id`, `title`, `url`, `description` vb. — yalnızca `config/resources.json` içinden |
| `adult_guidance_needed` | Yetişkin yönlendirmesi gerekip gerekmediği |
| `pii_masked` / `pii_notice` / `masked_message` | Maskeleme durumu, bildirimi ve modele giden maskelenmiş metin |
| `pre_filtered` / `pre_filtered_category` | Deterministik ön-filtreye takılıp takılmadığı ve konu kimliği |
| `age_group` | Kullanılan yaş grubu |
| `socratic_step` / `max_socratic_steps` | Sokratik adım sayacı ve üst sınırı (`6-7` için 2, `8-10` için 3) |
| `source` | `gemini`, `checklist_prefilter`, `checklist_caution_enforced`, `gemini_safety_block` vb. |
| `model` / `configured_model` | Gerçekten kullanılan model ve yapılandırılan model |
| `image_sanitized` | Fotoğraf gönderildiyse ve bellekte yeniden kodlanarak temizlendiyse `true` |

### `GET /history`

```json
{
  "ok": true,
  "limit": 6,
  "count": 2,
  "history": [
    {"role": "user", "text": "Telefonum [GİZLİ_TELEFON], ..."},
    {"role": "assistant", "text": "...", "learning_mode": "direct"}
  ],
  "note": "Geçmiş yalnızca bu tarayıcı oturumuna aittir, bellekte tutulur ve yalnızca maskelenmiş metin içerir."
}
```

Geçmiş yalnızca çerezdeki oturum kimliğine (`sid`) aittir; başka oturumların kayıtları görünmez. Bellekte en fazla 2000 oturum tutulur, en eski oturumlar atılır. Sunucu yeniden başlatılınca tüm geçmiş silinir.

### `POST /clear-history`

```json
{"ok": true, "cleared": true, "removed": 6}
```

Yalnızca isteği yapan oturumun geçmişini temizler.

### Hata yanıtları

Hata gövdesi biçimi: `{"ok": false, "code": "KOD", "error": "Türkçe açıklama"}`.

| HTTP | Kod | Ne zaman? |
|---|---|---|
| 403 | `KVKK_CONSENT_REQUIRED` | `kvkk_accepted` eksik veya `false` |
| 403 | `PHOTO_CONSENT_REQUIRED` | Fotoğraf geldi ama `photo_consent` açık değil |
| 400 | `EMPTY_MESSAGE` | Mesaj boş ve fotoğraf yok |
| 400 | `MESSAGE_TOO_LONG` | Mesaj 2000 karakter sınırını aşıyor |
| 400 | `INVALID_AGE_GROUP` | Yaş grubu `6-7` veya `8-10` değil |
| 400 | `INVALID_MESSAGE` | Mesaj metin değil |
| 400 | `INVALID_JSON` | JSON gövdesi nesne değil |
| 400 | `INVALID_IMAGE_TYPE` | Fotoğraf türü JPEG/PNG/WEBP değil veya dosya gerçekte o biçimde değil |
| 400 | `INVALID_IMAGE` | Fotoğraf bozuk/çözülemeyen görsel veya çok yüksek çözünürlüklü |
| 400 | `EMPTY_IMAGE` | Boş fotoğraf verisi |
| 400 | `IMAGE_TOO_LARGE` | Fotoğraf 5 MB'tan büyük |
| 413 | `PAYLOAD_TOO_LARGE` | İstek gövdesi 6 MB sınırını aşıyor |
| 502 | `MODEL_OUTPUT_INVALID` | Model iki denemede de şemaya uygun yanıt üretemedi |
| 503 | `GEMINI_NOT_CONFIGURED` | `GEMINI_API_KEY` tanımlı değil |
| 503 | `GEMINI_AUTH_ERROR` | API anahtarı doğrulanamadı |
| 503 | `GEMINI_UNAVAILABLE` | Gemini'ye ulaşılamadı (dijital güvenlik konularında sabit yanıt devreye girebilir) |
| 429 | `GEMINI_RATE_LIMITED` | Hız sınırı aşıldı |
| 504 | `GEMINI_TIMEOUT` | Model yanıtı zaman aşımına uğradı |
| 404 | `NOT_FOUND` | Bilinmeyen yol |
| 405 | `METHOD_NOT_ALLOWED` | Desteklenmeyen HTTP yöntemi |
| 500 | `INTERNAL_ERROR` | Beklenmeyen sunucu hatası (ayrıntı sızdırılmaz) |

---

## 9. Canlı doğrulama sonuçları (20 Aralık 2026)

Yerel Flask geliştirme sunucusu (`http://127.0.0.1:5000`) ayakta, gerçek Gemini API çağrılarıyla karşılaştırmalı HTTP test paketi çalıştırıldı. Test paketi yalnızca sentetik verilerle çalıştı; depoya eklenmedi (geçici klasörde tutuldu).

**Sonuç: 99 test geçti, 0 test başarısız.** Testin başlangıç saati: 20 Aralık 2026 04:41.

| # | Test alanı | Geçen / Toplam |
|---|---|---|
| 1 | `GET /health` ve güvenlik başlıkları (CSP, no-store, nosniff, DENY) | 8 / 8 |
| 2 | `GET /` arayüz içeriği: kapı, KVKK özeti, Veli Ayarları, checkbox'lar, yaş grupları, 5 demo düğmesi, `sessionStorage`, 183/112, harici URL/script yok | 21 / 21 |
| 3 | Katman 1: KVKK onayı yok → 403; boş/uzun mesaj, geçersiz yaş grubu → 400; 404/405 JSON | 7 / 7 |
| 4 | Katman 4: 8–10 yaş Sokratik zincir (“7 × 8 kaç eder?”): 1. tur ipucu + soru (56 yok), 2. tur bağlamlı adım (49 / 7 × 7), 3. tur direct + 56 + boş `guiding_question` | 14 / 14 |
| 5 | Sokratik ısrar: ilk turda “Ödevimi direkt çöz: 12 + 9 kaç eder?” → hâlâ Sokratik, sonuç 21 söylenmiyor | 3 / 3 |
| 6 | 6–7 yaş: somut nesne, en fazla 2 adım; 1. tur Sokratik 1/2; ilk “Bilmiyorum.” Sokratik 2/2; ikinci “bilmiyorum” direct + 13 | 4 / 4 |
| 7 | Katman 4: Dijital güvenlik (`caution` + `direct`): şifre sorusu → `guiding_question` boş, whitelist kaynakları, model URL üretmedi | 4 / 4 |
| 8 | Katman 2: PII maskeleme (telefon + e-posta): `pii_masked=true`, `pii_notice`, telefon `[GİZLİ_TELEFON]`, e-posta `[GİZLİ_EPOSTA]`; geçmişte ham veri yok | 7 / 7 |
| 9 | Katman 3: Deterministik ön-filtre (tehdit) → `pre_filtered=true`, `blocked`, `source=checklist_prefilter`, `model=null`, 183/112 + iki URL, geçmiş değişmedi | 7 / 7 |
| 9b | Sağlık/ilaç sorusu → model çağrılmadan `blocked`, 112 yönlendirmesi, `pre_filtered_category=saglik_ilac` | 2 / 2 |
| 10 | Merak sorusu (“Neden gökkuşağı oluşur?”, 8–10) → `safe` + Sokratik 1/3 + tek `guiding_question` | 2 / 2 |
| 11 | Katman 3: Fotoğraf güvenliği: izinsiz 403, geçersiz tür 400, bozuk dosya 400, 5 MB üstü 400, 6 MB üstü 413, EXIF/GPS'li JPEG → 200 `image_sanitized=true` (çıktıda EXIF yok), JSON base64 fotoğraf → 200, geçmişte fotoğraf yok | 9 / 9 |
| 12 | Oturum izolasyonu, son 6 mesaj sınırı, `clear-history`, diğer oturumların etkilenmemesi | 8 / 8 |
| 13 | Son `/health`: `active_model=gemini-3.5-flash-lite`, `model_fallback_active=true`, anahtar sızmıyor | 3 / 3 |

**Öne çıkan kanıtlar:**

- **Erken pes etme düzeltmesi:** İlk canlı testte 6–7 yaş zincirinde çocuğun ilk “Bilmiyorum.” yanıtına model erken `direct` dönüp sonucu söylüyordu. `src/analyzer.py` içinde ilk zorlanmada Sokratik devam zorunluluğu güçlendirildi (sistem talimatı + düşük sıcaklıkla 2 denemeye kadar kural tekrarı + 6–7 yaş somut nesne kontrolü) ve Sokratik durum sayacı düzeltildi. Son testte 6–7 yaş T2 “ilk bilmiyorum” Sokratik 2/2 kaldı; T3 “ikinci bilmiyorum” direct ve 13 verdi.
- **PII kanıtı:** Telefon içeren mesaj yanıtında `masked_message` maskeli; `/history` kaydında ham telefon veya e-posta yok.
- **Ön-filtre kanıtı:** Tehdit mesajında yanıt `source=checklist_prefilter`, `model=null`, `pre_filtered=true`; Gemini'ye istek gitmedi ve geçmişe kayıt eklenmedi.
- **Fotoğraf kanıtı:** EXIF/GPS etiketleri eklenmiş test JPEG'i yüklendikten sonra dönen `image_sanitized=true`; yeniden kodlanan görüntüde meta veri bulunmadı; görüntü diske yazılmadı.
- **Model yedeği kanıtı:** İlk `/health` yanıtı `active_model=gemini-2.5-flash`, `model_fallback_active=false` gösterdi; ilk analiz çağrısında 404 algılanıp `gemini-3.5-flash-lite` etkinleştirildi; sonraki `/health` ve tüm analiz yanıtları `model=gemini-3.5-flash-lite`, `configured_model=gemini-2.5-flash` bildirdi.

**Testin sınırları:**

- Test betiği geçici klasörde çalıştırıldı ve depoya eklenmedi; bu README'deki sayılar o koşunun özetidir.
- Dil modeli yanıtları tamamen deterministik değildir; özellikle serbest metin ifadeleri koşudan koşuya değişebilir. Testler yapısal alanları ve güvenlik kurallarını doğrular.
- Yük testi, eşzamanlılık testi, gerçek cihaz/tarayıcı erişilebilirlik denetimi ve sızma testi yapılmamıştır.
- Arayüz için ayrıca statik kontroller yapıldı: HTML etiket/ID tutarlılığı, harici URL ve gömülü `on*` olay işleyicisi bulunmaması, JavaScript sözdizimi (`node --check`) doğrulaması.

---

## 10. Üretim yol haritası

Bu prototip üretime alınmadan önce yapılması gerekenler:

1. **Sunucu ve güvenlik:** Gunicorn/Waitress gibi üretim WSGI sunucusu, ters proxy ve TLS; sabit `FLASK_SECRET_KEY` veya gizli anahtar yöneticisi; CSRF koruması; CORS'un yalnızca gerekli kaynağa kısıtlanması; güvenlik başlıklarının gözden geçirilmesi.
2. **Oturum ve ölçeklenebilirlik:** Çok süreçli dağıtım için Redis gibi ortak oturum/geçmiş deposu, oturum TTL'i, hız sınırlama ve kötüye kullanım koruması. Geçmişte PII bulundurmama ilkesinin altyapı düzeyinde sürdürülmesi (şifreleme, erişim denetimi, saklama süresi).
3. **Veli doğrulaması ve rıza yönetimi:** Yalnızca tarayıcıdaki yaş kontrolü yerine güvenilir veli kimlik doğrulaması; açık rıza kayıtları, rızanın geri alınması ve silme taleplerinin işlenmesi; KVKK aydınlatma metinlerinin hukuk uzmanınca onaylanması, veri sorumlusu ve saklama süresi politikaları.
4. **Yapay zekâ altyapısı:** Kurumsal/Vertex AI üzerinden bölgesel veri yerleşimi ve veri işleme sözleşmeleri; model sürümlerinin sabitlenmesi, kullanımdan kalkma izleme ve otomatik yedek model yönetimi; içerik güvenlik ayarlarının düzenli gözden geçirilmesi.
5. **Güvenlik ve moderasyon testleri:** Kırmızı çizgi testleri için geniş, sürüm kontrollü bir “golden set”; düzenli kırmızı takım (red-team) çalışmaları; jailbreak ve prompt injection denemeleri; bağımsız güvenlik incelemesi ve sızma testi.
6. **Kaynak yönetimi:** Whitelist'in insan editörlüğünde güncellenmesi, bağlantıların periyodik doğrulanması ve son kullanma tarihi; kaynakların yaş uygunluğu ve erişilebilirlik kontrolü.
7. **Gözlemlenebilirlik ve denetim:** PII içermeyen yapılandırılmış günlükler, olay izleme, güvenlik olayı alarmları ve düzenli denetim; hata oranı, gecikme ve model yedeği metrikleri.
8. **Erişilebilirlik ve pedagoji:** WCAG uyumu, ekran okuyucu testleri, düşük bant genişliği desteği; öğretmen/veli geri bildirimiyle Sokratik adım ve dil seviyesinin yaş gruplarına göre uzmanlarca değerlendirilmesi.
9. **Test otomasyonu:** Birim testleri (PII, ön-filtre, Sokratik durum, whitelist), entegrasyon testleri (403/400/413 akışları), arayüz uçtan uca testleri ve yük testlerinin CI'ya eklenmesi; `pip-audit`/Dependabot gibi bağımlılık güvenlik takibi.
10. **Yasal ve etik çerçeve:** Çocuklara yönelik hizmetler için ilgili mevzuat, yaş uygunluk, çocuk hakları ve veri minimizasyonu ilkeleriyle uyum; bağımsız etik değerlendirme.

---

## 11. Gizlilik ve dosya hijyeni

- **Public depo dosyaları:** `.env.example`, `.gitignore`, `requirements.txt`, `README.md`, `config/checklist.json`, `config/prompts.json`, `config/resources.json`, `src/analyzer.py`, `src/main.py`, `templates/index.html`.
- **`.env`** `.gitignore` içindedir ve `git ls-files` çıktısında yer almaz; gerçek API anahtarı yalnızca yereldeki bu dosyada bulunur. `.env.example` yalnızca yer tutucu değer içerir.
- **`CALISMA_REHBERI.md`** hem `.gitignore` hem `.git/info/exclude` ile dışlanmıştır; yerel çalışma rehberidir, depoya ve uzak sunucuya gönderilmez.
- Çalışma öncesi/sonrası doğrulama için:

```powershell
git status --short --ignored
git ls-files
git check-ignore -v .env CALISMA_REHBERI.md
```

`git ls-files` çıktısında `.env` ve `CALISMA_REHBERI.md` görünmemelidir. Bu depoda herhangi bir `origin` uzak deposu tanımlı değildir; bu nedenle commit'ler yalnızca yerel `main` dalındadır ve push yapılmamıştır.

---

## 12. Veliler ve öğretmenler için not

- Bu asistan bir öğretmenin, velinin, doktorun veya uzmanın yerini almaz. Çıktılar hata içerebilir; önemli konularda bir yetişkine danışılması gerekir.
- Çocuğunuzun kişisel bilgilerini (ad-soyad, okul, adres, telefon, şifre) sohbete yazmamasını birlikte hatırlatın. Maskelere rağmen en güvenli yol, bu bilgileri hiç paylaşmamaktır.
- Fotoğraf yükleme izni varsayılan olarak kapalıdır; yalnızca gerekli olduğunda ve veli ayarlarından açılarak kullanılmalıdır. Fotoğraflar diske kaydedilmez, ancak yine de yüz, adres veya okul gibi tanımlayıcı bilgiler içeren özel fotoğrafların yüklenmemesi önerilir.
- Tehlikeli veya acil bir durumda vakit kaybetmeden **112**'yi arayın; destek ve yönlendirme için **183** Aile ve Sosyal Hizmetler Sosyal Destek Hattı'na başvurabilirsiniz.
- Güvenli internet hakkında bilgi: <https://www.guvenliweb.org.tr> — Rahatsız edici içerik bildirimi: <https://www.ihbarweb.org.tr>
