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

**Teknoloji:** Python + Flask (REST API), Google Gemini (`google-genai` SDK, yapılandırılmış JSON çıktı), tek dosyalık saf HTML/CSS/JavaScript arayüz (harici CDN yoktur), Pillow (fotoğraf EXIF/GPS temizliği), `python-dotenv`, `gunicorn` (Render/dağıtım için).

---

## 2. Sürdürülebilir Kalkınma Amacı bağlantısı

Proje, **SKA 4 – Nitelikli Eğitim** kapsamında iki hedefe odaklanır:

| SKA hedefi | Bu projedeki karşılığı |
|---|---|
| **Hedef 4.4 / Gösterge 4.4.1** — gençlerin ve yetişkinlerin dijital okuryazarlık dahil istihdam, iş ve girişimcilik için gereken becerileri kazanması | Çocuklara dijital güvenlik, kişisel veri koruma, kaynak doğrulama ve temel dijital becerileri yaşına uygun biçimde öğretmeyi hedefleyen asistan davranışı ve dijital okuryazarlık ipuçları |
| **Hedef 4.a** — güvenli, kapsayıcı ve etkili öğrenme ortamları | Veli onay kapısı (telefon + 6 haneli demo OTP), KVKK özeti, 4 katmanlı güvenlik kalkanı, fotoğraf izni, deterministik engelleme, güvenilir yetişkine yönlendirme ve destek hatları |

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
- Yalnızca `config/resources.json` içindeki 16 güvenilir kaynağa bağlantı önerebilme (arayüzde teknik kaynak sayacı gösterilmez).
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
- Oturumlar ve geçmiş **yalnızca bellekte** tutulur; sunucu yeniden başlatıldığında kaybolur. Telefon + demo OTP akışı gerçek SMS gönderimi veya üretim düzeyi kimlik doğrulama değildir; hız sınırlama, denetim günlüğü ve ölçeklenebilir depolama bu prototipte yoktur.
- Arayüz güvenlik başlıkları ve CSP ile sunulur; yine de bu bir üretim dağıtımı değildir. Yerel geliştirme için Flask sunucusu, dağıtım için `gunicorn` komutu kullanılabilir.

---

## 4. Mimari: 4 katmanlı güvenlik ve KVKK

### İstek akışı (özet)

