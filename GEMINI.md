# Gemini API viết kịch bản

Repo đã có hai backend: Gemini API và Qwen3-4B chạy CPU. CIT/Remotion giữ nguyên.

## Kết nối khóa của bạn

Trong repo `lamvideoai4-cyber/AI-creat-video`:

1. Settings → Secrets and variables → Actions → Secrets.
2. New repository secret.
3. Name: `GEMINI_API_KEY`.
4. Secret: tự dán khóa Gemini của bạn, rồi Add secret.

Không gửi khóa vào chat, không tạo file `.env` để upload và không đưa khóa vào
Variables hoặc nội dung input workflow. Chỉ `GEMINI_MODEL` và `SCRIPT_PROVIDER`
là biến cấu hình không bí mật.

## Chọn backend

Mặc định `SCRIPT_PROVIDER=auto`:

- Có `GEMINI_API_KEY`: gọi Gemini, bỏ bước tải mô hình Qwen khoảng 2,4 GB.
- Chưa có khóa: tiếp tục dùng Qwen như trước.
- `reviewed_json` đã điền: không gọi AI viết lại, chỉ kiểm tra và dựng từ bản đã xem lại.

Nếu muốn chọn rõ, thêm Repository variable `SCRIPT_PROVIDER` là `gemini` hoặc
`qwen`. Giá trị `gemini` mà thiếu khóa sẽ báo lỗi, không âm thầm đổi backend.
Tác vụ không tự chuyển sang Qwen hoặc model khác khi Gemini lỗi/hết quota.

Model mặc định: `gemini-3.1-flash-lite`. Có thể đặt Repository variable
`GEMINI_MODEL` nếu tài khoản dùng model khác có hỗ trợ JSON Schema.
Mã không tự dò hoặc chuyển sang một model trả phí khác.

Google công bố free tier cho model này tại thời điểm tích hợp. Cần kiểm tra
project của khóa đang ở Free Tier nếu chỉ muốn dùng miễn phí. Model có free tier
không có nghĩa khóa thuộc project đã bật billing sẽ luôn được tính miễn phí.
Repo không bật billing hoặc đặt/cam kết hạn mức thay cho Google.

## Kiểm tra sau khi thêm Secret

Actions → **Kiểm tra Gemini API** → Run workflow. Tác vụ dùng văn bản tự viết
về Video Studio, không dựng video và không tải Qwen. Lần chạy thành công có
storyboard/script/sources/content-metrics trong artifact `phase2-gemini-*`.

Xem `script_mode=gemini-api`, `llm_model`, `llm_seconds` và số token trong summary.
Sau đó dùng trang Video Studio như bình thường: tạo bản nháp mới để dùng Gemini;
việc dựng một bản nháp cũ đã duyệt không gọi lại AI.

Chỉ đo tốc độ sau khi chạy bằng khóa thật. Các kiểm tra giả lập không chứng minh
khóa hợp lệ, quota còn, model được cấp hoặc API nhanh bao nhiêu trên tài khoản này.

## Giới hạn và bảo mật

- Dùng REST generateContent còn được Google hỗ trợ; không có SDK bổ sung.
- Gửi phần nội dung đã trích xuất và mã đoạn nguồn, không gửi khóa trong URL/prompt.
- Đầu ra JSON Schema; vẫn kiểm tra độ dài, mã đoạn nguồn, sự hiện diện số và lọc cảnh trùng.
- HTTP 429/5xx xác nhận tạm thời: chờ ngắn tối đa 20 giây, thử thêm đúng một lần.
  Hạn mức ngày hoặc yêu cầu chờ dài: dừng. Timeout không rõ đã xử lý hay chưa: không tự gửi lại.
- Không in phản hồi lỗi thô có thể chứa dữ liệu nhạy cảm. Khóa chỉ truyền qua header
  `x-goog-api-key` từ secret ở đúng bước chuẩn bị nội dung.
- Google có thể dùng nội dung free tier để cải thiện sản phẩm. Chỉ gửi nội dung
  công khai/có thể chia sẻ, phù hợp với repo Actions hiện tại.
- Đổi backend không bảo đảm AI không sai; tiếp tục giữ bước xem lại kịch bản.
- Video và artifact vẫn tự dọn khoảng 12 giờ; workflow kiểm tra Gemini dùng cùng prefix.

Tài liệu chính thức:
- https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite
- https://ai.google.dev/gemini-api/docs/pricing
- https://ai.google.dev/gemini-api/docs/rate-limits
- https://ai.google.dev/api/generate-content
