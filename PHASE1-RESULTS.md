# Giai đoạn 1: kết quả thực tế

Ngày 01/12/2026, khoảng 02:52–02:55, giờ Việt Nam.

**Kết luận: đạt.** CIT Voice Studio (d3 CPU, Hải Đăng) và Remotion chạy hoàn toàn
trên GitHub-hosted Ubuntu 24.04 tiêu chuẩn, không dùng máy cong, không cần API key.

## Bằng chứng

- [Video workflow #1](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46500030929): Success.
- Commit chạy: `c49b7fd8509d7b773004c689b9f7522a0bfbe81e`.
- [Dọn file workflow #1](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46500369395): Success.
- Artifact: `phase1-46500030929-1`, 2.756.438 byte, gồm MP4, SRT, PNG, số đo và kiểm tra âm thanh.
- SHA-256 ZIP tải xuống khớp GitHub: `1283280ad573e7a7be8532f7419c26b3a1ed7c80a05751cb1d9b1a011199d7aa`.

## Số đo

| Mục | Kết quả |
|---|---:|
| Tổng thời gian workflow theo giao diện GitHub | 2 phút 29 giây |
| Thời gian từ bước bắt đầu đo đến trước upload | 136,81 giây |
| Pipeline tạo tiếng + render, không gồm cài thư viện | 102 giây |
| Chờ khởi động/tải/nạp CIT | 15,01 giây |
| Tạo tiếng, tổng 6 cảnh | 21,42 giây |
| Render + ảnh bìa | 65 giây |
| Video danh nghĩa | 35 giây, 1.050 frame |
| Thời lượng container MP4 | 35,050667 giây |
| Kích thước | 1080×1920, 30 fps |
| Codec | H.264 / AAC |
| Dung lượng MP4 | 2.174.438 byte, khoảng 2,17 MB |
| CPU logic của runner | 4 |
| RAM toàn hệ thống, cao nhất trong các mẫu mỗi 5 giây | 3.851,8 MiB, khoảng 3,76 GiB |
| Âm lượng trung bình / cao nhất | -22,3 / -4,1 dB |

Số đo của một video mẫu, không phải cam kết cho mọi nội dung, lần chạy hoặc runner.
RAM là số đo toàn hệ thống; chưa tách riêng CIT và trình dựng phim.

## Kiểm tra file tải xuống

- Giải nén ZIP thành công, SHA-256 khớp.
- `ffprobe`: đủ video và audio; đúng kích thước và codec.
- `ffmpeg` giải mã toàn bộ MP4, không gặp lỗi.
- Âm thanh không im lặng, không chạm đỉnh 0 dB theo phép đo.
- Kiểm tra ảnh ở giây 2, 8, 14, 20, 26, 32: chữ tiếng Việt hiển thị đầy đủ,
  sáu cảnh đúng thứ tự, phụ đề nằm trong khung, bố cục không tràn.
- Chưa đánh giá phát âm bằng nghe hoặc bằng mô hình nhận dạng tiếng nói.

## Dọn sau khoảng 12 giờ

Artifact được tạo 02:55:10 ngày 01/12/2026, giờ Việt Nam, đủ 12 giờ từ 14:55:10.
Lịch dọn chạy mỗi 15 phút (phút 07, 22, 37, 52); có thể trễ theo lịch GitHub.
Artifact mặc định hết hạn sau 1 ngày nếu tác vụ dọn không chạy.

Đã chạy tác vụ dọn thật thành công. Không xóa video mới vì chưa đủ 12 giờ.
Kiểm tra mô phỏng gồm artifact đúng prefix 13 giờ tuổi, artifact 11 giờ tuổi và
artifact khác prefix 30 giờ tuổi: chỉ đối tượng đúng prefix đủ tuổi bị chọn xóa.
Chưa quan sát trực tiếp việc xóa sau 12 giờ thực tế.

## Phạm vi giai đoạn này

Kịch bản mẫu cố định, sáu cảnh chữ/chuyển động. Chưa có đọc URL, AI viết kịch bản,
web nhập nội dung, chọn mẫu/giọng, nhạc nền hay đăng mạng xã hội.

Bước tiếp theo: nhận đầu vào URL/văn bản và sinh dữ liệu cảnh có cấu trúc,
trước khi làm giao diện web. Giữ nguyên bộ render và đo lường đã kiểm chứng.
