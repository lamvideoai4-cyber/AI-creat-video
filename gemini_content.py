"""Bounded Gemini REST adapter. Credentials stay in headers, never files/URLs."""
import json
import os
import re
import time
import urllib.error
import urllib.request

DEFAULT_MODEL = 'gemini-3.1-flash-lite'
MAX_RESPONSE_BYTES = 1_000_000


class GeminiError(RuntimeError):
    pass


def resolve_provider(environ=None):
    environ = os.environ if environ is None else environ
    provider = environ.get('SCRIPT_PROVIDER', 'auto').strip().lower()
    if provider not in ('auto', 'gemini', 'qwen'):
        raise GeminiError('SCRIPT_PROVIDER phải là auto, gemini hoặc qwen.')
    if provider == 'auto':
        return 'gemini' if environ.get('GEMINI_API_KEY', '').strip() else 'qwen'
    return provider


def retry_delay(error, attempt):
    """Retry only confirmed transient failures, briefly and at most once."""
    if error.code not in (429, 500, 502, 503, 504):
        return None
    try:
        raw = error.read(64000).decode('utf-8', errors='replace')
        data = json.loads(raw)
    except (ValueError, OSError):
        raw, data = '', {}
    if any(term in raw.lower() for term in ('perday', 'per_day', 'daily')):
        return None
    delay = error.headers.get('Retry-After') if error.headers else None
    if not delay:
        for detail in data.get('error', {}).get('details', []):
            if str(detail.get('@type', '')).endswith('RetryInfo'):
                delay = str(detail.get('retryDelay', '')).removesuffix('s')
                break
    try:
        seconds = float(delay) if delay else 5 * (attempt + 1)
    except (ValueError, TypeError):
        return None
    return seconds if 0 <= seconds <= 20 else None


def error_message(status):
    messages = {
        400: 'Gemini từ chối cấu hình hoặc khóa API. Kiểm tra khóa/model trong AI Studio.',
        401: 'Khóa Gemini không được chấp nhận. Cập nhật GitHub Secret GEMINI_API_KEY.',
        403: 'Gemini chưa cho phép project/khóa này gọi API. Kiểm tra quyền, khu vực và trạng thái project trong AI Studio.',
        404: 'Không tìm thấy model Gemini cho khóa này. Kiểm tra biến GEMINI_MODEL trong repo.',
        429: 'Gemini đã chạm hạn mức. Xem quota trong AI Studio rồi chạy lại; tác vụ không tự chuyển sang model trả phí hoặc Qwen.',
    }
    return messages.get(status, 'Gemini tạm thời chưa có phản hồi hợp lệ. Hãy chạy lại sau.')


def parse_response(data):
    if not isinstance(data, dict):
        raise GeminiError('Phản hồi Gemini không có cấu trúc hợp lệ.')
    if data.get('promptFeedback', {}).get('blockReason'):
        raise GeminiError('Gemini từ chối xử lý nội dung này; chưa tạo kịch bản.')
    candidates = data.get('candidates') or []
    if not candidates:
        raise GeminiError('Gemini không trả kịch bản. Chưa tạo giọng từ nội dung thiếu.')
    candidate = candidates[0]
    if candidate.get('finishReason') != 'STOP':
        raise GeminiError('Gemini chưa hoàn tất kịch bản hoặc đã chặn đầu ra; chưa dựng video.')
    text = ''.join(p.get('text', '') for p in candidate.get('content', {}).get('parts', [])
                   if not p.get('thought'))
    try:
        story = json.loads(text)
    except (ValueError, TypeError):
        raise GeminiError('Gemini trả JSON chưa hợp lệ; chưa dựng video.') from None
    if not isinstance(story, dict) or not isinstance(story.get('scenes'), list):
        raise GeminiError('Gemini trả thiếu danh sách cảnh; chưa dựng video.')
    usage = {k: v for k, v in data.get('usageMetadata', {}).items()
             if k in ('promptTokenCount', 'candidatesTokenCount', 'totalTokenCount', 'thoughtsTokenCount')
             and isinstance(v, int)}
    return story, usage


def generate_gemini(instructions, source_text, schema, environ=None):
    environ = os.environ if environ is None else environ
    key = environ.get('GEMINI_API_KEY', '').strip()
    if not key:
        raise GeminiError('Thiếu GitHub Actions Secret GEMINI_API_KEY. Thêm khóa ở Settings → Secrets and variables → Actions.')
    model = environ.get('GEMINI_MODEL', DEFAULT_MODEL).strip() or DEFAULT_MODEL
    if not re.fullmatch(r'gemini-[a-z0-9][a-z0-9.\-]{0,79}', model):
        raise GeminiError('GEMINI_MODEL không hợp lệ; chỉ nhận mã model Gemini, không nhận URL.')
    payload = {
        'systemInstruction': {'parts': [{'text': instructions.replace('/no_think', '')}]},
        'contents': [{'role': 'user', 'parts': [{'text': source_text}]}],
        'generationConfig': {'responseMimeType': 'application/json',
                             'responseJsonSchema': schema, 'maxOutputTokens': 6000},
    }
    endpoint = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
    request = urllib.request.Request(endpoint, data=json.dumps(payload, ensure_ascii=False).encode(),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': key}, method='POST')
    started = time.monotonic()
    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise GeminiError('Phản hồi Gemini vượt giới hạn; chưa dựng video.')
            try:
                data = json.loads(raw)
            except ValueError:
                raise GeminiError('Phản hồi Gemini không phải JSON hợp lệ.') from None
            story, usage = parse_response(data)
            return story, round(time.monotonic() - started, 2), model, usage
        except urllib.error.HTTPError as error:
            status = error.code
            delay = retry_delay(error, attempt) if attempt == 0 else None
            if delay is not None:
                print(f'Gemini bận (HTTP {status}); chờ {delay:g}s rồi thử lại một lần.', flush=True)
                time.sleep(delay)
                continue
            raise GeminiError(error_message(status)) from None
        except (urllib.error.URLError, TimeoutError, OSError):
            # A timeout has uncertain completion; never blindly send a second billed call.
            raise GeminiError('Kết nối Gemini bị gián đoạn hoặc quá thời gian. Chưa tự gửi lại yêu cầu; hãy kiểm tra rồi chạy lại.') from None
    raise GeminiError('Chưa lấy được kịch bản từ Gemini.')
