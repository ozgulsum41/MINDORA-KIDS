# -*- coding: utf-8 -*-
"""MINDORA-KIDS — Flask API katmanı.

Görevler:
  - GET  /                : Veli onay kapısı (telefon + demo OTP) + sohbet arayüzü
  - GET  /health          : Gizli bilgi içermeyen sağlık durumu
  - POST /send-otp        : Demo amaçlı 6 haneli doğrulama kodu üretir
  - POST /verify-otp      : Kodu doğrular ve oturumu veli onaylı olarak işaretler
  - POST /analyze         : multipart/form-data veya application/json analiz isteği
  - GET  /history         : Yalnızca maskelenmiş, oturuma özel son 6 mesaj
  - POST /clear-history   : Oturum geçmişini temizler

Güvenlik ve KVKK:
  - kvkk_accepted=true değilse /analyze 403 döndürür.
  - photo_consent=true değilken fotoğraf gelirse 403 döndürür.
  - Aynı tarayıcı oturumundaki istekler Flask cookie'sindeki rastgele "sid" ile
    eşleştirilir; geçmiş yalnızca bellekte (bellek içi sözlük) tutulur, diske yazılmaz.
  - Geçmişe yalnızca analyzer.build_history_entries() tarafından üretilen MASKELENMİŞ
    metinler eklenir; ham mesaj, fotoğraf veya PII asla saklanmaz.
  - Veli telefon numarası hiçbir yerde saklanmaz. Yalnızca 6 haneli demo kodun
    tuzlu HMAC-SHA256 özeti ve 3 dakikalık son kullanma zamanı Flask oturumunda
    geçici olarak tutulur; kod tek kullanımlıktır.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import secrets
import sys
import threading
import time
import uuid
from collections import OrderedDict
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
from flask_cors import CORS

# ---------------------------------------------------------------------------
# Yollar, ortam ve analyzer içe aktarımı
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import analyzer  # noqa: E402  (yol ayarından sonra içe aktarılır)

logging.basicConfig(
    level=(os.getenv("LOG_LEVEL") or "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("mindora.main")
# SDK'nın bilgi düzeyindeki HTTP gürültüsünü kıs (uyarı ve hatalar görünür kalır).
for _noisy in ("httpx", "httpx2", "google_genai", "google_genai.models", "google_genai._api_client"):
    logging.getLogger(_noisy).setLevel(logging.WARNING)

# ---------------------------------------------------------------------------
# Sabitler
# ---------------------------------------------------------------------------
HISTORY_LIMIT = 6          # analyzer'a bağlam olarak giden ve saklanan en fazla mesaj
MAX_SESSIONS = 2000        # bellekteki en fazla oturum sayısı (eski oturumlar atılır)
MAX_REQUEST_BYTES = 6 * 1024 * 1024  # 5 MB fotoğraf + form alanları için üst sınır
OTP_TTL_SECONDS = 180      # demo doğrulama kodunun geçerlilik süresi (3 dakika)

# ---------------------------------------------------------------------------
# Flask uygulaması
# ---------------------------------------------------------------------------
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=None,
)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or os.urandom(24)
app.config.update(
    MAX_CONTENT_LENGTH=MAX_REQUEST_BYTES,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(os.getenv("FLASK_COOKIE_SECURE") or "").strip().lower() in ("1", "true", "yes"),
    JSON_SORT_KEYS=False,
)
app.json.ensure_ascii = False
app.json.sort_keys = False
CORS(app)


# ---------------------------------------------------------------------------
# Oturuma özel, bellek içi, yalnızca maskelenmiş geçmiş deposu
# ---------------------------------------------------------------------------
_history_lock = threading.Lock()
_history_store: "OrderedDict[str, list[dict]]" = OrderedDict()


def _get_sid() -> str:
    """Flask oturumundaki rastgele oturum kimliğini döndürür (yoksa üretir)."""
    sid = session.get("sid")
    if not isinstance(sid, str) or not sid:
        sid = uuid.uuid4().hex
        session["sid"] = sid
    return sid


def _get_history(sid: str) -> list[dict]:
    """Oturumun son 6 (maskelenmiş) mesajının kopyasını döndürür."""
    with _history_lock:
        entries = _history_store.get(sid)
        if not entries:
            return []
        _history_store.move_to_end(sid)
        return [dict(entry) for entry in entries]


def _append_history(sid: str, entries: list[dict]) -> None:
    """Maskelenmiş yeni mesajları ekler, son 6 mesajla sınırlar ve oturum sayısını kapatır."""
    if not entries:
        return
    with _history_lock:
        history = _history_store.pop(sid, [])
        history.extend(entries)
        history = history[-HISTORY_LIMIT:]
        _history_store[sid] = history
        _history_store.move_to_end(sid)
        while len(_history_store) > MAX_SESSIONS:
            _history_store.popitem(last=False)


def _clear_history(sid: str) -> int:
    """Oturumun geçmişini siler ve silinen mesaj sayısını döndürür."""
    with _history_lock:
        removed = _history_store.pop(sid, [])
        return len(removed)


def _history_size() -> int:
    with _history_lock:
        return len(_history_store)


# ---------------------------------------------------------------------------
# İstek yardımcıları
# ---------------------------------------------------------------------------
def _as_bool(value: Any) -> bool:
    """Form ve JSON alanlarını katı biçimde boolean'a çevirir (varsayılan False)."""
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    if isinstance(value, (int, float)):
        return value == 1
    return str(value).strip().lower() in ("true", "1", "yes", "evet", "on")


