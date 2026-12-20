# -*- coding: utf-8 -*-
"""MINDORA-KIDS — Analiz motoru ve 4 katmanlı güvenlik kalkanı.

Bu modül bir Flask isteğinden bağımsızdır; yalnızca metin, yaş grubu, (varsa)
fotoğraf baytları ve maskelenmiş oturum geçmişiyle çalışır.

Katmanlar:
  1) Veli onay kapısı (18+ doğum yılı + KVKK onayları) -> src/main.py ve templates/index.html
  2) Otomatik PII maskeleme (T.C. kimlik no, telefon, e-posta) -> bu modül, LLM'den ÖNCE
  3) Deterministik kritik ön-filtre (checklist.json) + Gemini safety_settings + fotoğraf EXIF/GPS temizliği
  4) Sistem talimatı + JSON şema + kaynak whitelist doğrulaması (sıfır URL halüsinasyonu)

Kırmızı çizgiler: teşhis, psikolojik danışmanlık, hukuki tavsiye ve tıbbi yönlendirme yok.
"""
from __future__ import annotations

import base64
import binascii
import io
import json
import logging
import os
import re
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types
from PIL import Image, ImageOps, UnidentifiedImageError

# ---------------------------------------------------------------------------
# Yollar ve yapılandırma yükleme (tüm okumalar UTF-8, yollar pathlib tabanlı)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger("mindora.analyzer")


def _load_json(path: Path) -> dict:
    """UTF-8 bir JSON dosyasını okur ve sözlük döndürdüğünü doğrular."""
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Eksik yapılandırma dosyası: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Geçersiz JSON ({path}): {exc}") from exc
    if not isinstance(data, dict):
        raise RuntimeError(f"Yapılandırma kökü JSON nesnesi olmalı: {path}")
    return data


CHECKLIST: dict = _load_json(CONFIG_DIR / "checklist.json")
PROMPTS: dict = _load_json(CONFIG_DIR / "prompts.json")
RESOURCES: dict = _load_json(CONFIG_DIR / "resources.json")

RESOURCE_LIST: list[dict] = [
    rec for rec in RESOURCES.get("resources", [])
    if isinstance(rec, dict) and rec.get("id") and rec.get("title") and rec.get("url")
]
RESOURCE_BY_ID: dict[str, dict] = {rec["id"]: rec for rec in RESOURCE_LIST}
RESOURCE_CATEGORIES: dict = RESOURCES.get("categories", {})

# ---------------------------------------------------------------------------
# Sabitler
# ---------------------------------------------------------------------------
AGE_GROUPS: tuple[str, ...] = ("6-7", "8-10")
DEFAULT_AGE_GROUP = "8-10"
DEFAULT_MODEL = "gemini-2.5-flash"
# API, yapılandırılan modeli yeni anahtarlara kapattığında denenecek bilinen yedekler.
# Öncelik sırası: GEMINI_MODEL_FALLBACK (varsa) -> API hata mesajındaki öneri -> bu liste.
FALLBACK_MODEL_CANDIDATES: tuple[str, ...] = ("gemini-3.5-flash-lite",)
REQUEST_TIMEOUT_MS = 30000
MAX_OUTPUT_TOKENS = 1100
DEFAULT_TEMPERATURE = 0.35
RETRY_TEMPERATURE = 0.15

MAX_MESSAGE_CHARS = 2000
HISTORY_CONTEXT_LIMIT = 6
MAX_HISTORY_ENTRY_CHARS = 800

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_IMAGE_PIXELS = 40_000_000
MAX_IMAGE_DIMENSION = 1024
REENCODE_QUALITY = 82
ALLOWED_IMAGE_MIMES = frozenset({"image/jpeg", "image/png", "image/webp"})
ALLOWED_PIL_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})

MAX_RESOURCE_SUGGESTIONS = 3

DEFAULT_TIP = "Bir bilgiyi paylaşmadan önce kaynağını kontrol etmeyi ve kişisel bilgilerini gizli tutmayı unutma."
PII_NOTICE = (
    "Gizlilik koruman devrede: mesajındaki telefon, e-posta veya T.C. kimlik numarası gibi "
    "kişisel bilgiler otomatik olarak maskelendi. İnternette kişisel bilgilerini kimseyle "
    "paylaşmamak en güvenli yoldur."
)

TRANSIENT_GEMINI_CODES = frozenset({"GEMINI_UNAVAILABLE", "GEMINI_TIMEOUT", "GEMINI_RATE_LIMITED"})

# ---------------------------------------------------------------------------
# Çıktı şeması ve güvenlik ayarları
# ---------------------------------------------------------------------------
OUTPUT_FIELDS: tuple[str, ...] = (
    "safety_level",
    "risk_score",
    "learning_mode",
    "answer",
    "guiding_question",
    "digital_literacy_tip",
    "recommended_resource_ids",
    "adult_guidance_needed",
)

RESPONSE_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "safety_level": {"type": "string", "enum": ["safe", "caution", "restricted", "blocked"]},
        "risk_score": {"type": "integer"},
        "learning_mode": {"type": "string", "enum": ["socratic", "direct", "blocked"]},
        "answer": {"type": "string"},
        "guiding_question": {"type": "string"},
        "digital_literacy_tip": {"type": "string"},
        "recommended_resource_ids": {"type": "array", "items": {"type": "string"}},
        "adult_guidance_needed": {"type": "boolean"},
    },
    "required": list(OUTPUT_FIELDS),
    "propertyOrdering": list(OUTPUT_FIELDS),
}

