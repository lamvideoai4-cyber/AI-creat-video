# Giai đoạn 2: link bài báo → video

## Sử dụng trên điện thoại

1. Mở repo, chọn **Actions → Giai đoạn 2 · Link bài báo thành video**.
2. Bấm **Run workflow**, dùng nhánh `main`.
3. Dán URL HTTPS vào `source_url`. Nếu dùng `text`, xóa `source_url` rồi dán văn bản.
4. `verification_url` là trang đối chiếu bổ sung, có thể để trống. Với đúng bài Eva
   mẫu về lương 2027, chương trình tự thêm nguồn Chính phủ; chủ đề khác không tự dùng nguồn này.
5. `mode=render` tạo video, hoặc `draft` chỉ viết kịch bản để kiểm tra trước.
6. Để `reviewed_json` trống nếu muốn AI tự viết. Bấm **Run workflow**.
7. Mở lần chạy, tải artifact `phase2-*`. Khi thành công sẽ có `video.mp4`,
   `video.srt`, `thumbnail.png`, `storyboard.json`, `script.txt`, `sources.json` và số đo.

Chỉ chủ repo được gửi việc. Video và bộ kết quả tự dọn sau khoảng 12 giờ,
kiểm tra mỗi 15 phút, với thời hạn artifact 1 ngày làm dự phòng.

## Xem và sửa kịch bản trước khi dựng

Chạy `draft`, tải `storyboard.json`. Sửa các trường `title`, `label`, `text`,
`bullets`, `rows` và giữ `source_refs` hợp lệ. Chạy lại với cùng nguồn,
`mode=render` và dán toàn bộ JSON vào `reviewed_json`.
Lần này bỏ qua tải/chạy AI viết kịch bản, vẫn kiểm tra cấu trúc và số liệu.
Nếu dùng nguồn khác, cần tạo draft mới vì mã đoạn nguồn sẽ khác.

## Cách hoạt động

- Đọc phần thân bài, loại script/quảng cáo/khuyến nghị đã nhận diện; lấy bảng HTML.
- Bảng nằm trong ảnh chưa được OCR. Có thể bổ sung nguồn HTML có bảng dữ liệu,
  như nguồn Chính phủ trong bài Eva mẫu.
- Repo GitHub: chỉ đọc README công khai; không chạy code của repo đầu vào.
- Văn bản: nhận 180–18.000 ký tự. Nguồn là dữ liệu, không phải lệnh cho AI thực thi.
- Qwen3-4B Q4_K_M chạy bằng llama.cpp trên CPU runner, không gọi API AI trả phí.
  Bản mô hình tải khoảng 2,4 GB ở mỗi môi trường mới; tổng thời gian tùy runner.
- Sinh 6 cảnh có mã đoạn nguồn; tóm tắt bằng lời mới, có số liệu/bullets theo nội dung.
- Kiểm tra độ dài, mã nguồn và sự hiện diện của số trong nguồn trước khi tạo giọng.
- CIT d3 CPU, giọng Hải Đăng; phụ đề theo mốc câu, các cụm ngắn chia tỷ lệ.
- Remotion dựng video dọc 1080×1920, 30 fps, H.264/AAC; kiểm tra luồng âm thanh và giải mã.

Video giai đoạn 2 cho phép 30–120 giây; thời lượng tính theo giọng đọc thực tế,
đặc biệt số tiền và ngày tháng có thể được đọc dài hơn số từ hiển thị.

## Giới hạn hiện tại

Kiểm tra tự động chưa chứng minh đúng mọi ý nghĩa hay quan hệ giữa số và vùng.
Với tin pháp luật, lương và sức khỏe, nên dùng `draft`, kiểm tra ý nghĩa rồi dựng
bằng `reviewed_json`. Lần thử thực tế đã gặp lỗi AI ghép mức giờ của riêng vùng I
thành câu khái quát và bỏ điều kiện của quy tắc chọn vùng cao nhất. Vì vậy,
không xem bước kiểm tra số tự động là chứng nhận nội dung chính xác.
Không tự bảo đảm lấy được mọi website, bài trả phí hoặc trang chỉ chạy JavaScript.
Khi thiếu nội dung hoặc không qua kiểm tra, tác vụ dừng và có thể dùng văn bản thay thế.

Ảnh minh họa bản đầu là bố cục chữ/bảng số liệu do chương trình dựng,
không sao chép ảnh của bài báo. Chưa có nhạc nền, lựa chọn giọng hay giao diện web riêng.
Nguồn đầy đủ chỉ nằm tạm trên runner, không commit hoặc đóng gói toàn văn bài báo.

## Phụ thuộc

- CIT và Remotion giữ đúng SHA nguồn như giai đoạn 1.
- llama.cpp b12868: binary CPU từ release chính thức, kiểm tra SHA-256 trước giải nén.
- Qwen/Qwen3-4B-GGUF, revision `bc640142c66e1fdd12af0bd68f40445458f3869b`.
- Dependency đọc HTML ghim trong `requirements-content.txt`.
- `python -m unittest -v test_content.py` kiểm tra đọc nguồn, gzip, bảng ngắn,
  chặn địa chỉ nội bộ, số mới không có nguồn và mã dẫn nguồn sai.