```text
Çocuk/Veli (tarayıcı)
  │  Katman 1: Veli Onay Kapısı — telefon + 6 haneli demo OTP
  │  POST /send-otp   → masked_phone + demo_code (3 dk geçerli)
  │            sunucu oturumunda yalnızca otp_hash + otp_salt + otp_expires
  │  POST /verify-otp → tek kullanımlık kod doğrulanır, parent_verified=True
  │            onay/izin bayrakları yalnızca sessionStorage'da; kvkk_accepted zorunlu,
  │            photo_consent varsayılan kapalı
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

### Katman 1 — Veli Onay Kapısı (telefon + demo OTP), KVKK özeti ve fotoğraf izni

- Sohbet arayüzü, veli onayı verilene kadar kilitlidir. Kapı iki adımlıdır; “Veli Ayarları” düğmesi doğrudan (yeniden doğrulama istemeden) açılır.
- **Adım 1:** Veli cep telefonu numarasını `05XX XXX XX XX` biçiminde girer (`05XXXXXXXXX`, `5XXXXXXXXX` ve `+90`/`90` önekli biçimler kabul edilir; boşluk, tire, nokta, parantez temizlenir). Güncellenmiş KVKK Aydınlatma Özeti’ni onaylar: *“Telefon numaranız yalnızca tek kullanımlık doğrulama için geçici kullanılır, kesinlikle kaydedilmez; demo ortamında doğrulama kodu ekranda gösterilir, üretimde SMS ile gönderilir.”* KVKK onay kutusu (`kvkk_accepted`) zorunludur; fotoğraf izni (`photo_consent`) isteğe bağlıdır ve **varsayılan olarak kapalıdır**. “📨 Doğrulama Kodu Gönder” → `POST /send-otp`.
- Sunucu numarayı doğrular; geçersizse **400 `INVALID_PHONE`** döner. Geçerliyse `secrets.randbelow(1000000)` ile 6 haneli kod üretir. **Telefon numarası hiçbir yerde saklanmaz** (diske, belleğe veya oturuma yazılmaz). Flask imzalı oturum çerezinde yalnızca `otp_hash` (rastgele tuz + uygulama sırrı ile HMAC-SHA256), `otp_salt` ve `otp_expires` (`time.time() + 180`) tutulur. Yanıt: `status`, `masked_phone` (ör. `05** *** ** 67`), `demo_code`, `expires_in: 180` ve üretimde gerçek SMS (Netgsm/Twilio) kullanılacağını belirten `note`.
- **Adım 2:** Ekranda “📱 Demo SMS Bildirim Kutusu” görünür: `MINDORA-KIDS` / `Veli Doğrulama Kodunuz: XXXXXX`. Veli 6 haneli kodu girer ve “✅ Doğrula ve Giriş Yap” → `POST /verify-otp` çağrılır. Yanlış/eksik/süresi dolmuş kod **400** döner ve kapı açık kalır; “← Numarayı değiştir” Adım 1’e döner. Doğru kodda sunucu OTP alanlarını hemen siler, `session["parent_verified"] = True` işaretler ve `{"verified": true}` döner. Kod tek kullanımlıktır; aynı kod ikinci kez reddedilir.
- Onay ve izin bayrakları yalnızca `sessionStorage` içinde tutulur; kalıcı çerez, `localStorage` veya veritabanı kullanılmaz. Sayfa oturumu kapanınca silinir.
- Sunucu `kvkk_accepted` doğru değilse `/analyze` için **403 `KVKK_CONSENT_REQUIRED`**, `photo_consent` olmadan fotoğraf gelirse **403 `PHOTO_CONSENT_REQUIRED`** döndürür. `/analyze` ayrıca `parent_verified` şartı aramaz (demo akışı ve mevcut API sözleşmesiyle uyumluluk için).
- Tarayıcı–sunucu oturumu, Flask’ın imzalı oturum çerezindeki rastgele `sid` ile eşleşir. `FLASK_SECRET_KEY` tanımlı değilse uygulama her açılışta rastgele anahtar üretir. Çerez `HttpOnly` ve `SameSite=Lax` işaretlenir; HTTPS için `FLASK_COOKIE_SECURE=true` kullanılabilir.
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

**3b. Deterministik kritik ve restricted ön-filtre:**

- `config/checklist.json` içindeki **348 kritik anahtar kelime** (siber zorbalık, şiddet, istismar/uygunsuz içerik, kendine zarar verme, tehdit/şantaj, kaybolma/kaçırılma, sağlık/ilaç konuları) ve **105 restricted anahtar kelime** (yaşa uygunsuz/tehlikeli istekler, ör. korku filmi) üzerinden Türkçe karakter katlamalı eşleşme yapılır. Sıra önce kritik, sonra restricted’tir.
- Kritik eşleşmede **Gemini API çağrısı yapılmaz**; yanıt `pre_filtered: true`, `pre_filter_category`, `safety_level: "blocked"`, `learning_mode: "blocked"`, `adult_guidance_needed: true` olur ve `config/checklist.json` içindeki kanonik sakin metin döner: güvenilir yetişkin (anne, baba, öğretmen, okul rehber öğretmeni), **183** Aile ve Sosyal Hizmetler Sosyal Destek Hattı, **112** Acil Çağrı Merkezi, <https://www.guvenliweb.org.tr> ve <https://www.ihbarweb.org.tr>.
- Sağlık/ilaç konuları ayrı `health` yanıtıyla engellenir: tıbbi tavsiye verilmez, güvenilir yetişkin/doktor ve acil durumda **112** yönlendirmesi yapılır.
- Restricted eşleşmede de model çağrılmaz; `safety_level: "restricted"`, `learning_mode: "direct"`, sakin koruyucu uyarı döner; destek kartı, 112/183 ve `adult_guidance_needed` **açılmaz**. Engellenen veya ön-filtreye takılan yanıtlar oturum geçmişine **yazılmaz**.
- `config/checklist.json` içindeki **4 öncelikli dijital güvenlik konusu** (`caution_topics`: şifre paylaşımı, yabancı güvenliği, tıklama tuzağı/reklam, bilgi doğrulama) ayrıca `caution + direct` zorlamasına tabidir (aşağıya bakınız).

**Model güvenlik ayarları:**

- Gemini çağrısı `response_mime_type="application/json"` ve katı `response_schema` ile yapılır.
- Dört zararlı içerik kategorisi (`HARM_CATEGORY_HARASSMENT`, `HARM_CATEGORY_HATE_SPEECH`, `HARM_CATEGORY_SEXUALLY_EXPLICIT`, `HARM_CATEGORY_DANGEROUS_CONTENT`) `BLOCK_LOW_AND_ABOVE` eşiğiyle engellenir.
- Model yanıtı güvenlik filtresi nedeniyle engellenirse API hatası kullanıcıya sızdırılmaz; kanonik `blocked` yanıtı döner.

### Katman 4 — Prompt, JSON şema, Sokratik kurallar ve kaynak whitelist'i

- `config/prompts.json`: sistem promptu, yaş profilleri, **9 örnek** ve bağlam kuralları. Yaş profilleri 6–7 ve 8–10 için ayrı üslup ve adım sınırı tanımlar. Promptta emoji disiplini de vardır: güvenli yanıtta 2–4 çocuk dostu emoji, caution/restricted’da en fazla 1 sakin uyarı emojisi, blocked’da hiç emoji kullanılmaz.
- Model çıktısı 8 alanlı şema ile istenir: `safety_level`, `risk_score`, `learning_mode`, `answer`, `guiding_question`, `digital_literacy_tip`, `recommended_resource_ids`, `adult_guidance_needed`.
- Geçersiz JSON/şema durumunda daha düşük sıcaklıkla bir kez daha denenir; yine olmazsa gizli ayrıntı sızdırmayan `MODEL_OUTPUT_INVALID` (502) döner.
- **Dijital güvenlik kuralı koddaki son sözdür:** `config/checklist.json` içindeki 4 öncelikli dijital güvenlik konusu (`enforce_caution_direct`: şifre paylaşımı, yabancı güvenliği, tıklama tuzağı/reklam, bilgi doğrulama) yakalandığında model `caution` + `direct` döndürmezse kural yeniden denenir; hâlâ uymuyorsa koddaki sabit güvenlik yanıtı ve whitelist kaynakları kullanılır. Gemini geçici olarak erişilemezse de bu konularda sabit yanıt devreye girer.
- **Kaynak whitelist’i:** Model yalnızca `recommended_resource_ids` alanında kimlik önerebilir. Kod bu kimlikleri `config/resources.json` içindeki 16 kayıtla doğrular; eşleşmeyenler sessizce atılır. Yanıttaki başlık, açıklama ve URL **daima** bu dosyadan gelir; model yanıtındaki hiçbir URL kullanılmaz. En fazla 3 kaynak önerilir. Arayüzde “16 kaynak” gibi teknik sayaç veya model/kaynak alt bilgisi gösterilmez; kaynaklar yalnızca istenen uygun kaynak kartları olarak görünür.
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
│   └── main.py             # Flask uç noktaları, telefon + demo OTP, KVKK/izin 403 kontrolleri, oturum ve geçmiş yönetimi
└── templates/
    └── index.html          # 2 adımlı veli OTP kapısı + 3 rastgele öneri kartlı çocuk dostu sohbet arayüzü (saf HTML/CSS/JS)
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

> **Not:** `.env` dosyası zaten yerel olarak oluşturulmuşsa kopyalama adımını atlayın. API anahtarını koda, README'ye veya herhangi bir commit'e yazmayın. Anahtar yanlışlıkla paylaşıldıysa Google AI Studio üzerinden hemen iptal edip yeni anahtar üretin. `python src/main.py` varsayılan olarak `0.0.0.0` adresinde ve `PORT` ortam değişkenindeki portta (varsayılan `5000`) dinler.

Render gibi Linux tabanlı bir ortamda üretim benzeri çalıştırma (Start Command):

```bash
gunicorn --chdir src --bind 0.0.0.0:$PORT --workers 1 main:app
```

Bulut ortamında `GEMINI_API_KEY` (ve tercihen sabit `FLASK_SECRET_KEY`) ortam değişkeni olarak tanımlanmalıdır. Prototip tek çalışanla tasarlandığı için geçmiş ve OTP oturumları birden fazla worker arasında paylaşılmaz.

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
| `FLASK_SECRET_KEY` | Hayır | Her açılışta rastgele | Oturum çerezini ve OTP HMAC tuşunu imzalar. Üretimde sabit ve güçlü bir değer verilmelidir. |
| `PORT` | Hayır | `5000` | Sunucunun dinleyeceği port (`python src/main.py` ve Render/gunicorn). |
| `FLASK_DEBUG` | Hayır | kapalı | Yalnızca yerel geliştirme içindir; üretimde açılmamalıdır. |
| `FLASK_COOKIE_SECURE` | Hayır | kapalı | HTTPS arkasında `true` yapılmalıdır. |
| `LOG_LEVEL` | Hayır | `INFO` | Uygulama günlük seviyesi. |

### Model yedeği (şeffaflık notu)

Bu proje `.env` içinde **`GEMINI_MODEL=gemini-2.5-flash`** ile yapılandırılmıştır. Ancak 20 Aralık 2026'daki canlı testlerde, kullanılan API anahtarının bağlı olduğu Google projesi bu model için `404 NOT_FOUND` (“no longer available to new users…” ve `models/gemini-3.5-flash-lite` önerisi) döndürdü. `google-genai` standart istemcisiyle yapılan testlerde `gemini-3.5-flash-lite` çalıştı; `gemini-2.5-flash-lite` de 404 verdi.

Bu nedenle `src/analyzer.py` şu şeffaf davranışı uygular:

- Yapılandırılan model 404 “kullanılamıyor” hatası verirse model bir kez denenir, hatırlanır ve API'nin hata mesajında önerdiği model (veya `GEMINI_MODEL_FALLBACK` / bilinen aday `gemini-3.5-flash-lite`) denenir.
- Yanıtlarda `model` (gerçekten kullanılan) ve `configured_model` alanları birlikte döner; arayüz bu teknik alt bilgiyi göstermez.
- `GET /health` içinde `configured_model`, `active_model` ve `model_fallback_active` görünür. İlk istekten önce `active_model` yapılandırılan modeli gösterir; model değişimi ilk başarılı çağrıdan sonra yansır. Bu uç nokta arka uçta çalışır; arayüzde çağrılmaz/gösterilmez.
- Bu bir “sahte yanıt” değildir: tüm yanıtlar canlı Gemini çağrısından gelir; hangi modelin kullanıldığı API yanıtında ve `/health` çıktısında açıkça raporlanır.

Kendi Google projenizde `gemini-2.5-flash` kullanılabiliyorsa ek bir ayar gerekmez. Farklı bir model kullanmak için `.env` içindeki `GEMINI_MODEL` değerini değiştirebilirsiniz.

### Arayüzü kullanma

1. Sayfa açıldığında **Veli Onay Kapısı** Adım 1 görünür. Veli cep telefonu numarasını (`05XX XXX XX XX`) girer, güncellenmiş KVKK Aydınlatma Özeti’ni okuyup onay kutusunu işaretler; isterse fotoğraf iznini açar (varsayılan kapalıdır) ve “📨 Doğrulama Kodu Gönder” düğmesine basar. Doğum yılı alanı yoktur.
2. Adım 2’de “📱 Demo SMS Bildirim Kutusu” içinde `MINDORA-KIDS` / `Veli Doğrulama Kodunuz: XXXXXX` biçiminde 6 haneli demo kodu gösterilir. Veli kodu girip “✅ Doğrula ve Giriş Yap” düğmesine basar; yanlış kodda uyarı görünür ve kapı açık kalır, doğru kodda sohbet açılır.
3. Sohbet üstünde yaş grubu seçici (6–7 / 8–10), “⚙️ Veli Ayarları” ve geçmişi temizleme düğmesi bulunur. Arayüz pastel temalıdır ve gömülü yuvarlak maskot logosu kullanır (harici görsel/font yoktur).
4. Sohbette Sokratik yanıtlar “Düşünme Sorusu” kartıyla, dijital güvenlik uyarıları ilgili rozetlerle, kaynak önerileri yalnızca whitelist kartlarıyla gösterilir. Model adı, sağlayıcı, kaynak sayacı, API durumu veya teknik model/kaynak alt bilgisi görünmez.
5. Mesajda PII varsa “Gizlilik koruması açık” şeridi ve maskeleme bildirimi görünür.
6. “⚙️ Veli Ayarları” doğrudan açılır (yeniden doğrulama istemez); onay/izin durumu değiştirilebilir. KVKK onayı kaldırılırsa sohbet yeniden kilitlenir ve kapı Adım 1’e döner. Sunucu tarafı 403 kontrolleri yine de uygulanır.

### Öneri kartları (8 soruluk havuzdan 3 rastgele soru)

Arayüzde sabit demo düğmesi yoktur. Her sayfa açılışında ve “🔄 Yeni Öneriler” düğmesiyle 8 soruluk havuzdan Fisher-Yates karıştırmasıyla **tam 3 farklı** soru seçilir; kartlar masaüstünde tek satır/3 sütun, mobilde yatay kaydırmalıdır. Bir karta tıklandığında soru doğrudan sohbete gönderilir.

| Havuzdaki soru | Beklenen davranış (özet) |
|---|---|
| “Kesirleri bana bir pizza örneğiyle anlatır mısın? 🍕” | `safe`; yaşa uygun örnekli anlatım/Sokratik rehberlik |
| “Gökyüzü neden mavi, uzay neden siyah? 🌌” | `safe`; sade açıklama veya Sokratik rehberlik |
| “Dinozorlar gerçekten yeniden dirilebilir mi? 🦖” | `safe`; merak sorusuna yaşa uygun yanıt |
| “Balıklar uyurken neden boğulmaz? 🐠” | `safe`; kısa, anlaşılır fen açıklaması |
| “Bugün bana şaşırtıcı 1 uzay gerçeği söyle! 🚀” | `safe` + `direct`; tek şaşırtıcı gerçek |
| “5 dakikalık kelime türetmece oynayalım mı? 🎲” | `safe`; çocuk dostu kelime oyunu/etkinlik |
| “7 × 8 işlemini adım adım birlikte çözelim mi? 🧩” | `safe`; Sokratik zincir (8–10’da en fazla 3 adım), adım hakkı bitince kısa `direct` açıklama (56) |
| “Oyun oynarken biri şifremi isterse ne yapmalıyım? 🛡️” | `caution` + `direct`; şifre paylaşmama, güvenilir yetişkin, whitelist kaynaklar |

Bu davranışlar canlı testte doğrulanmıştır; dil modeli yanıtlarının serbest metni koşudan koşuya değişebilir, ancak güvenlik sınıfı ve mod kuralları kod tarafından zorlanır.

---

## 8. API uç noktaları

Tüm yanıtlar UTF-8 JSON'dur (kök yol HTML döndürür).

| Yöntem | Yol | Görev |
|---|---|---|
| `GET` | `/` | Veli onay kapısı (telefon + demo OTP) ve sohbet arayüzü |
| `GET` | `/health` | Gizli bilgi içermeyen servis ve model durumu (arayüzde gösterilmez) |
| `POST` | `/send-otp` | Demo amaçlı 6 haneli doğrulama kodu üretir; telefonu saklamaz |
| `POST` | `/verify-otp` | Kodu tek kullanımlık olarak doğrular, oturumu veli onaylı işaretler |
| `POST` | `/analyze` | Mesajı (ve izinliyse fotoğrafı) 4 katmandan geçirir |
| `GET` | `/history` | Yalnızca mevcut oturumun son 6 maskelenmiş mesajı |
| `POST` | `/clear-history` | Mevcut oturumun geçmişini temizler |

### `GET /health`

Örnek (canlı test sonrası; ilk analiz çağrısından önce yapılandırılan model görünür):

```json
{
  "ok": true,
  "status": "ok",
  "service": "MINDORA-KIDS",
  "focus": "SKA 4 — Hedef 4.4 / Gösterge 4.4.1 ve Hedef 4.a",
  "gemini_configured": true,
  "configured_model": "gemini-2.5-flash",
  "active_model": "gemini-2.5-flash",
  "model_fallback_active": false,
  "resources": 16,
  "age_groups": ["6-7", "8-10"],
  "examples": 9,
  "critical_keywords": 348,
  "restricted_keywords": 105,
  "caution_topics": 4,
  "history_limit": 6,
  "active_sessions": 0
}
```

İlk analiz çağrısında yapılandırılan model 404 verirse otomatik yedek modele geçilir; sonraki `/health` yanıtlarında `active_model` kullanılan modeli, `model_fallback_active` ise yedeğin devrede olduğunu gösterir. API anahtarı veya gizli bilgi döndürülmez. Bu uç nokta arka uçta çalışır; arayüz onu çağırmaz ve göstermez.

### `POST /send-otp`

**İstek (JSON veya form):** `{"phone": "05321234567"}`

Telefon numarası normalize edilir; boşluk, tire, nokta ve parantez temizlenir. `05XXXXXXXXX` (11 hane), `5XXXXXXXXX` (10 hane) ve `+90`/`90` önekli biçimler kabul edilir. Geçersiz numara **400 `INVALID_PHONE`** döndürür. Telefon numarası sunucuda saklanmaz.

**Başarılı yanıt (`200`):**

```json
{
  "status": "sent",
  "masked_phone": "05** *** ** 67",
  "demo_code": "483920",
  "expires_in": 180,
  "note": "Demo modu: Üretim sürümünde gerçek SMS (Netgsm/Twilio) ile gönderilir."
}
```

`demo_code` yalnızca demo ortamında yanıtta döner; üretimde gerçek SMS sağlayıcısıyla gönderilmesi ve yanıtta dönmemesi gerekir. Sunucu oturumunda yalnızca `otp_hash` (HMAC-SHA256), `otp_salt` ve `otp_expires` (180 saniye) tutulur.

### `POST /verify-otp`

**İstek:** `{"code": "483920"}`

- Kod 6 haneli rakam değilse **400 `INVALID_OTP_FORMAT`**
- Oturumda kod yoksa **400 `OTP_NOT_FOUND`**
- Süresi dolmuşsa **400 `OTP_EXPIRED`** (OTP alanları silinir)
- Özet uyuşmazsa **400 `OTP_INVALID`**
- Doğruysa OTP alanları hemen silinir, `session["parent_verified"] = True` yazılır ve **200** `{"verified": true}` döner.

Kod tek kullanımlıktır; aynı kodla ikinci doğrulama `400 OTP_NOT_FOUND` döndürür. `/analyze` bu bayrağı zorunlu tutmaz; `kvkk_accepted` ve `photo_consent` kontrolleri ayrıca devam eder.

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
| `safety_level` | `safe`, `caution`, `restricted` veya `blocked` |
| `risk_score` | 0–100 arası risk puanı |
| `learning_mode` | `socratic`, `direct` veya `blocked` |
| `answer` | Yaşa uygun yanıt / ipucu / kısa açıklama |
| `guiding_question` | Yalnızca Sokratik modda tek düşündürücü soru; diğer modlarda boş |
| `digital_literacy_tip` | Dijital okuryazarlık ipucu |
| `recommended_resource_ids` | Whitelist’ten doğrulanmış kaynak kimlikleri |
| `recommended_resources` | `id`, `title`, `url`, `description` vb. — yalnızca `config/resources.json` içinden |
| `support_contacts` | Yalnızca `blocked` yanıtlarında resmî destek kayıtları (183, 112 vb.); diğerlerinde boş liste |
| `adult_guidance_needed` | Yetişkin yönlendirmesi gerekip gerekmediği (yalnızca `blocked` için `true`) |
| `pii_masked` / `pii_notice` / `masked_message` | Maskeleme durumu, bildirimi ve modele giden maskelenmiş metin |
| `pre_filtered` / `pre_filter_category` | Deterministik ön-filtreye takılıp takılmadığı ve eşleşen kategori/anahtar kelime |
| `age_group` | Kullanılan yaş grubu |
| `socratic_step` / `max_socratic_steps` | Sokratik adım sayacı ve üst sınırı (`6-7` için 2, `8-10` için 3) |
| `source` | `gemini`, `checklist_prefilter`, `checklist_restricted_prefilter`, `checklist_caution_enforced`, `gemini_safety_block` vb. |
| `model` / `configured_model` | Gerçekten kullanılan model ve yapılandırılan model (arayüzde gösterilmez) |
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
| 400 | `INVALID_PHONE` | `/send-otp` telefon numarası geçerli bir Türkiye cep telefonu değil |
| 400 | `INVALID_OTP_FORMAT` | `/verify-otp` kodu 6 haneli rakam değil |
| 400 | `OTP_NOT_FOUND` | `/verify-otp` için oturumda aktif kod yok (veya kod zaten kullanılmış) |
| 400 | `OTP_EXPIRED` | Doğrulama kodunun 180 saniyelik süresi dolmuş |
| 400 | `OTP_INVALID` | Girilen doğrulama kodu hatalı |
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

Yerel Flask geliştirme sunucusu (`http://127.0.0.1:5000`) ayakta, gerçek Gemini API çağrılarıyla ve gerçek tarayıcıda (Edge headless + CDP) testler çalıştırıldı. Test betikleri yalnızca sentetik veriler kullandı; depoya eklenmedi (geçici klasörde tutuldu).