def _error(code: str, message: str, status: int):
    return jsonify({"ok": False, "code": code, "error": message}), status


# ---------------------------------------------------------------------------
# Veli telefonu + demo OTP yardımcıları
# ---------------------------------------------------------------------------
def _request_data() -> dict:
    """JSON veya form gövdesini sözlük olarak döndürür (boşsa boş sözlük)."""
    if request.is_json:
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else {}
    return request.form.to_dict(flat=True)


def _normalize_phone(raw: Any) -> str:
    """Türkiye cep telefonunu 05XXXXXXXXX biçimine getirir; geçersizse '' döndürür.

    Boşluk, tire, nokta ve parantezler temizlenir. 5XXXXXXXXX (10 hane),
    05XXXXXXXXX (11 hane) ve +90/90 önekli biçimler kabul edilir.
    """
    value = str(raw or "").strip()
    if not value or any(ch not in "0123456789 +-()." for ch in value):
        return ""
    digits = "".join(ch for ch in value if ch in "0123456789")
    if len(digits) == 12 and digits.startswith("90"):
        digits = "0" + digits[2:]
    elif len(digits) == 10 and digits.startswith("5"):
        digits = "0" + digits
    if len(digits) != 11 or not digits.startswith("05"):
        return ""
    return digits


def _mask_phone(digits: str) -> str:
    """Son iki hane dışında telefonu maskeler: 05** *** ** 67."""
    return "05** *** ** " + digits[-2:]


def _otp_digest(code: str, salt: str) -> str:
    """Kodu uygulama sırrı ve rastgele tuzla HMAC-SHA256 olarak özetler."""
    key = app.secret_key
    if not isinstance(key, bytes):
        key = str(key).encode("utf-8")
    message = (salt + ":" + code).encode("utf-8")
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def _clear_otp_session() -> None:
    """Oturumdaki tek kullanımlık OTP alanlarını siler."""
    for key in ("otp_hash", "otp_salt", "otp_expires"):
        session.pop(key, None)


def _extract_payload() -> dict:
    """multipart/form-data, urlencoded veya JSON gövdesini tek sözlükte toplar.

    Dönen sözlük: message, age_group, kvkk_accepted, photo_consent,
    image_bytes (multipart dosyası ise baytlar; yoksa None), image_b64 (JSON base64; yoksa None),
    image_mime.
    """
    payload: dict[str, Any] = {
        "message": "",
        "age_group": "",
        "kvkk_accepted": False,
        "photo_consent": False,
        "image_bytes": None,
        "image_b64": None,
        "image_mime": None,
    }

    if request.is_json:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise analyzer.AnalyzerError("INVALID_JSON", "İstek gövdesi geçerli bir JSON nesnesi olmalıdır.", 400)
        payload["message"] = data.get("message", "")
        payload["age_group"] = data.get("age_group", "") or ""
        payload["kvkk_accepted"] = _as_bool(data.get("kvkk_accepted", False))
        payload["photo_consent"] = _as_bool(data.get("photo_consent", False))
        b64 = data.get("image_base64")
        if b64 not in (None, ""):
            payload["image_b64"] = b64
            payload["image_mime"] = data.get("image_mime_type") or data.get("image_mime") or ""
        return payload

    # multipart/form-data veya application/x-www-form-urlencoded
    form = request.form
    payload["message"] = form.get("message", "")
    payload["age_group"] = form.get("age_group", "") or ""
    payload["kvkk_accepted"] = _as_bool(form.get("kvkk_accepted", False))
    payload["photo_consent"] = _as_bool(form.get("photo_consent", False))

    upload = request.files.get("image")
    if upload is not None:
        raw = upload.stream.read(analyzer.MAX_IMAGE_BYTES + 1)
        if raw:
            payload["image_bytes"] = raw
            payload["image_mime"] = (upload.mimetype or "").split(";")[0].strip().lower()
    return payload


