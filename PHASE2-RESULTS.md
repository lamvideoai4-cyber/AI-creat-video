# Kết quả giai đoạn 2 · 01/12/2026, giờ Việt Nam

Đã hoàn thành luồng URL → lấy nguồn → kịch bản → CIT → Remotion → MP4 trên GitHub.
Bản giao của bài Eva dùng kịch bản đã đối chiếu và sửa; chưa chứng nhận AI viết
nội dung đúng hoàn toàn khi bỏ bước xem lại.

## Bản giao

- [Lần chạy thành công, tải artifact](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46509327699).
- Artifact: `phase2-46509327699-1`, ID `15422646143`.
- Nội dung: MP4, SRT, thumbnail, storyboard, script, thông tin nguồn và số đo.
- Đầu vào: bài Eva người dùng cung cấp; tự bổ sung trang Chính phủ có bảng HTML.
- Không OCR hoặc sao chép ảnh bảng lương của Eva. Hình là thẻ chữ/bảng số do chương trình dựng.
- Kịch bản 235 từ tách theo khoảng trắng, 6 cảnh, chế độ `user-reviewed`.
- Chạy trên GitHub, không phụ thuộc máy cong, không gọi API AI trả phí.

| Hạng mục | Số đo |
| --- | --- |
| Video MP4 | 63,317 giây; 1080×1920; 30 fps; H.264/AAC |
| Dung lượng MP4 | 4.035.010 byte |
| Giọng đọc | Hải Đăng, VieNeu-TTS-v3-Turbo d3 FP32 CPU |
| Chờ CIT sẵn sàng | 21,01 giây |
| Tạo tiếng 6 cảnh | 21,60 giây |
| Render và ảnh bìa | 91 giây |
| Pipeline không gồm cài đặt | 134 giây |
| Từ bước bắt đầu đo, gồm cài đặt | 175,43 giây |
| CPU logic | 4 |
| RAM toàn máy cao nhất được lấy mẫu | 4.141,8 MB; không phải RAM riêng CIT |
| Phụ đề | 42 cụm; mốc cụm chia tỷ lệ trong câu của CIT |
| Mức âm thanh trung bình / cao nhất | -22,3 dB / -4,0 dB |

## Kiểm tra đã thực hiện

- Bốn kiểm tra đọc nguồn, gzip/bảng ngắn, chặn địa chỉ nội bộ, số mới và mã dẫn nguồn sai: đạt.
- Tải artifact về; SHA-256 ZIP khớp digest GitHub:
  `bc2841846833026228e688361e91d13971a58fef8ba8780d5f7173c87ecc5e77`.
- Giải mã toàn bộ MP4 bằng ffmpeg: đạt; kiểm tra luồng H.264/AAC và không im lặng.
- Xem khung hình đại diện của cả 6 cảnh: tiêu đề, bảng tháng/giờ, phụ đề và nguồn hiển thị rõ.
- Đối chiếu kịch bản, 8 mức tiền và phạm vi áp dụng với nguồn Chính phủ.
- Kiểm tra âm thanh bằng số đo; chưa có đánh giá nghe riêng cho phát âm/cảm xúc.

## Bài học từ lần chạy AI

[Lần thử tự viết](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46507107838)
đã đọc được hai nguồn và tạo JSON bằng Qwen3-4B CPU trong 495 giây.
Bản AI có 289 từ, nhưng ghép câu về giờ của riêng vùng I thành câu khái quát và
bỏ điều kiện của quy tắc chọn vùng cao nhất. Kiểm tra hiện diện số vẫn cho qua
vì các số đều có trong nguồn. Bản giao đã được sửa trước khi dựng lại.

Lần thử đó còn dừng ở ngưỡng thời lượng cũ 75 giây: tiếng tạo ra dài khoảng
85,3 giây. Workflow hiện cho phép 30–120 giây để xử lý nội dung có nhiều số tiền
và ngày tháng; bản giao 63,3 giây đã qua cả ngưỡng cũ.

Đã sửa hai lỗi tích hợp llama.cpp: tắt chế độ hội thoại để tiến trình tự kết thúc,
và bỏ `--log-disable` vì bản binary này tắt cả văn bản kết quả. Thử nghiệm JSON
ngắn sau sửa trả nội dung hợp lệ và tự thoát.

Với tin quy định/lương, dùng `draft` rồi `reviewed_json` như hướng dẫn
[PHASE2.md](PHASE2.md). Luồng kỹ thuật đã dùng được; chất lượng ý nghĩa của
kịch bản AI chưa đủ để tự xuất bản tin nhạy cảm mà không xem lại.

## Thời hạn và phạm vi

Video chỉ lưu trong artifact, không commit vào Git. Tác vụ dọn mỗi 15 phút
xóa artifact `phase1-*` và `phase2-*` đủ 12 giờ; lịch GitHub có thể trễ.
Thời hạn artifact 1 ngày là dự phòng nếu tác vụ dọn lỗi.

Chưa có giao diện web riêng, nhạc nền hoặc lựa chọn giọng. Nguồn là trang HTML,
README repo GitHub công khai hoặc văn bản; bài chỉ chạy JavaScript, bảng ảnh,
PDF và trang trả phí chưa được bảo đảm hỗ trợ. Giao diện web riêng thuộc giai đoạn 3.