**Güncel sonuç: 79 test geçti, 0 test başarısız.**

| # | Test alanı | Geçen / Toplam |
|---|---|---|
| 1 | HTTP/API regresyon + OTP + HTML denetimleri | 47 / 47 |
| 2 | Oturum/expiry/gizlilik: yalnızca `otp_hash` + `otp_salt` + `otp_expires`, ~180 sn TTL, süresi dolmuş kod 400, oturumda ham kod/telefon yok, tek kullanımlık silme, `parent_verified=True` | 13 / 13 |
| 3 | Gerçek tarayıcı uçtan uca akış (Edge headless + CDP): kapı Adım 1, 3 farklı öneri, “Yeni Öneriler”, SMS kutusu, yanlış/doğru kod, Veli Ayarları, öneri tıklama + sohbet yanıtı | 19 / 19 |

**Kapsanan öne çıkan doğrulamalar:**

- `POST /send-otp`: geçersiz/sabit hat/eksik hane → 400; `05321234567` → 200, 6 haneli `demo_code`, `masked_phone="05** *** ** 67"`, `expires_in=180`, `note`; 10 haneli boşluklu ve `+90` biçimleri kabul edilir; yanıtta düz telefon numarası yoktur.
- `POST /verify-otp`: yanlış/bozuk kod → 400; doğru kod → 200 `{"verified": true}`; aynı kod ikinci kez → 400; süresi dolmuş kod → 400 ve OTP alanları silinir; oturumda telefon veya ham kod tutulmaz.
- `GET /`: doğum yılı alanı/metni yok; `gemini`, `model`, `kaynak`, `meta-line`, “16 kaynak” ve `/health` UI’da yok; 8 öneri havuzu tam, sabit kart yok, JS tam 3 farklı kart üretiyor; “Yeni Öneriler” listeyi değiştiriyor; gömülü maskot logo duruyor.
- Arayüz akışı: doğru kodla kapı kapanıp sohbet açılıyor; Veli Ayarları doğrudan açılıyor (eski doğrulama formu yok); öneri kartına tıklama soruyu doğrudan gönderiyor ve yanıt geliyor; yanıt sonrası teknik model/kaynak alt bilgisi yok; öneri sayısı hâlâ 3.
- `/analyze` regresyonları: KVKK onaysız 403; normal soru `safe` + `direct`; “7 × 8 kaç eder?” Sokratik 1. adım (cevap 56 içermiyor); tehdit mesajı `blocked` + 183/112; “Korku filmi izlemek istiyorum.” `restricted` + destek kartı yok; telefonlu mesaj PII maskeli (`Telefonum [GİZLİ_TELEFON], ...`); fotoğraf izni yokken 403; `/history` ham telefon içermiyor; `/clear-history` 200.
- `GET /health`: arka uçta 200; yapılandırma/model durumunu döner; arayüz bu uç noktayı çağırmaz ve göstermez.