# ---------------------------------------------------------------------------
# Güvenlik başlıkları (harici CDN yok; katı CSP)
# ---------------------------------------------------------------------------
_CSP = (
    "default-src 'self'; "
    "img-src 'self' data: blob:; "
    "style-src 'self' 'unsafe-inline'; "
    "script-src 'self' 'unsafe-inline'; "
    "connect-src 'self'; "
    "font-src 'self'; "
    "object-src 'none'; "
    "base-uri 'none'; "
    "form-action 'self'; "
    "frame-ancestors 'none'"
)


@app.after_request
def _security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Content-Security-Policy", _CSP)
    # Sohbet yanıtları ve arayüz tarayıcı önbelleğine yazılmaz.
    response.headers["Cache-Control"] = "no-store"
    return response


# ---------------------------------------------------------------------------
# Hata işleyicileri (gizli ayrıntı sızdırmayan JSON yanıtları)
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def _handle_404(_error_obj):
    return _error("NOT_FOUND", "Aradığın sayfa bulunamadı.", 404)


@app.errorhandler(405)
def _handle_405(_error_obj):
    return _error("METHOD_NOT_ALLOWED", "Bu adres için bu istek yöntemi desteklenmiyor.", 405)


@app.errorhandler(413)
def _handle_413(_error_obj):
    return _error("PAYLOAD_TOO_LARGE", "Gönderilen içerik çok büyük. Fotoğraf en fazla 5 MB olabilir.", 413)


@app.errorhandler(500)
def _handle_500(error_obj):
    logger.error("Beklenmeyen sunucu hatası: %s", type(getattr(error_obj, "original_exception", error_obj)).__name__)
    return _error("INTERNAL_ERROR", "Beklenmeyen bir hata oluştu. Lütfen biraz sonra tekrar dene.", 500)


# ---------------------------------------------------------------------------
# Uç noktalar
# ---------------------------------------------------------------------------
@app.get("/")
def index():
    """Veli onay kapısı ve sohbet arayüzünü sunar."""
    return render_template("index.html")


@app.get("/health")
def health():
    """Servisin ayakta olduğunu ve motor yapılandırmasını (gizli bilgi olmadan) bildirir."""
    info = analyzer.engine_status()
    return jsonify({
        "ok": True,
        "status": "ok",
        "service": "MINDORA-KIDS",
        "focus": "SKA 4 — Hedef 4.4 / Gösterge 4.4.1 ve Hedef 4.a",
        **info,
        "history_limit": HISTORY_LIMIT,
        "active_sessions": _history_size(),
    }), 200


@app.post("/send-otp")
def send_otp_endpoint():
    """Demo amaçlı 6 haneli doğrulama kodu üretir; telefon numarasını saklamaz."""
    data = _request_data()
    phone = _normalize_phone(data.get("phone"))
    if not phone:
        return _error(
            "INVALID_PHONE",
            "Lütfen geçerli bir cep telefonu numarası gir (örnek: 0532 123 45 67).",
            400,
        )

    code = f"{secrets.randbelow(1000000):06d}"
    salt = secrets.token_hex(16)
    session["otp_hash"] = _otp_digest(code, salt)
    session["otp_salt"] = salt
    session["otp_expires"] = time.time() + OTP_TTL_SECONDS

    return jsonify({
        "status": "sent",
        "masked_phone": _mask_phone(phone),
        "demo_code": code,
        "expires_in": OTP_TTL_SECONDS,
        "note": "Demo modu: Üretim sürümünde gerçek SMS (Netgsm/Twilio) ile gönderilir.",
    }), 200