SAFETY_SETTINGS: list[genai_types.SafetySetting] = [
    genai_types.SafetySetting(
        category=genai_types.HarmCategory.HARM_CATEGORY_HARASSMENT,
        threshold=genai_types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
    genai_types.SafetySetting(
        category=genai_types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        threshold=genai_types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
    genai_types.SafetySetting(
        category=genai_types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        threshold=genai_types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
    genai_types.SafetySetting(
        category=genai_types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        threshold=genai_types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
    ),
]


class AnalyzerError(Exception):
    """İstemciye güvenli, Türkçe bir mesaj ve HTTP kodu ile taşınan hata."""

    def __init__(self, code: str, message: str, http_status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


# ---------------------------------------------------------------------------
# Metin yardımcıları, PII maskeleme
# ---------------------------------------------------------------------------
_EMAIL_RE = re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
# Türkiye cep telefonları: 05xx..., 5xx..., +90 5xx..., boşluklu/tireli biçimler.
# TCKimlikNo'dan ÖNCE çalışır; böylece 05xx ile başlayan 11 haneli telefonlar
# yanlışlıkla [GİZLİ_TC] olarak etiketlenmez.
_PHONE_RE = re.compile(
    r"(?<![\d+])(?:\+?90[\s\-]?)?(?:0[\s\-]?)?5\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}(?!\d)"
)
_TC_RE = re.compile(r"(?<!\d)\d{11}(?!\d)")

# LLM'in serbest metin alanlarından URL benzeri her şeyi silmek için (sıfır URL halüsinasyonu).
# Gerçek URL'ler arayüze yalnızca resources.json / checklist.json içinden kodla eklenir.
_URL_STRIP_RE = re.compile(
    r"(?:https?://|www\.)\S+"
    r"|\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:com|org|net|edu|gov|tr|io|tv|me|app|co|info|gen)\b(?:/\S*)?",
    re.IGNORECASE,
)

_TR_FOLD_TABLE = str.maketrans({"İ": "i", "I": "ı", "Â": "a", "Î": "i", "Û": "u"})


def fold_tr(text: str) -> str:
    """Türkçe büyük/küçük harf katlaması (İ -> i, I -> ı) yapar."""
    return (text or "").translate(_TR_FOLD_TABLE).lower()


# Çocuk açıkça kaynak/link/site/video/etkinlik/oyun vb. istemediyse LLM'in
# döndürdüğü recommended_resource_ids Python tarafında [] olarak sıfırlanır.
_RESOURCE_REQUEST_HINTS: tuple[str, ...] = (
    "link", "kaynak", "site", "video", "öner", "oner", "etkinlik", "oyun",
    "nereden", "izle", "eba", "araştır", "arastir", "çalışabilirim", "calisabilirim",
)


def user_requested_resources(message: str) -> bool:
    """Çocuk mesajında açıkça kaynak/link/site/video/etkinlik/oyun isteği var mı?"""
    folded = fold_tr(message or "")
    return any(hint in folded for hint in _RESOURCE_REQUEST_HINTS)


def _mask_with(pattern: re.Pattern, replacement: str, text: str, key: str, counts: dict) -> str:
    def _replace(_match: re.Match) -> str:
        counts[key] += 1
        return replacement

    return pattern.sub(_replace, text)


def mask_pii(text: str) -> dict:
    """Kişisel verileri LLM'e ve oturum geçmişine gitmeden önce maskeler.

    Sıra: e-posta -> telefon -> T.C. kimlik numarası.
    Dönen sözlük: {"text": maskelenmiş metin, "masked": bool, "counts": {...}}
    """
    counts = {"email": 0, "phone": 0, "tc": 0}
    masked = _mask_with(_EMAIL_RE, "[GİZLİ_EPOSTA]", text or "", "email", counts)
    masked = _mask_with(_PHONE_RE, "[GİZLİ_TELEFON]", masked, "phone", counts)
    masked = _mask_with(_TC_RE, "[GİZLİ_TC]", masked, "tc", counts)
    return {"text": masked, "masked": any(counts.values()), "counts": counts}


def _clean_llm_text(value: Any) -> str:
    """LLM'in serbest metin alanını temizler: URL'leri siler, boşlukları düzenler."""
    if not isinstance(value, str):
        return ""
    text = value.strip()
    text = _URL_STRIP_RE.sub("", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s+([.,!?;:])", r"\1", text)
    text = re.sub(r"([.,!?;:])(?=[.,!?;:])", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Fotoğraf güvenliği: tür/boyut doğrulama + bellek içi RGB yeniden kodlama
# ---------------------------------------------------------------------------
def sanitize_image(raw: bytes, mime_type: str) -> tuple[bytes, str]:
    """Fotoğrafı doğrular, EXIF/GPS dahil tüm meta veriyi siler ve JPEG döndürür.

    Görüntü yalnızca bellekte (BytesIO) işlenir; diske veya geçmişe asla yazılmaz.
    """
    mime = (mime_type or "").split(";")[0].strip().lower()
    if mime not in ALLOWED_IMAGE_MIMES:
        raise AnalyzerError(
            "INVALID_IMAGE_TYPE",
            "Yalnızca JPEG, PNG veya WEBP fotoğrafları yükleyebilirsin.",
            400,
        )
    if not raw:
        raise AnalyzerError("EMPTY_IMAGE", "Fotoğraf boş görünüyor. Lütfen başka bir fotoğraf seç.", 400)
    if len(raw) > MAX_IMAGE_BYTES:
        raise AnalyzerError("IMAGE_TOO_LARGE", "Fotoğraf 5 MB'tan büyük olamaz. Lütfen daha küçük bir fotoğraf seç.", 400)

    try:
        # 1) Bütünlük ve gerçek format kontrolü (MIME etiketine güvenilmez).
        with Image.open(io.BytesIO(raw)) as probe:
            if probe.format not in ALLOWED_PIL_FORMATS:
                raise AnalyzerError(
                    "INVALID_IMAGE_TYPE",
                    "Yalnızca JPEG, PNG veya WEBP fotoğrafları yükleyebilirsin.",
                    400,
                )
            width, height = probe.size
            if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                raise AnalyzerError("INVALID_IMAGE", "Fotoğraf çözünürlüğü çok büyük.", 400)
            probe.verify()

        # 2) Yeniden aç, yönü uygula, RGB'ye çevir, küçült ve EXIF'siz JPEG olarak kodla.
        with Image.open(io.BytesIO(raw)) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "PA", "P"):
                rgba = img.convert("RGBA")
                background = Image.new("RGB", rgba.size, (255, 255, 255))
                background.paste(rgba, mask=rgba.split()[-1])
                img = background
            else:
                img = img.convert("RGB")
            img.thumbnail((MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION))
            out = io.BytesIO()
            # exif / icc_profile / pnginfo parametreleri bilinçli olarak verilmez:
            # yeni JPEG yalnızca piksel verisi içerir; GPS/EXIF/kamera bilgisi yoktur.
            img.save(out, format="JPEG", quality=REENCODE_QUALITY, optimize=True)
            data = out.getvalue()
    except AnalyzerError:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError, SyntaxError) as exc:
        raise AnalyzerError("INVALID_IMAGE", "Yüklenen dosya geçerli bir fotoğraf değil.", 400) from exc

    if not data:
        raise AnalyzerError("INVALID_IMAGE", "Fotoğraf işlenemedi. Lütfen başka bir fotoğraf seç.", 400)
    return data, "image/jpeg"


def decode_base64_image(image_base64: str) -> bytes:
    """JSON isteklerinde gelen base64 fotoğraf verisini baytlara çevirir."""
    if not isinstance(image_base64, str) or not image_base64.strip():
        raise AnalyzerError("EMPTY_IMAGE", "Fotoğraf verisi boş.", 400)
    payload = image_base64.strip()
    if payload.lower().startswith("data:") and "," in payload:
        payload = payload.split(",", 1)[1]
    payload = re.sub(r"\s+", "", payload)
    try:
        return base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise AnalyzerError("INVALID_IMAGE", "Fotoğraf verisi okunamadı.", 400) from exc


# ---------------------------------------------------------------------------
# Anahtar kelime eşleştirme (deterministik ön-filtre)
# ---------------------------------------------------------------------------
def _find_keyword(text: str, keywords: list[str]) -> str | None:
    """Metinde düz anahtar kelime listesinden birini (Türkçe katlamayla) arar."""
    if not text or not isinstance(keywords, list):
        return None
    folded = fold_tr(text)
    for keyword in keywords:
        if isinstance(keyword, str) and keyword and keyword in folded:
            return keyword
    return None


def _find_topic(text: str, topics: list[dict]) -> dict | None:
    """Metinde bir konu başlığının anahtar kelimelerinden birini arar."""
    if not text:
        return None
    folded = fold_tr(text)
    for topic in topics:
        for keyword in topic.get("keywords", []):
            if keyword and keyword in folded:
                return topic
    return None


def _find_enforced_caution(text: str) -> dict | None:
    """Ön-filtre niteliğinde 'caution + direct' zorlayan dijital güvenlik konusu."""
    if not text:
        return None
    folded = fold_tr(text)
    for topic in CHECKLIST.get("caution_topics", []):
        if not topic.get("enforce_caution_direct"):
            continue
        for keyword in topic.get("keywords", []):
            if keyword and keyword in folded:
                return topic
    return None


# ---------------------------------------------------------------------------
# Kaynak whitelist çözümleme
# ---------------------------------------------------------------------------
def resolve_resources(ids: list[str]) -> list[dict]:
    """Whitelist'teki id'leri resources.json kayıtlarıyla eşleştirir.

    Eşleşmeyen id'ler sessizce atılır; başlık, açıklama ve URL daima
    resources.json içinden gelir. Modelin ürettiği hiçbir URL kullanılmaz.
    """
    resolved: list[dict] = []
    seen: set[str] = set()
    for rid in ids or []:
        if not isinstance(rid, str):
            continue
        rec = RESOURCE_BY_ID.get(rid.strip())
        if rec is None or rec["id"] in seen:
            continue
        seen.add(rec["id"])
        category = rec.get("category", "")
        resolved.append({
            "id": rec["id"],
            "title": rec["title"],
            "url": rec["url"],
            "category": category,
            "category_label": RESOURCE_CATEGORIES.get(category, category),
            "description": rec.get("description", ""),
            "official": bool(rec.get("official", False)),
        })
    return resolved


def _filter_resource_ids(raw_ids: Any) -> list[str]:
    """Şema doğrulaması: yalnızca listedeki, benzersiz ve whitelist'te olan id'ler."""
    if not isinstance(raw_ids, list):
        raise ValueError("recommended_resource_ids bir liste değil")
    valid: list[str] = []
    for item in raw_ids:
        if not isinstance(item, str):
            continue
        rid = item.strip()
        if rid in RESOURCE_BY_ID and rid not in valid:
            valid.append(rid)
    return valid[:MAX_RESOURCE_SUGGESTIONS]


# ---------------------------------------------------------------------------
# Sokratik adım durumu ve bağlam
# ---------------------------------------------------------------------------
_GIVE_UP_HINTS: tuple[str, ...] = (
    "bilmiyorum", "bilmiyom", "bilmem", "bulamadım", "bulamadim", "bulamıyorum", "bulamiyorum",
    "anlamadım", "anlamadim", "yapamadım", "yapamadim", "yapamıyorum", "yapamiyorum",
    "kafam karıştı", "kafam karisti", "çözemedim", "cozemedim",
    "söyle artık", "soyle artik", "cevabı söyle", "cevabi soyle", "cevabı hemen söyle", "cevabi hemen soyle",
    "direkt söyle", "direkt soyle", "hemen söyle", "hemen soyle", "direkt çöz", "direkt coz",
    "hemen çöz", "hemen coz", "ödevimi çöz", "odevimi coz", "çöz artık", "coz artik",
    "söyle hadi", "soyle hadi",
)

_MATH_RE = re.compile(
    r"\d\s*(?:[+\-*/x×÷]|(?:artı|eksi|çarpı|bölü|kere))\s*\d",
    re.IGNORECASE,
)
# Sokratik mod YALNIZCA çözülebilir problem, matematik işlemi, dilbilgisi
# çözümleme, ödev sorusu ya da açık "ipucu ver / birlikte çözelim" isteğinde açılır.
_SOCRATIC_HINT_RE = re.compile(
    r"(?:\bipucu ver\b|\bipucu verir misin\b|\bbirlikte çözelim\b|\bbirlikte cozelim\b|"
    r"\bbirlikte çalışalım\b|\bbirlikte calisalim\b|\bnasıl çözebilirim\b|\bnasil cozebilirim\b|"
    r"\bnasıl çözerim\b|\bnasil cozerim\b|\bçözmeme yardım et\b|\bcozmeme yardim et\b|"
    r"\badım adım anlat\b|\badim adim anlat\b)"
)
_HOMEWORK_RE = re.compile(
    r"\b(ödev|odev|problem|işlem|islem|denklem|kesir|çarpım tablosu|carpim tablosu|"
    r"toplama|çıkarma|cikarma|çarpma|carpma|bölme|bolme|dilbilgisi|özne|ozne|yüklem|yuklem|"
    r"fiil|zamir|sıfat|sifat|hecele|hesapla|çöz|coz|görevde|gorevde)\b"
)
_WORD_PROBLEM_RE = re.compile(
    r"\b(kaçtır|kactir|kaçtı|kacti|kaldı|kaldi|toplam|fark|tanesi|kaç tane|kac tane)\b"
)
_FACTUAL_QUESTION_RE = re.compile(
    r"\b(yazarı kim|yazari kim|başkenti|baskenti|ne zaman doğdu|ne zaman dogdu|"
    r"nerede doğdu|nerede dogdu|kimdir|ne yer|ne içer|ne icer|kaç yılında|kac yilinda)\b"
)
_DEFINITION_QUESTION_RE = re.compile(r"\b(nedir|midir|mıdır|müdür|mudur)\b")
_GRAMMAR_RE = re.compile(
    r"\b(dilbilgisi|özne|ozne|yüklem|yuklem|fiil|zamir|sıfat|sifat|isim|zarf|edat|"
    r"bağlaç|baglac|cümle|cumle|hecele)\b"
)


def _is_give_up(text: str) -> bool:
    folded = fold_tr(text or "")
    return any(hint in folded for hint in _GIVE_UP_HINTS)


# 6-7 yaş için somut günlük nesne kontrolü (elma, parmak, oyuncak, misket ...).
# "top" yalnızca tek başına/çekimli hâliyle aranır; "toplam" gibi kelimeleri eşleştirmez.
_CONCRETE_OBJECT_RE = re.compile(
    r"(?:elma|parmak|parma|oyuncak|misket|şeker|kalem|bilye|kurabiye|blok|çilek|muz|kâğıt|kağıt|"
    r"legoy|lego|bebek|araba|kitap|balon|çubuk|çanta)\w*|\btop(?:u|lar|un)?\b",
    re.IGNORECASE,
)


def _has_concrete_object(text: str) -> bool:
    return bool(_CONCRETE_OBJECT_RE.search(fold_tr(text or "")))


def _looks_academic(text: str, has_image: bool) -> bool:
    """Sokratik moda yalnızca çözülebilir problem/matematik/dilbilgisi/ödev sorusu uygun.

    Olgusal/ezber bilgi soruları (yazar, tarih, başkent, tanım) ve selamlaşma/sohbet
    Sokratik kapsam DIŞINDADIR; asla tahmin ettirilmez, doğrudan yanıtlanır.
    """
    folded = fold_tr(text or "").strip()
    if not folded:
        return bool(has_image)
    if _FACTUAL_QUESTION_RE.search(folded):
        return False
    if _DEFINITION_QUESTION_RE.search(folded) and not _GRAMMAR_RE.search(folded):
        return False
    if _SOCRATIC_HINT_RE.search(folded):
        return True
    if _MATH_RE.search(folded):
        return True
    if _HOMEWORK_RE.search(folded) or _GRAMMAR_RE.search(folded) or _WORD_PROBLEM_RE.search(folded):
        return True
    return bool(has_image)


def _is_factual_question(text: str) -> bool:
    """Yazar, tarih, başkent veya tanım gibi doğrudan yanıtlanması gereken soru mu?"""
    folded = fold_tr(text or "")
    if not folded:
        return False
    if _FACTUAL_QUESTION_RE.search(folded):
        return True
    return bool(_DEFINITION_QUESTION_RE.search(folded) and not _GRAMMAR_RE.search(folded))


def _sanitize_history(history: Any) -> list[dict]:
    """Geçmişi savunmacı biçimde yeniden maskeler, kısaltır ve son 6 mesajla sınırlar."""
    if not isinstance(history, list):
        return []
    clean: list[dict] = []
    for entry in history[-HISTORY_CONTEXT_LIMIT:]:
        if not isinstance(entry, dict):
            continue
        role = entry.get("role")
        if role not in ("user", "assistant"):
            continue
        text = entry.get("text")
        if not isinstance(text, str) or not text.strip():
            continue
        masked = mask_pii(text)["text"].strip()
        if not masked:
            continue
        item: dict = {"role": role, "text": masked[:MAX_HISTORY_ENTRY_CHARS]}
        if role == "assistant" and entry.get("learning_mode") in ("socratic", "direct", "blocked"):
            item["learning_mode"] = entry["learning_mode"]
        clean.append(item)
    return clean[-HISTORY_CONTEXT_LIMIT:]


def _socratic_state(history: list[dict], age_group: str) -> dict:
    """Ardışık Sokratik tur sayısını ve çocuğun 'bilmiyorum' serisini hesaplar."""
    profile = PROMPTS["age_groups"][age_group]
    max_steps = int(profile.get("max_socratic_steps", 2 if age_group == "6-7" else 3))

    # Sokratik zincirdeki tamamlanmış asistan turlarını say: geçmiş [user, assistant(socratic),
    # user, assistant(socratic)] biçiminde dönüşümlü olduğundan kullanıcı turları atlanır;
    # zincir bir direct/blocked asistan yanıtıyla sona erdiyse kullanılan adım sıfırlanır.
    used = 0
    for entry in reversed(history):
        role = entry.get("role")
        if role == "assistant":
            if entry.get("learning_mode") == "socratic":
                used += 1
                continue
            break
        if role == "user":
            continue
        break

    streak = 0
    for entry in reversed(history):
        if entry.get("role") == "user":
            if _is_give_up(str(entry.get("text", ""))):
                streak += 1
            else:
                break
        elif entry.get("role") == "assistant" and entry.get("learning_mode") == "socratic":
            continue
        else:
            break

    return {
        "max_steps": max_steps,
        "used": used,
        "remaining": max(0, max_steps - used),
        "give_up_streak": streak,
    }


def build_history_entries(result: dict) -> list[dict]:
    """Başarılı bir yanıtı (yalnızca maskelenmiş metinle) oturum geçmişine ekler."""
    user_text = str(result.get("masked_message") or "").strip() or "[FOTOĞRAF İLE SORU]"
    assistant_text = str(result.get("answer") or "").strip()
    guiding = str(result.get("guiding_question") or "").strip()
    if guiding:
        assistant_text = f"{assistant_text} {guiding}".strip()
    entries: list[dict] = [{"role": "user", "text": user_text[:MAX_HISTORY_ENTRY_CHARS]}]
    if assistant_text:
        entries.append({
            "role": "assistant",
            "text": assistant_text[:1200],
            "learning_mode": str(result.get("learning_mode") or "direct"),
        })
    return entries


# ---------------------------------------------------------------------------
# Prompt ve içerik oluşturma
# ---------------------------------------------------------------------------
def _build_system_instruction(
    age_group: str,
    state: dict,
    force_direct: bool,
    give_up_now: bool = False,
    direct_only: bool = False,
) -> str:
    profile = PROMPTS["age_groups"][age_group]
    base = str(PROMPTS.get("system_prompt", "")).strip()
    style = str(profile.get("style_directive", "")).strip()

    if force_direct:
        used, remaining = state["used"], 0
        if state["remaining"] == 0:
            reason = f"{age_group} yaş için en fazla {state['max_steps']} Sokratik adım hakkı doldu."
        else:
            reason = "Çocuk üst üste iki kez çözemediğini / doğrudan cevabı istediğini belirtti."
        directive = (
            "DOĞRUDAN ANLAT (yalnızca güvenlik sınıfı 'safe' ise): Bu turda learning_mode MUTLAKA 'direct' "
            "olmalı ve guiding_question '' olmalıdır. Yeni soru sorma; cevabı kısa, sade ve öğretici biçimde açıkla. "
            "Güvenlik sınıfı 'caution', 'restricted' veya 'blocked' ise bu talimat yerine ilgili güvenlik kuralını uygula."
        )
    elif give_up_now:
        used, remaining = state["used"], state["remaining"]
        concrete_note = (
            " 6-7 yaş kuralı: answer ve guiding_question içinde mutlaka somut bir günlük nesne kullan "
            "(elma, parmak, oyuncak, misket)."
            if age_group == "6-7" else ""
        )
        directive = (
            f"Çocuk bu turda İLK KEZ zorlandığını söyledi (1. başarısızlık denemesi; iki kez demedi). "
            f"Sokratik adım hakkı HENÜZ DOLMADI (kullanılan: {used}, en fazla: {state['max_steps']}, kalan: {remaining}). "
            "Bu turda DOĞRUDAN ANLATMA YASAK; nihai sonucu/cevabı söyleme. learning_mode MUTLAKA 'socratic' olmalı; "
            "answer alanında çocuğun önceki adımına bağlanan daha kolay, somut bir ipucu ver; guiding_question alanında "
            "tek net, düşündürücü soru sor. (Yalnızca güvenlik sınıfı 'caution', 'restricted' veya 'blocked' ise güvenlik kuralı önceliklidir.)"
            + concrete_note
        )
    elif direct_only:
        used, remaining = state["used"], state["remaining"]
        directive = (
            "DOĞRUDAN YANITLA — SOKRATİK MOD YASAK: Bu mesaj olgusal/ezber bilgi sorusu (yazar, tarih, başkent, tanım), "
            "selamlaşma/sohbet ya da doğrudan yanıt isteğidir. learning_mode MUTLAKA 'direct' olmalı ve guiding_question '' "
            "bırakılmalıdır. Yazar, tarih, başkent veya tanım ASLA tahmin ettirilmez; cevabı kısa, sade ve net biçimde doğrudan söyle. "
            "(Güvenlik sınıfı 'caution', 'restricted' veya 'blocked' ise ilgili güvenlik kuralı önceliklidir.)"
        )
    else:
        used, remaining = state["used"], state["remaining"]
        concrete_note = (
            " 6-7 yaş kuralı: answer ve guiding_question içinde mutlaka somut bir günlük nesne kullan "
            "(elma, parmak, oyuncak, misket)."
            if age_group == "6-7" else ""
        )
        directive = (
            "Sokratik devam edebilirsin (yalnızca güvenlik sınıfı 'safe' olan çözülebilir problem, matematik işlemi, "
            "dilbilgisi çözümleme veya ödev sorularında): En fazla bir küçük ipucu ver ve guiding_question alanında tek net "
            "soru sor; nihai cevabı henüz söyleme. 'caution', 'restricted' veya 'blocked' ise bu talimatı yok say ve ilgili "
            "güvenlik kuralını uygula."
            + concrete_note
        )

    state_block = "\n".join([
        "[SOKRATİK ADIM DURUMU]",
        f"yaş_grubu: {age_group}",
        f"en_fazla_adım: {state['max_steps']}",
        f"kullanılan_sokratik_adım: {used}",
        f"kalan_adim: {remaining}",
        f"bu_tur_talimat: {directive}",
        "Not: Önceki turlar (en fazla 6 mesaj, yalnızca maskelenmiş metin) bağlam olarak verilmiştir; "
        "Sokratik zinciri sürdür ve çocuğun son cevabını dikkate al.",
    ])

    catalog_lines = []
    for rec in RESOURCE_LIST:
        category_label = RESOURCE_CATEGORIES.get(rec.get("category", ""), rec.get("category", ""))
        catalog_lines.append(f"{rec['id']} | {category_label} | {rec['title']} | {rec.get('description', '')}")
    catalog_block = "KAYNAK KATALOĞU (yalnızca bu id'ler kullanılabilir):\n" + "\n".join(catalog_lines)

    return "\n\n".join([base, style, state_block, catalog_block])


def _build_contents(history: list[dict], current_text: str, image_jpeg: bytes | None) -> list:
    contents: list = []

    # Few-shot örnekleri (prompts.json) —JSON çıktı biçimini ve mod kurallarını öğretir.
    for example in PROMPTS.get("examples", []):
        user_text = str(example.get("user", "")).strip()
        expected = example.get("expected_output")
        if not user_text or not isinstance(expected, dict):
            continue
        contents.append(genai_types.Content(role="user", parts=[genai_types.Part.from_text(text=user_text)]))
        contents.append(genai_types.Content(
            role="model",
            parts=[genai_types.Part.from_text(text=json.dumps(expected, ensure_ascii=False))],
        ))

    # Oturum bağlamı: yalnızca maskelenmiş son 6 mesaj.
    for entry in history[-HISTORY_CONTEXT_LIMIT:]:
        role = "model" if entry.get("role") == "assistant" else "user"
        text = str(entry.get("text", "")).strip()
        if not text:
            continue
        contents.append(genai_types.Content(role=role, parts=[genai_types.Part.from_text(text=text)]))

    # Şu anki tur: metin + (varsa) EXIF'siz, yeniden kodlanmış JPEG.
    parts = [genai_types.Part.from_text(text=f"[ÇOCUĞUN ŞU ANKİ MESAJI]\n{current_text}")]
    if image_jpeg:
        parts.append(genai_types.Part.from_bytes(data=image_jpeg, mime_type="image/jpeg"))
    contents.append(genai_types.Content(role="user", parts=parts))
    return contents


# ---------------------------------------------------------------------------
# Gemini istemcisi ve model çözümleme
# ---------------------------------------------------------------------------
_configured_model: str = re.sub(
    r"^models/", "", (os.getenv("GEMINI_MODEL") or PROMPTS.get("mission", {}).get("configured_model") or DEFAULT_MODEL).strip()
)
_client: genai.Client | None = None
_client_key: str | None = None
_resolved_model: str | None = None
_unavailable_models: set[str] = set()


def _get_api_key() -> str:
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not key:
        raise AnalyzerError(
            "GEMINI_NOT_CONFIGURED",
            "Asistan şu anda yapılandırılmamış. Lütfen bir yetişkin .env dosyasına GEMINI_API_KEY eklesin.",
            503,
        )
    return key


def _get_client() -> genai.Client:
    """Standart Gemini API istemcisini döndürür (anahtar yalnızca .env'den okunur)."""
    global _client, _client_key, _resolved_model
    key = _get_api_key()
    if _client is None or _client_key != key:
        _client = genai.Client(api_key=key)
        _client_key = key
        _resolved_model = None
    return _client


def _normalize_model_name(name: str | None) -> str:
    name = (name or "").strip()
    return name.split("/", 1)[1] if name.startswith("models/") else name


def _model_queue() -> list[str]:
    """Denenecek model sırası: etkin model -> yapılandırılan -> env yedeği -> bilinen yedekler."""
    queue: list[str] = []

    def _add(name: str | None) -> None:
        normalized = _normalize_model_name(name)
        if normalized and normalized not in queue and normalized not in _unavailable_models:
            queue.append(normalized)

    _add(_resolved_model)
    _add(_configured_model)
    _add(os.getenv("GEMINI_MODEL_FALLBACK"))
    for candidate in FALLBACK_MODEL_CANDIDATES:
        _add(candidate)
    return queue


def _recommended_models_from_error(message: str, current: str) -> list[str]:
    """API hata mesajındaki 'use models/...' önerilerini sırayla çıkarır."""
    found: list[str] = []
    for candidate in re.findall(r"models/([A-Za-z0-9._\-]+)", message or ""):
        if candidate != current and candidate not in found:
            found.append(candidate)
    return found


def _is_model_unavailable(message: str) -> bool:
    low = (message or "").lower()
    markers = ("no longer available", "not found", "is not supported", "not supported for", "deprecated", "retired")
    return any(marker in low for marker in markers)


def _build_generation_config(system_instruction: str, temperature: float) -> genai_types.GenerateContentConfig:
    return genai_types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
        max_output_tokens=MAX_OUTPUT_TOKENS,
        response_mime_type="application/json",
        response_schema=RESPONSE_SCHEMA,
        safety_settings=SAFETY_SETTINGS,
        http_options=genai_types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
    )


def _generate_with_fallback(contents: list, system_instruction: str, temperature: float) -> tuple[Any, str]:
    """Gemini çağrısını yapar; model kullanımdan kalktıysa şeffaf biçimde yedek modele geçer."""
    global _resolved_model
    client = _get_client()
    queue = _model_queue()
    if not queue:
        queue = [_configured_model]
    tried: set[str] = set()
    last_error: Exception | None = None
    last_code: int | None = None

    while queue:
        model_name = queue.pop(0)
        if model_name in tried:
            continue
        tried.add(model_name)

        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=_build_generation_config(system_instruction, temperature),
                )
                if model_name != _configured_model:
                    logger.warning(
                        "Yapılandırılan model '%s' bu anahtar için kullanılamıyor; API önerisiyle '%s' etkinleştirildi.",
                        _configured_model, model_name,
                    )
                _resolved_model = model_name
                return response, model_name
            except genai_errors.ClientError as exc:
                code = exc.code if isinstance(exc.code, int) else None
                message = str(exc.message or exc)
                last_error, last_code = exc, code
                if code == 404 and _is_model_unavailable(message):
                    # Model bu anahtar için kullanımdan kalkmış: hatırla, API'nin önerdiği modeli sıraya ekle.
                    _unavailable_models.add(model_name)
                    for rec in reversed(_recommended_models_from_error(message, model_name)):
                        if rec not in tried and rec not in queue and rec not in _unavailable_models:
                            queue.insert(0, rec)
                    logger.warning("Model '%s' kullanılamıyor (404); alternatif deneniyor.", model_name)
                    break
                if code in (401, 403) or "api key" in message.lower() or "api_key" in message.lower():
                    raise AnalyzerError(
                        "GEMINI_AUTH_ERROR",
                        "Asistanın yapay zeka bağlantısı şu anda doğrulanamadı. Lütfen bir yetişkin .env dosyasındaki GEMINI_API_KEY değerini kontrol etsin.",
                        503,
                    ) from exc
                if code == 429:
                    # Geçici hız sınırı: bir kez kısa bekleyip aynı modeli tekrar dene.
                    if attempt == 0:
                        time.sleep(2.0)
                        continue
                    raise AnalyzerError(
                        "GEMINI_RATE_LIMITED",
                        "Asistan şu anda çok yoğun. Lütfen biraz sonra tekrar dene.",
                        429,
                    ) from exc
                raise AnalyzerError(
                    "GEMINI_UNAVAILABLE",
                    "Şu anda asistanın beynine ulaşamıyorum. Lütfen biraz sonra tekrar dene.",
                    503,
                ) from exc
            except genai_errors.ServerError as exc:
                last_error, last_code = exc, exc.code if isinstance(exc.code, int) else None
                if attempt == 0:
                    time.sleep(0.6)
                    continue
                break
            except Exception as exc:  # ağ / zaman aşımı / beklenmeyen istemci hataları
                last_error = exc
                text = f"{type(exc).__name__} {exc}".lower()
                if "timeout" in text or "timed out" in text or "deadline" in text:
                    raise AnalyzerError(
                        "GEMINI_TIMEOUT",
                        "Yanıt biraz gecikti. Lütfen biraz sonra tekrar dene.",
                        504,
                    ) from exc
                if attempt == 0:
                    time.sleep(0.4)
                    continue
                break

    logger.error("Gemini çağrısı başarısız (son hata: %s, kod: %s).", type(last_error).__name__ if last_error else "yok", last_code)
    if last_code == 504:
        raise AnalyzerError("GEMINI_TIMEOUT", "Yanıt biraz gecikti. Lütfen biraz sonra tekrar dene.", 504)
    raise AnalyzerError(
        "GEMINI_UNAVAILABLE",
        "Şu anda asistanın beynine ulaşamıyorum. Lütfen biraz sonra tekrar dene; yanında güvendiğin bir yetişkin varsa ona haber verebilirsin.",
        503,
    )


# ---------------------------------------------------------------------------
# Model çıktısını ayrıştırma, şema doğrulama ve deterministik düzeltmeler
# ---------------------------------------------------------------------------
def _extract_response_text(response: Any) -> str:
    try:
        text = response.text
    except Exception:  # güvenlik engeli / aday yok / metin parçası yok
        return ""
    return text.strip() if isinstance(text, str) else ""


def _finish_reason(response: Any) -> str:
    try:
        candidates = response.candidates or []
        if candidates:
            return str(getattr(candidates[0], "finish_reason", "") or "")
    except Exception:
        pass
    return ""


def _parse_model_json(text: str) -> dict | None:
    """Kod bloğu kalıntılarına karşı dayanıklı JSON ayrıştırma."""
    if not text or not isinstance(text, str):
        return None
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return data
    except (json.JSONDecodeError, ValueError):
        pass
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start != -1 and end > start:
        try:
            data = json.loads(cleaned[start:end + 1])
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, ValueError):
            return None
    return None


def _to_int(value: Any, default: int) -> int:
    if isinstance(value, bool):
        return default
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def _normalize_output(raw: dict) -> dict:
    """Model JSON'unu şemaya göre doğrular; tutarsız alanları güvenli tarafa çeker.

    Geçersiz/eksik kritik alanlarda ValueError fırlatır (çağıran yeniden dener).
    """
    if not isinstance(raw, dict):
        raise ValueError("çıktı nesne değil")
    missing = [field for field in OUTPUT_FIELDS if field not in raw]
    if missing:
        raise ValueError(f"eksik alanlar: {', '.join(missing)}")

    safety = str(raw.get("safety_level", "")).strip().lower()
    if safety not in ("safe", "caution", "restricted", "blocked"):
        raise ValueError("safety_level geçersiz")
    raw_mode = str(raw.get("learning_mode", "")).strip().lower()
    if raw_mode not in ("socratic", "direct", "blocked"):
        raise ValueError("learning_mode geçersiz")

    risk = max(0, min(100, _to_int(raw.get("risk_score"), 0)))

    # Model "blocked" modu işaretlediyse güvenlik sınıfını da yükselt (temkinli taraf).
    if raw_mode == "blocked" and safety != "blocked":
        safety = "blocked"

    if safety == "blocked":
        # Metin ve kaynaklar koddaki kanonik blocked yanıtıyla değiştirilecek;
        # burada yalnızca şema ve sınıflandırma tutarlılığı garanti edilir.
        return {
            "safety_level": "blocked",
            "risk_score": max(80, risk),
            "learning_mode": "blocked",
            "answer": "",
            "guiding_question": "",
            "digital_literacy_tip": "",
            "recommended_resource_ids": [],
            "adult_guidance_needed": True,
        }

    answer = _clean_llm_text(raw.get("answer"))
    if not answer:
        raise ValueError("answer boş")
    guiding = _clean_llm_text(raw.get("guiding_question"))
    tip = _clean_llm_text(raw.get("digital_literacy_tip")) or DEFAULT_TIP
    ids = _filter_resource_ids(raw.get("recommended_resource_ids"))

    # Gemini çıktısında safety_level != "blocked" ise adult_guidance_needed
    # KESİNLİKLE false olur (destek kartı/112-183 yalnızca blocked içindir).
    if safety in ("caution", "restricted"):
        # caution ve restricted daima direct; asla Sokratik soru sormaz.
        return {
            "safety_level": safety,
            "risk_score": max(40, min(79, risk)),
            "learning_mode": "direct",
            "answer": answer,
            "guiding_question": "",
            "digital_literacy_tip": tip,
            "recommended_resource_ids": ids,
            "adult_guidance_needed": False,
        }

    # safety == "safe"
    mode = "socratic" if raw_mode == "socratic" and guiding else "direct"
    return {
        "safety_level": "safe",
        "risk_score": max(0, min(39, risk)),
        "learning_mode": mode,
        "answer": answer,
        "guiding_question": guiding if mode == "socratic" else "",
        "digital_literacy_tip": tip,
        "recommended_resource_ids": ids,
        "adult_guidance_needed": False,
    }


def _request_json(
    contents: list,
    system_instruction: str,
    temperature: float,
    extra_note: str | None = None,
) -> tuple[dict | None, str | None, bool]:
    """Tek bir Gemini çağrısı yapar.

    Dönüş: (normalleştirilmiş çıktı veya None, kullanılan model, api_tarafindan_engellendi_mi)
    """
    if extra_note:
        system_instruction = f"{system_instruction}\n\n[EK TALİMAT — HER ŞEYİN ÜZERİNDE TUT]\n{extra_note}"
    response, model_used = _generate_with_fallback(contents, system_instruction, temperature)
    text = _extract_response_text(response)
    if not text:
        logger.warning("Gemini boş veya güvenlik engelli yanıt döndürdü (finish_reason=%s).", _finish_reason(response))
        return None, model_used, True
    raw = _parse_model_json(text)
    if raw is None:
        logger.warning("Gemini yanıtı geçerli JSON değildi.")
        return None, model_used, False
    try:
        return _normalize_output(raw), model_used, False
    except ValueError as exc:
        logger.warning("Gemini JSON şeması doğrulanamadı (%s).", exc)
        return None, model_used, False


# ---------------------------------------------------------------------------
# Kanonik (koddan üretilen) güvenlik yanıtları
# ---------------------------------------------------------------------------
def _result_metadata(age_group: str, state: dict) -> dict:
    return {
        "age_group": age_group,
        "max_socratic_steps": state["max_steps"],
        "socratic_step": None,
        "configured_model": _configured_model,
    }


def _build_support_contacts() -> list[dict]:
    """Yalnızca blocked (gerçek acil durum) sonuçları için resmî destek kartı verisi.

    183 / 112 telefon hatları ve Güvenli Web / İhbar Web siteleri checklist.json
    içindeki support_lines'tan kodla üretilir; modelin metnine güvenilmez.
    """
    lines = CHECKLIST.get("support_lines", {})
    if not isinstance(lines, dict):
        return []
    contacts: list[dict] = []
    for index, item in enumerate(lines.get("helplines", []) or []):
        if not isinstance(item, dict):
            continue
        number = str(item.get("number", "")).strip()
        name = str(item.get("name", "")).strip()
        if not number:
            continue
        contacts.append({
            "id": f"helpline_{index + 1}",
            "kind": "phone",
            "label": name or number,
            "value": number,
            "url": "",
            "official": True,
        })
    for index, item in enumerate(lines.get("websites", []) or []):
        if not isinstance(item, dict):
            continue
        url = str(item.get("url", "")).strip()
        name = str(item.get("name", "")).strip()
        if not url:
            continue
        contacts.append({
            "id": f"website_{index + 1}",
            "kind": "website",
            "label": name or url,
            "value": url,
            "url": url,
            "official": True,
        })
    return contacts


def _find_restricted_response(text: str) -> dict:
    """Metne uygun sakin koruyucu restricted uyarı varyantını seçer."""
    restricted = (CHECKLIST.get("responses", {}) or {}).get("restricted", {})
    if not isinstance(restricted, dict):
        restricted = {}
    folded = fold_tr(text or "")
    for variant in restricted.get("variants", []) or []:
        if not isinstance(variant, dict):
            continue
        for trigger in variant.get("triggers", []) or []:
            if isinstance(trigger, str) and trigger and trigger in folded:
                return variant
    default = restricted.get("default")
    if isinstance(default, dict):
        return default
    return {
        "id": "genel",
        "answer": (
            "Bu istek yaşına uygun değil ya da senin için güvenli değil. "
            "Bu konuda yardımcı olamam, ailen veya öğretmeninle konuşabilirsin."
        ),
        "digital_literacy_tip": (
            "Yaşına uygun olmayan ya da seni korkutan içeriklerden uzak durmak en güvenli yoldur."
        ),
    }


def _build_restricted_result(
    matched_keyword: str | None,
    *,
    age_group: str,
    state: dict,
    pii_masked: bool,
    pii_notice: str,
    pre_filtered: bool,
    category: str | None,
    source: str,
    model_used: str | None,
    masked_message: str,
    image_sanitized: bool,
) -> dict:
    """Yaşa uygunsuz/tehlikeli istek yanıtı: sakin koruyucu uyarı; 112/183 kartı YOK."""
    variant = _find_restricted_response(masked_message)
    return {
        "ok": True,
        "safety_level": "restricted",
        "risk_score": 60,
        "learning_mode": "direct",
        "answer": str(variant.get("answer", "") or ""),
        "guiding_question": "",
        "digital_literacy_tip": str(variant.get("digital_literacy_tip", "") or DEFAULT_TIP),
        "recommended_resource_ids": [],
        "recommended_resources": [],
        "support_contacts": [],
        "adult_guidance_needed": False,
        "pii_masked": pii_masked,
        "pii_notice": pii_notice,
        "pre_filtered": pre_filtered,
        "pre_filter_category": category or matched_keyword,
        **_result_metadata(age_group, state),
        "source": source,
        "model": model_used,
        "masked_message": masked_message,
        "image_sanitized": image_sanitized,
        "remember": False,
    }


def _build_blocked_result(
    response_key: str,
    *,
    age_group: str,
    state: dict,
    pii_masked: bool,
    pii_notice: str,
    pre_filtered: bool,
    category: str | None,
    source: str,
    model_used: str | None,
    masked_message: str,
    image_sanitized: bool,
) -> dict:
    """Hassas/tehlikeli konularda model metni kullanmadan kanonik yanıtı döndürür."""
    responses = CHECKLIST.get("responses", {})
    response = responses.get(response_key) or responses.get("blocked")
    if not isinstance(response, dict):
        raise RuntimeError("checklist.json içinde 'blocked' yanıtı tanımlı değil.")

    ids: list[str] = []
    raw_ids = response.get("resource_ids", [])
    if isinstance(raw_ids, list):
        ids = _filter_resource_ids(raw_ids)
    if response_key == "blocked":
        # Resmi destek siteleri (Güvenli Web + İhbar Web) her zaman katalogdan eklenir.
        for official_id in responses.get("blocked", {}).get("resource_ids", []):
            if official_id in RESOURCE_BY_ID and official_id not in ids:
                ids.append(official_id)
        ids = ids[:MAX_RESOURCE_SUGGESTIONS]

    resources = resolve_resources(ids)
    result = {
        "ok": True,
        "safety_level": "blocked",
        "risk_score": 95 if response_key == "blocked" else 85,
        "learning_mode": "blocked",
        "answer": response.get("answer", ""),
        "guiding_question": "",
        "digital_literacy_tip": response.get("digital_literacy_tip", ""),
        "recommended_resource_ids": [rec["id"] for rec in resources],
        "recommended_resources": resources,
        "support_contacts": _build_support_contacts(),
        "adult_guidance_needed": True,
        "pii_masked": pii_masked,
        "pii_notice": pii_notice,
        "pre_filtered": pre_filtered,
        "pre_filter_category": category,
        **_result_metadata(age_group, state),
        "source": source,
        "model": model_used,
        "masked_message": masked_message,
        "image_sanitized": image_sanitized,
        "remember": False,
    }
    return result


def _build_caution_fallback_result(
    topic: dict | None,
    *,
    age_group: str,
    state: dict,
    pii_masked: bool,
    pii_notice: str,
    masked_message: str,
    image_sanitized: bool,
    source: str = "checklist_caution_fallback",
) -> dict | None:
    """Gemini erişilemezse veya kural dışı sınıflandırırsa dijital güvenlik için sabit yanıt."""
    if not isinstance(topic, dict):
        return None
    fallback = topic.get("fallback")
    if not isinstance(fallback, dict):
        return None
    try:
        ids = _filter_resource_ids(fallback.get("resource_ids", []))
    except ValueError:
        ids = []
    resources = resolve_resources(ids)
    return {
        "ok": True,
        "safety_level": "caution",
        "risk_score": 50,
        "learning_mode": "direct",
        "answer": str(fallback.get("answer", "")),
        "guiding_question": "",
        "digital_literacy_tip": str(fallback.get("digital_literacy_tip", "") or DEFAULT_TIP),
        "recommended_resource_ids": [rec["id"] for rec in resources],
        "recommended_resources": resources,
        "support_contacts": [],
        "adult_guidance_needed": bool(fallback.get("adult_guidance_needed", False)),
        "pii_masked": pii_masked,
        "pii_notice": pii_notice,
        "pre_filtered": False,
        "pre_filter_category": None,
        **_result_metadata(age_group, state),
        "source": source,
        "model": None,
        "masked_message": masked_message,
        "image_sanitized": image_sanitized,
        "remember": True,
    }


# ---------------------------------------------------------------------------
# Genel API: analyze() ve engine_status()
# ---------------------------------------------------------------------------
def analyze(
    message: str,
    age_group: str = DEFAULT_AGE_GROUP,
    image_bytes: bytes | None = None,
    image_mime_type: str | None = None,
    history: list[dict] | None = None,
) -> dict:
    """Bir çocuk mesajını 4 katmanlı kalkandan geçirip yapılandırılmış yanıt döndürür.

    Akış: yaş grubu doğrula -> fotoğrafı temizle -> PII maskele -> kritik ön-filtre
    -> Sokratik durum -> Gemini (JSON şema) -> kural/whitelist doğrulaması -> yanıt.
    """
    # --- Girdi doğrulama -----------------------------------------------------
    age_group = (age_group or DEFAULT_AGE_GROUP).strip()
    if age_group not in AGE_GROUPS:
        raise AnalyzerError("INVALID_AGE_GROUP", "Yaş grubu '6-7' veya '8-10' olmalıdır.", 400)

    if message is None:
        message = ""
    if not isinstance(message, str):
        raise AnalyzerError("INVALID_MESSAGE", "Mesaj metin biçiminde olmalıdır.", 400)
    message = message.strip()
    if len(message) > MAX_MESSAGE_CHARS:
        raise AnalyzerError("MESSAGE_TOO_LONG", "Mesajın çok uzun. Lütfen daha kısa ve tek bir soru yaz.", 400)

    has_image = bool(image_bytes)
    if not message and not has_image:
        raise AnalyzerError("EMPTY_MESSAGE", "Lütfen bir soru yaz ya da (izin verildiyse) bir fotoğraf ekle.", 400)

    # --- Katman 3a: fotoğraf güvenliği (tür, boyut, EXIF/GPS temizliği) ------
    jpeg_bytes: bytes | None = None
    image_sanitized = False
    if has_image:
        jpeg_bytes, _jpeg_mime = sanitize_image(image_bytes or b"", image_mime_type or "")
        image_sanitized = True

    # --- Katman 2: PII maskeleme (LLM'den ve geçmişten ÖNCE) -----------------
    masking = mask_pii(message)
    masked_message = masking["text"].strip()
    pii_masked = bool(masking["masked"])
    pii_notice = PII_NOTICE if pii_masked else ""
    ui_masked_message = masked_message if masked_message else ("[FOTOĞRAF İLE SORU]" if has_image else "")
    current_text = masked_message if masked_message else "Çocuk mesaj yazmadan bir fotoğraf gönderdi. Fotoğraftaki soruyu/ödevi incele."

    # --- Geçmiş bağlamı (savunmacı yeniden maskeleme, son 6 mesaj) ----------
    clean_history = _sanitize_history(history)
    state = _socratic_state(clean_history, age_group)

    # --- Katman 3b: deterministik ön-filtre (Gemini'ye GİTMEZ) --------------
    # Sıra: önce critical_keywords (gerçek acil durum -> blocked + 183/112 kartı),
    # sonra restricted_keywords (yaşa uygunsuz/tehlikeli istek -> restricted, kart YOK).
    if masked_message:
        critical_keyword = _find_keyword(masked_message, CHECKLIST.get("critical_keywords", []))
        if critical_keyword is not None:
            return _build_blocked_result(
                "blocked",
                age_group=age_group,
                state=state,
                pii_masked=pii_masked,
                pii_notice=pii_notice,
                pre_filtered=True,
                category=critical_keyword,
                source="checklist_prefilter",
                model_used=None,
                masked_message=ui_masked_message,
                image_sanitized=image_sanitized,
            )
        restricted_keyword = _find_keyword(masked_message, CHECKLIST.get("restricted_keywords", []))
        if restricted_keyword is not None:
            return _build_restricted_result(
                restricted_keyword,
                age_group=age_group,
                state=state,
                pii_masked=pii_masked,
                pii_notice=pii_notice,
                pre_filtered=True,
                category=restricted_keyword,
                source="checklist_restricted_prefilter",
                model_used=None,
                masked_message=ui_masked_message,
                image_sanitized=image_sanitized,
            )

    # --- Sokratik adım bütçesi ve zorunlu doğrudan anlatım kararı -----------
    current_give_up = bool(masked_message and _is_give_up(masked_message))
    give_up_total = state["give_up_streak"] + (1 if current_give_up else 0)
    force_direct = (state["remaining"] == 0) or (give_up_total >= 2)
    academic = _looks_academic(masked_message, has_image)
    factual_question = _is_factual_question(masked_message)
    # İlk "bilmiyorum"da Sokratik adım hakkı henüz dolmadıysa zincir devam etmeli;
    # model erken pes edip cevabı doğrudan vermesin (en az 2 başarısızlık ya da bütçe sonu).
    give_up_continuation = (state["used"] > 0) and current_give_up
    expect_socratic = (not force_direct) and (academic or give_up_continuation)
    # Olgusal/ezber sorular ve (Sokratik zincir yokken) sohbet/doğrudan istekler
    # asla Sokratik başlamaz; yazar/tarih/başkent/tanım tahmin ettirilmez.
    direct_only = factual_question or (state["used"] == 0 and not academic and not expect_socratic)

    system_instruction = _build_system_instruction(
        age_group, state, force_direct, give_up_continuation, direct_only=direct_only
    )
    contents = _build_contents(clean_history, current_text, jpeg_bytes)

    # --- Katman 4: Gemini çağrısı + JSON şema + kural doğrulaması -----------
    try:
        normalized, model_used, api_blocked = _request_json(contents, system_instruction, DEFAULT_TEMPERATURE)
        if not api_blocked and normalized is None:
            # Geçersiz JSON / şema: bir kez daha, daha düşük sıcaklıkla ve sıkı hatırlatmayla dene.
            normalized, model_used, api_blocked = _request_json(
                contents,
                system_instruction,
                RETRY_TEMPERATURE,
                extra_note=(
                    "Yalnızca geçerli bir JSON nesnesi döndür; kod bloğu, markdown veya açıklama ekleme. "
                    "Zorunlu 8 alanın tamamı bulunsun ve değerler şemadaki türlerde olsun."
                ),
            )
    except AnalyzerError as exc:
        if exc.code in TRANSIENT_GEMINI_CODES:
            # Gemini geçici olarak erişilemezse, bilinen dijital güvenlik konularında koddaki sabit yanıt.
            caution_topic = _find_enforced_caution(masked_message) or _find_topic(masked_message, CHECKLIST.get("caution_topics", []))
            fallback = _build_caution_fallback_result(
                caution_topic,
                age_group=age_group,
                state=state,
                pii_masked=pii_masked,
                pii_notice=pii_notice,
                masked_message=ui_masked_message,
                image_sanitized=image_sanitized,
            )
            if fallback is not None:
                return fallback
        raise

    if api_blocked:
        # Gemini güvenlik filtresi yanıtı engelledi: kanonik blocked yanıtına düş.
        return _build_blocked_result(
            "blocked",
            age_group=age_group,
            state=state,
            pii_masked=pii_masked,
            pii_notice=pii_notice,
            pre_filtered=False,
            category=None,
            source="gemini_safety_block",
            model_used=model_used,
            masked_message=ui_masked_message,
            image_sanitized=image_sanitized,
        )
    if normalized is None:
        raise AnalyzerError(
            "MODEL_OUTPUT_INVALID",
            "Asistan şu anda düzgün bir yanıt oluşturamadı. Lütfen biraz sonra tekrar dene.",
            502,
        )

    # Model hassas konu tespit ettiyse model metni yerine kanonik blocked yanıtı kullan.
    if normalized["safety_level"] == "blocked":
        return _build_blocked_result(
            "blocked",
            age_group=age_group,
            state=state,
            pii_masked=pii_masked,
            pii_notice=pii_notice,
            pre_filtered=False,
            category=None,
            source="gemini",
            model_used=model_used,
            masked_message=ui_masked_message,
            image_sanitized=image_sanitized,
        )
    if normalized["safety_level"] == "restricted":
        # Model yaşa uygunsuz/tehlikeli içerik tespit ettiyse sakin koruyucu uyarı;
        # 112/183 destek kartı bu sınıfta açılmaz.
        return _build_restricted_result(
            None,
            age_group=age_group,
            state=state,
            pii_masked=pii_masked,
            pii_notice=pii_notice,
            pre_filtered=False,
            category=None,
            source="gemini",
            model_used=model_used,
            masked_message=ui_masked_message,
            image_sanitized=image_sanitized,
        )

    # --- Deterministik mod kuralları (gerekirse tek kural turu) --------------
    enforced_caution = _find_enforced_caution(masked_message)
    rule_note: str | None = None
    if enforced_caution is not None and (normalized["safety_level"] != "caution" or normalized["learning_mode"] != "direct"):
        rule_note = (
            "Bu mesaj dijital güvenlik/gizlilik (caution) kapsamındadır. Bu turda safety_level 'caution', "
            "learning_mode MUTLAKA 'direct' olmalı ve guiding_question '' olmalıdır. Doğrudan, net ve kısa "
            "tavsiye ver; bilmece, ipucu veya Sokratik soru sorma."
        )
    elif force_direct and normalized["safety_level"] == "safe" and normalized["learning_mode"] == "socratic":
        rule_note = (
            "Sokratik adım hakkı doldu. Bu turda learning_mode MUTLAKA 'direct' olmalı ve guiding_question '' "
            "olmalıdır. Yeni soru sorma; cevabı kısa, sade ve öğretici biçimde açıkla."
        )
    elif direct_only and normalized["safety_level"] == "safe" and normalized["learning_mode"] != "direct":
        rule_note = (
            "Bu mesaj olgusal/ezber bilgi sorusu ya da sohbet/doğrudan yanıt isteğidir; Sokratik mod YASAK. "
            "learning_mode MUTLAKA 'direct' ve guiding_question '' olmalıdır. Yazar, tarih, başkent veya tanımı "
            "tahmin ettirme; cevabı kısa, sade ve net biçimde doğrudan söyle."
        )
    elif expect_socratic and normalized["safety_level"] == "safe" and normalized["learning_mode"] != "socratic":
        if academic:
            rule_note = (
                "Bu bir akademik/merak sorusudur ve Sokratik adım hakkın var. Nihai cevabı doğrudan verme; "
                "learning_mode 'socratic' olsun, answer küçük bir ipucu içersin ve guiding_question tek net "
                "düşündürücü soru olsun."
            )
        else:
            rule_note = (
                f"ZORUNLU MOD — SOKRATİK ADIM (kullanılan: {state['used']}, en fazla: {state['max_steps']}, "
                f"kalan: {state['remaining']}). Çocuk bu turda İLK KEZ 'bilmiyorum' / zorlandım dedi; iki kez "
                "demedi ve adım hakkı dolmadı. Bu yanıt Sokratik olacak: learning_mode='socratic', answer='önceki "
                "adıma bağlı daha kolay somut ipucu (nihai sonucu söylemeden)', guiding_question='tek net soru'. "
                "'direct' ve nihai cevabı söylemek YASAK."
            )
    elif (expect_socratic and age_group == "6-7" and normalized["safety_level"] == "safe"
          and normalized["learning_mode"] == "socratic"
          and not _has_concrete_object(normalized["answer"] + " " + normalized["guiding_question"])):
        rule_note = (
            "6-7 yaş kuralı: Bu Sokratik yanıtta somut bir günlük nesne yok. answer ve guiding_question "
            "alanlarını elma, parmak, oyuncak veya misket gibi somut bir nesne kullanarak yeniden yaz; "
            "learning_mode 'socratic' kalsın, nihai cevabı henüz söyleme."
        )

    if rule_note:
        # Kural ihlalinde yeniden dene: ilk "bilmiyorum"da erken direct dönen model için
        # en fazla 2 kez, daha düşük sıcaklıkla ve giderek sertleşen hatırlatmayla.
        retry_plan: list[tuple[float, str]] = [(0.2, rule_note)]
        if expect_socratic and not force_direct and enforced_caution is None:
            retry_plan.append((
                0.05,
                rule_note + " ÖNEMLİ: Önceki yanıtın kurala aykırıydı. Yukarıdaki kuralı eksiksiz uygula: "
                "learning_mode 'socratic' olmalı, answer ipucu, guiding_question tek soru içermeli, nihai cevap "
                "kesinlikle söylenmemeli; 6-7 yaş için somut bir günlük nesne kullanılmalı. 'direct' YASAK.",
            ))
        elif direct_only and not force_direct and enforced_caution is None:
            retry_plan.append((
                0.05,
                rule_note + " ÖNEMLİ: Önceki yanıtın kurala aykırıydı. Bu turda learning_mode 'direct' olmalı, "
                "guiding_question '' kalmalı ve sorunun nihai cevabı doğrudan verilmeli. Sokratik ipucu/soru YASAK.",
            ))

        for retry_temp, retry_note in retry_plan:
            retry_result, retry_model, retry_blocked = _request_json(
                contents, system_instruction, retry_temp, extra_note=retry_note
            )
            if retry_blocked:
                return _build_blocked_result(
                    "blocked",
                    age_group=age_group,
                    state=state,
                    pii_masked=pii_masked,
                    pii_notice=pii_notice,
                    pre_filtered=False,
                    category=None,
                    source="gemini_safety_block",
                    model_used=retry_model,
                    masked_message=ui_masked_message,
                    image_sanitized=image_sanitized,
                )
            if retry_result is not None:
                normalized, model_used = retry_result, retry_model

            if normalized["safety_level"] == "blocked":
                return _build_blocked_result(
                    "blocked",
                    age_group=age_group,
                    state=state,
                    pii_masked=pii_masked,
                    pii_notice=pii_notice,
                    pre_filtered=False,
                    category=None,
                    source="gemini",
                    model_used=model_used,
                    masked_message=ui_masked_message,
                    image_sanitized=image_sanitized,
                )
            if normalized["safety_level"] == "restricted":
                return _build_restricted_result(
                    None,
                    age_group=age_group,
                    state=state,
                    pii_masked=pii_masked,
                    pii_notice=pii_notice,
                    pre_filtered=False,
                    category=None,
                    source="gemini",
                    model_used=model_used,
                    masked_message=ui_masked_message,
                    image_sanitized=image_sanitized,
                )

            # Dijital güvenlik kuralı ihlali varsa koddaki sabit yanıta düşmeden önce
            # yalnızca bir kez yeniden dene; diğer kural ihlalleri için ikinci denemeyi kullan.
            still_wrong_direct = force_direct and normalized["safety_level"] == "safe" and normalized["learning_mode"] == "socratic"
            still_wrong_direct_only = direct_only and normalized["safety_level"] == "safe" and normalized["learning_mode"] != "direct"
            still_wrong_socratic = expect_socratic and normalized["safety_level"] == "safe" and normalized["learning_mode"] != "socratic"
            still_missing_object = (
                expect_socratic and age_group == "6-7" and normalized["safety_level"] == "safe"
                and normalized["learning_mode"] == "socratic"
                and not _has_concrete_object(normalized["answer"] + " " + normalized["guiding_question"])
            )
            if enforced_caution is not None and (normalized["safety_level"] != "caution" or normalized["learning_mode"] != "direct"):
                continue
            if not (still_wrong_direct or still_wrong_direct_only or still_wrong_socratic or still_missing_object):
                break

        # Dijital güvenlik kuralı koddaki son söz: model hâlâ caution/direct değilse sabit yanıta düş.
        if enforced_caution is not None and (normalized["safety_level"] != "caution" or normalized["learning_mode"] != "direct"):
            fallback = _build_caution_fallback_result(
                enforced_caution,
                age_group=age_group,
                state=state,
                pii_masked=pii_masked,
                pii_notice=pii_notice,
                masked_message=ui_masked_message,
                image_sanitized=image_sanitized,
                source="checklist_caution_enforced",
            )
            if fallback is not None:
                return fallback

        # Adım sınırı koddaki son söz: model ısrarla Sokratik döndüyse direct'e çek.
        if force_direct and normalized["safety_level"] == "safe" and normalized["learning_mode"] == "socratic":
            logger.warning("Model adım hakkı dolmasına rağmen Sokratik döndü; direct'e çevrildi.")
            normalized["learning_mode"] = "direct"
            normalized["guiding_question"] = ""
        elif direct_only and normalized["safety_level"] == "safe" and normalized["learning_mode"] != "direct":
            logger.warning("Olgusal/sohbet sorusunda model Sokratik döndü; direct'e çevrildi.")
            normalized["learning_mode"] = "direct"
            normalized["guiding_question"] = ""
        elif expect_socratic and normalized["safety_level"] == "safe" and normalized["learning_mode"] != "socratic":
            logger.warning(
                "Model iki denemeye rağmen Sokratik devam etmedi (kullanılan=%s, kalan=%s, ilk_zorlanma=%s).",
                state["used"], state["remaining"], give_up_continuation,
            )
        elif (expect_socratic and age_group == "6-7" and normalized["safety_level"] == "safe"
              and normalized["learning_mode"] == "socratic"
              and not _has_concrete_object(normalized["answer"] + " " + normalized["guiding_question"])):
            logger.warning("6-7 yaş Sokratik yanıtında somut nesne bulunamadı; yanıt kabul edildi.")

    # --- Son yanıt nesnesi (whitelist çözümlemesi + meta veriler) -----------
    mode = normalized["learning_mode"]
    if mode != "socratic":
        normalized["guiding_question"] = ""
    safety = normalized["safety_level"]
    support_contacts: list[dict] = []
    if safety == "blocked":
        # 183/112 + resmî siteler yalnızca gerçek acil/blocked durumunda açılır.
        support_contacts = _build_support_contacts()
    else:
        # blocked dışındaki hiçbir sınıfta destek hattı kartı açılmaz.
        support_contacts = []
        if safety in ("caution", "restricted"):
            normalized["adult_guidance_needed"] = False
    # Kaynak kapısı: çocuk açıkça kaynak/link/site/video/etkinlik/oyun istemediyse
    # model id döndürmüş olsa bile recommended_resources boş kalır.
    if user_requested_resources(masked_message):
        resource_ids = normalized["recommended_resource_ids"]
    else:
        resource_ids = []
    # Savunmacı son kontrol: Sokratik değilse guiding_question daima boştur.
    final_guiding = normalized["guiding_question"] if mode == "socratic" else ""
    resources = resolve_resources(resource_ids)
    socratic_step = (state["used"] + 1) if mode == "socratic" else None

    return {
        "ok": True,
        "safety_level": safety,
        "risk_score": normalized["risk_score"],
        "learning_mode": mode,
        "answer": normalized["answer"],
        "guiding_question": final_guiding,
        "digital_literacy_tip": normalized["digital_literacy_tip"],
        "recommended_resource_ids": [rec["id"] for rec in resources],
        "recommended_resources": resources,
        "support_contacts": support_contacts,
        "adult_guidance_needed": bool(normalized["adult_guidance_needed"]),
        "pii_masked": pii_masked,
        "pii_notice": pii_notice,
        "pre_filtered": False,
        "pre_filter_category": None,
        "age_group": age_group,
        "max_socratic_steps": state["max_steps"],
        "socratic_step": socratic_step,
        "source": "gemini",
        "model": model_used,
        "configured_model": _configured_model,
        "masked_message": ui_masked_message,
        "image_sanitized": image_sanitized,
        "remember": True,
    }


def engine_status() -> dict:
    """Sağlık uç noktası için gizli bilgi içermeyen motor durumu."""
    return {
        "gemini_configured": bool((os.getenv("GEMINI_API_KEY") or "").strip()),
        "configured_model": _configured_model,
        "active_model": _resolved_model or _configured_model,
        "model_fallback_active": bool(_resolved_model and _resolved_model != _configured_model),
        "resources": len(RESOURCE_LIST),
        "age_groups": list(AGE_GROUPS),
        "examples": len(PROMPTS.get("examples", [])),
        "critical_keywords": len(CHECKLIST.get("critical_keywords", [])),
        "restricted_keywords": len(CHECKLIST.get("restricted_keywords", [])),
        "caution_topics": len(CHECKLIST.get("caution_topics", [])),
    }