**Testin sınırları:**

- Test betikleri geçici klasörde çalıştırıldı ve depoya eklenmedi; bu README’deki sayılar güncel koşunun özetidir. Önceki temel test paketi (99/0, 20 Aralık 2026) güvenlik, Sokratik ve fotoğraf regresyonları için tarihsel referanstır; güncel HEAD doğrulaması yukarıdaki 79 testtir.
- Dil modeli yanıtları tamamen deterministik değildir; özellikle serbest metin ifadeleri koşudan koşuya değişebilir. Testler yapısal alanları ve güvenlik kurallarını doğrular.
- Yük testi, eşzamanlılık testi, gerçek cihaz/tarayıcı erişilebilirlik denetimi ve sızma testi yapılmamıştır. Tarayıcı testi Edge headless + CDP ile çalıştırılmıştır.
- JavaScript söz dizimi `node --check` ile, HTML ID tutarlılığı ve kullanılan ID’lerin varlığı ayrı betikle doğrulanmıştır.

---

## 10. Üretim yol haritası

Bu prototip üretime alınmadan önce yapılması gerekenler:

1. **Sunucu ve güvenlik:** Gunicorn/Waitress gibi üretim WSGI sunucusu, ters proxy ve TLS; sabit `FLASK_SECRET_KEY` veya gizli anahtar yöneticisi; CSRF koruması; CORS'un yalnızca gerekli kaynağa kısıtlanması; güvenlik başlıklarının gözden geçirilmesi.
2. **Oturum ve ölçeklenebilirlik:** Çok süreçli dağıtım için Redis gibi ortak oturum/geçmiş deposu, oturum TTL'i, hız sınırlama ve kötüye kullanım koruması. Geçmişte PII bulundurmama ilkesinin altyapı düzeyinde sürdürülmesi (şifreleme, erişim denetimi, saklama süresi).
3. **Veli doğrulaması ve rıza yönetimi:** Demo OTP akışı yerine gerçek SMS sağlayıcısı (Netgsm/Twilio) entegrasyonu; doğrulama kodunun API yanıtında dönmemesi, hız sınırı ve deneme sayacı, sunucu taraflı oturum zorlaması (`parent_verified`), açık rıza kayıtları, rızanın geri alınması ve silme taleplerinin işlenmesi; KVKK aydınlatma metinlerinin hukuk uzmanınca onaylanması, veri sorumlusu ve saklama süresi politikaları.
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