@app.post("/verify-otp")
def verify_otp_endpoint():
    """Tek kullanımlık kodu doğrular ve oturumu veli onaylı olarak işaretler."""
    data = _request_data()
    code = str(data.get("code") or "").strip()
    if len(code) != 6 or any(ch not in "0123456789" for ch in code):
        return _error("INVALID_OTP_FORMAT", "Lütfen 6 haneli doğrulama kodunu gir.", 400)

    stored_hash = session.get("otp_hash")
    salt = session.get("otp_salt")
    expires = session.get("otp_expires")
    if not stored_hash or not salt or not isinstance(expires, (int, float)):
        return _error("OTP_NOT_FOUND", "Önce doğrulama kodu istemelisin.", 400)
    if time.time() > float(expires):
        _clear_otp_session()
        return _error("OTP_EXPIRED", "Doğrulama kodunun süresi doldu. Lütfen yeni kod iste.", 400)
    if not hmac.compare_digest(_otp_digest(code, salt), stored_hash):
        return _error("OTP_INVALID", "Doğrulama kodu hatalı. Lütfen tekrar dene.", 400)

    _clear_otp_session()
    session["parent_verified"] = True
    return jsonify({"verified": True}), 200


@app.post("/analyze")
def analyze_endpoint():
    """Çocuk mesajını (ve izin varsa fotoğrafı) 4 katmanlı kalkandan geçirir."""
    try:
        payload = _extract_payload()
    except analyzer.AnalyzerError as exc:
        return _error(exc.code, exc.message, exc.http_status)

    # --- Katman 1: KVKK veli onayı ve fotoğraf izni (sunucu tarafı zorlama) ---
    if not payload["kvkk_accepted"]:
        return _error(
            "KVKK_CONSENT_REQUIRED",
            "Sohbeti başlatmak için veli olarak KVKK Aydınlatma Metnini okuyup onaylamanız gerekir.",
            403,
        )

    image_bytes: bytes | None = payload["image_bytes"]
    if payload["image_b64"] is not None:
        # JSON gövdesindeki base64 fotoğraf yalnızca onaydan sonra çözülür.
        try:
            image_bytes = analyzer.decode_base64_image(payload["image_b64"])
        except analyzer.AnalyzerError as exc:
            return _error(exc.code, exc.message, exc.http_status)

    image_provided = image_bytes is not None
    if image_provided and not payload["photo_consent"]:
        return _error(
            "PHOTO_CONSENT_REQUIRED",
            "Fotoğraf yüklemek için veli ayarlarından fotoğraf iznini açmanız gerekir.",
            403,
        )
    if image_provided and not image_bytes:
        return _error("EMPTY_IMAGE", "Fotoğraf boş görünüyor. Lütfen başka bir fotoğraf seç.", 400)

    # --- Oturum bağlamı (yalnızca bu sid'e ait, maskelenmiş son 6 mesaj) -----
    sid = _get_sid()
    history = _get_history(sid)

    try:
        result = analyzer.analyze(
            message=payload["message"],
            age_group=payload["age_group"] or analyzer.DEFAULT_AGE_GROUP,
            image_bytes=image_bytes,
            image_mime_type=payload["image_mime"],
            history=history,
        )
    except analyzer.AnalyzerError as exc:
        logger.warning("Analiz hatası: code=%s status=%s", exc.code, exc.http_status)
        return _error(exc.code, exc.message, exc.http_status)

    # --- Geçmişe yazma kararı: engellenen/hassas yanıtlar ve ham veri ASLA yazılmaz ---
    remember = bool(result.pop("remember", False))
    if remember:
        _append_history(sid, analyzer.build_history_entries(result))

    return jsonify(result), 200


@app.get("/history")
def history_endpoint():
    """Yalnızca mevcut oturumun maskelenmiş son 6 mesajını döndürür."""
    sid = _get_sid()
    entries = _get_history(sid)
    return jsonify({
        "ok": True,
        "limit": HISTORY_LIMIT,
        "count": len(entries),
        "history": entries,
        "note": "Geçmiş yalnızca bu tarayıcı oturumuna aittir, bellekte tutulur ve yalnızca maskelenmiş metin içerir.",
    }), 200


@app.post("/clear-history")
def clear_history_endpoint():
    """Mevcut oturumun geçmişini temizler."""
    sid = _get_sid()
    removed = _clear_history(sid)
    return jsonify({"ok": True, "cleared": True, "removed": removed}), 200


# ---------------------------------------------------------------------------
# Yerel geliştirme sunucusu
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    host = "0.0.0.0"
    port = int(os.getenv("PORT", 5000))
    debug = (os.getenv("FLASK_DEBUG") or "").strip().lower() in ("1", "true", "yes")
    if debug:
        logger.warning("FLASK_DEBUG açık. Bu ayar yalnızca yerel geliştirme içindir, üretimde kullanılmamalıdır.")
    app.run(host=host, port=port, debug=debug, use_reloader=False)
