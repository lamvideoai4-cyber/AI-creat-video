# AI Video Studio · Gia Minh

Tạo video tiếng Việt **hoàn toàn trên GitHub Actions**, không dùng máy cong.

- **Gemini API:** có thể dùng khóa riêng trong GitHub Secret `GEMINI_API_KEY` để viết
  kịch bản, tự bỏ bước tải/chạy Qwen khi đã có khóa. Xem [GEMINI.md](GEMINI.md).
- **Giai đoạn 2:** nhận link bài báo, link repo GitHub công khai hoặc văn bản;
  AI Gemini API (khi có khóa) hoặc Qwen chạy CPU viết bản tóm tắt, CIT đọc giọng Hải Đăng, Remotion xuất MP4.
  Có chế độ chỉ tạo kịch bản để xem trước. Xem [PHASE2.md](PHASE2.md).
- **Giai đoạn 1:** bài kiểm tra bằng kịch bản mẫu cố định, đã chạy thành công.
- **Giai đoạn 3:** đã có giao diện web riêng: [Video Studio](https://gia-minh-video-studio.wirylodge16.chatgpt.site).
  Xem [PHASE3.md](PHASE3.md), kết nối GitHub trên trang trước khi dùng.
  Mã nguồn trang đóng gói trong `video-studio-web-source.zip`.

## Chạy lại bài thử giai đoạn 1

1. Mở **Actions → Giai đoạn 1 · CIT + Remotion → Run workflow** trên nhánh `main`.
2. Chờ job `sample` hoàn thành. Chỉ chủ repo được chạy bộ thử nghiệm.
3. Mở artifact `phase1-…`, tải ZIP và giải nén lấy `sample.mp4`, `sample.srt`,
   `thumbnail.png`, `metrics.json`.

Video mục tiêu 30–60 giây, dọc 1080×1920, H.264/AAC, 30 fps, 6 cảnh, giọng
**Hải Đăng**, mô hình **VieNeu-TTS v3 Turbo d3 FP32 CPU** qua CIT Voice Studio.
Không tự đổi sang giọng khác khi lỗi. Không cần API key ở giai đoạn này.

## Thời hạn file

Video, phụ đề, ảnh bìa và số đo chỉ lưu dưới dạng artifact, không commit vào Git.
Workflow dọn mỗi 15 phút xóa artifact `phase1-*` và `phase2-*` đủ 12 giờ kể từ khi được tải lên.
Lịch GitHub có thể trễ; đây không phải cam kết xóa chính xác từng phút.
Thời hạn artifact 1 ngày là lớp dự phòng nếu lịch dọn lỗi.
Repo công khai nên người có quyền đọc repo và đăng nhập GitHub có thể tải artifact.

## Đo lường và kiểm chứng

- Đo thời gian cài + xử lý, chờ tải/nạp mô hình, tạo tiếng từng cảnh, render + ảnh bìa.
- Ghi cấu hình CPU, model, voice, SHA nguồn và dung lượng video.
- Lấy mẫu RAM toàn hệ thống mỗi 5 giây; không coi là RAM riêng của tiến trình CIT.
- `ffprobe` xác minh codec, kích thước, thời lượng và luồng âm thanh.
- `ffmpeg` kiểm tra video không im lặng; vẫn cần nghe để đánh giá phát âm và cảm xúc.
- Phụ đề lấy mốc câu từ CIT; mốc các cụm ngắn chia tỷ lệ, chưa căn chỉnh từng từ.
- Luồng đầu tiên không dùng model cache để đo khởi động mới; mỗi lần phải tải mô hình.

## Nguồn và giấy phép

- [CIT Voice Studio](https://github.com/Cuongyd196/cit-voice-studio), Apache-2.0,
  ghim commit `02cdf0616226872a50f6a5cda63ee17de0ca7ea2` (1.0.7).
- [Remotion Cường IT template](https://github.com/Cuongyd196/remotion-cuongit-template), MIT,
  ghim commit `206b4b73ba6b04fab802ad8a2ee1381461bd0892`; dùng dependency lock,
  cấu hình và font sẵn có, kèm composition thử nghiệm riêng.
- Font Be Vietnam Pro: SIL OFL 1.1, giấy phép trong `public/fonts/OFL.txt` của nguồn.
- Trọng số VieNeu-TTS d3: Blaze AI; codec và thành phần khác theo thông báo
  giấy phép của CIT. Giấy phép Remotion áp dụng riêng theo quy mô người sử dụng.
- Kịch bản và composition mẫu được viết riêng cho dự án này; giọng đọc AI được ghi trên video.

## Chạy cục bộ để chẩn đoán

Cần Linux, Git, Node 22, uv/Python 3.12, ffmpeg, libsndfile1.
Clone hai repo nguồn đúng SHA như workflow vào `vendor/cit`, `vendor/remotion`;
chạy `uv sync --frozen --python 3.12` trong CIT và `npm ci` trong Remotion.
Tạo thư mục `out`, ghi SHA vào `out/cit-sha.txt`, `out/remotion-sha.txt`,
rồi chạy `bash run_sample.sh` từ gốc dự án.

## Trạng thái

**Giai đoạn 4:** đã kiểm tra video robot người dùng gửi từ web; bổ sung lọc/cảnh báo
cảnh trùng, xóa/hoàn tác cảnh và thao tác kết nối trên điện thoại.
Xem [PHASE4.md](PHASE4.md).


**Giai đoạn 2 đã có bản dùng được với kịch bản được xem lại.** Bài Eva đã tạo
video 63,3 giây, 6 cảnh, giọng Hải Đăng, khoảng 4,04 MB. Bản AI đầu tiên có lỗi
ý nghĩa nên đã sửa trước khi dựng bản giao. Chưa coi AI là đủ tin cậy để bỏ qua
kiểm tra nội dung tin quy định/lương.

- [Video giai đoạn 2 / tải artifact](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46509327699).
- [Số đo, kiểm tra và giới hạn giai đoạn 2](PHASE2-RESULTS.md).
- Thử tự viết AI: 495 giây; dựng lại với kịch bản đã sửa: khoảng 3 phút trên runner thử nghiệm.


**ĐẠT giai đoạn 1**, chạy thành công trên GitHub Actions ngày 01/12/2026 (giờ Việt Nam).

- Video: 35 giây, 1080×1920, 30 fps, H.264/AAC, 6 cảnh, giọng Hải Đăng/d3 CPU.
- Lần chạy đầu: 2 phút 29 giây theo giao diện GitHub; MP4 khoảng 2,17 MB.
- Tải artifact về, xác minh SHA-256, giải mã toàn bộ MP4 và kiểm tra ảnh của cả 6 cảnh.
- Tác vụ dọn file đã chạy thử thành công; bộ lọc tuổi/prefix đã kiểm tra bằng dữ liệu giả lập.
- Đọc [PHASE1-RESULTS.md](PHASE1-RESULTS.md) để xem số đo, phạm vi và giới hạn.

[Trang kết quả / tải artifact](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46500030929).
Sau khi artifact hết hạn, có thể chạy lại workflow để tạo bản mới. Giai đoạn 2 giữ form nhập URL trong GitHub Actions; giai đoạn 3 thêm giao diện web riêng.



### Ảnh minh họa từ nguồn

Video tự lấy tối đa 4 ảnh JPEG/PNG/WebP từ phần thân bài hoặc README của repo, không gọi thêm API tạo ảnh. Ảnh được kiểm tra kích thước, dung lượng và địa chỉ công khai, rồi lưu thành JPEG cục bộ trước khi dựng. Mỗi cảnh chỉ nhận ảnh thuộc nguồn đã trích dẫn; bước chọn ảnh dựa trên từ khóa chú thích, không phân tích nội dung ảnh bằng AI. Cảnh có bảng giữ bố cục bảng.

Nguồn không có ảnh, ảnh quá nhỏ, bị chặn hoặc tải lỗi sẽ dùng bố cục chữ. Ảnh đã chọn nằm trong thư mục `images` của kết quả GitHub Actions, cùng thông tin nguồn trong storyboard.