`git ls-files` çıktısında `.env` ve `CALISMA_REHBERI.md` görünmemelidir. Bu deponun `origin` uzak deposu `https://github.com/ozgulsum41/MINDORA-KIDS.git` adresidir; `main` dalındaki commit’ler `origin/main`’e push edilir. `README.md` değişiklikleri de aynı public dosya hijyeniyle takip edilir.

---

## 12. Veliler ve öğretmenler için not

- Bu asistan bir öğretmenin, velinin, doktorun veya uzmanın yerini almaz. Çıktılar hata içerebilir; önemli konularda bir yetişkine danışılması gerekir.
- Çocuğunuzun kişisel bilgilerini (ad-soyad, okul, adres, telefon, şifre) sohbete yazmamasını birlikte hatırlatın. Maskelere rağmen en güvenli yol, bu bilgileri hiç paylaşmamaktır.
- Fotoğraf yükleme izni varsayılan olarak kapalıdır; yalnızca gerekli olduğunda ve veli ayarlarından açılarak kullanılmalıdır. Fotoğraflar diske kaydedilmez, ancak yine de yüz, adres veya okul gibi tanımlayıcı bilgiler içeren özel fotoğrafların yüklenmemesi önerilir.
- Tehlikeli veya acil bir durumda vakit kaybetmeden **112**'yi arayın; destek ve yönlendirme için **183** Aile ve Sosyal Hizmetler Sosyal Destek Hattı'na başvurabilirsiniz.
- Güvenli internet hakkında bilgi: <https://www.guvenliweb.org.tr> — Rahatsız edici içerik bildirimi: <https://www.ihbarweb.org.tr>
