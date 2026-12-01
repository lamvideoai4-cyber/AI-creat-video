# Giai đoạn 4 · Kiểm thử thực tế và chống lặp cảnh

## Luồng sử dụng đã được xác minh

Dữ liệu công việc trên web có cả bản nháp và lần dựng video thành công do
người dùng gửi. Mã UUID trùng với run-name trong GitHub Actions.

- Bản nháp robot: `fcc8225e-e19c-42e0-b877-3dcd56484409`, run `46613734180`.
- Video robot: `543c6916-c30b-456b-9a82-c651e77beb8a`,
  [run thành công](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46614887103).
- MP4: 60,011 giây, 1080×1920, 30 fps, H.264/AAC, 3.806.304 byte.
- Tạo tiếng: 42,88 giây; dựng hình/thumbnail: 78 giây.
- 47 cụm phụ đề. Tải ZIP về khớp SHA-256 GitHub, giải mã toàn bộ MP4 đạt,
  xem hình đại diện 6 cảnh không thấy cắt chữ hoặc chồng bố cục.
- Digest ZIP: `4d46c723a7e88e2106df6de17aa62314858db7766b19b7a638c5ff5e3d31656b`.

Kiểm chứng này dựa trên tác vụ người dùng đã gửi từ web và kết quả GitHub;
không khẳng định phiên trình duyệt kiểm tra có cùng kết nối GitHub với điện thoại.
Chưa nghe riêng để đánh giá chất giọng/phát âm; số liệu âm thanh không thay thế việc nghe.

## Lỗi nội dung đã tìm thấy và sửa cho lần sau

Bản nháp robot có cảnh 4 và 5 giống hệt lời đọc/thẻ hiển thị. Bản MP4 trên vẫn
là kịch bản 6 cảnh đã được người dùng gửi trước bản cập nhật này; không được
coi là bản đã loại cảnh trùng.

- Khi AI viết nháp, bỏ bản sao có cùng lời đọc/bullets/bảng sau khi chuẩn hóa
  Unicode, hoa thường và khoảng trắng. Gộp mã dẫn nguồn của cảnh bị bỏ.
- Giữ nguyên các cảnh có bảng hoặc ý chính khác nhau, dù lời dẫn giống nhau.
- Chỉ áp dụng tự lọc cho bản AI. Kịch bản reviewed_json không bị tự sửa.
- Vẫn kiểm tra số cảnh 4–8, tổng từ, độ dài và số có trong nguồn sau khi lọc.
- Ghi duplicates_removed vào số đo. Thử trên bản nháp robot thực tế: 6 → 5 cảnh,
  bỏ đúng một bản sao; không tạo lại lời đọc hoặc thay số liệu.
- Web báo cảnh trùng và chặn nút dựng; máy chủ cũng kiểm tra trước khi dispatch.
- Thêm Xóa cảnh / Hoàn tác, luôn giữ ít nhất 4 cảnh; sửa/xóa/hoàn tác đều bỏ dấu đã duyệt.

## Cải thiện thao tác

Có nút đăng nhập rõ ràng trên trang khi thiếu phiên ChatGPT. Không thay đổi
quyền truy cập hiện tại của Site. Chỉ tài khoản GitHub chủ repo được kết nối để tạo video.
Link tạo token mở tại cửa sổ chính, có nút sao chép và địa chỉ để dùng Chrome.
Token, khóa mã hóa và cookie không nằm trong source ZIP.

## Kiểm tra

- Năm kiểm tra Python: gzip/bảng, nguồn thiếu, địa chỉ nội bộ, số/mã nguồn sai,
  lọc bản sao và giữ dữ liệu thẻ khác: đạt.
- Sáu kiểm tra web: đầu vào/duyệt, cookie mã hóa, ZIP, thời hạn 12 giờ,
  quyền/lỗi GitHub và từ chối cảnh lặp: đạt.
- TypeScript và build Worker: đạt.
- UI thử độc lập: xóa cảnh trùng 6 → 5, hết cảnh báo; hoàn tác về 6, cảnh báo trở lại.
  Trang dữ liệu thử đã loại khỏi bản triển khai. Không dùng fixture để chứng minh quyền ghi live.

Mã nguồn web cập nhật nằm trong `video-studio-web-source.zip`. Video vẫn chỉ
lưu trên GitHub khoảng 12 giờ; không commit MP4/ảnh kiểm tra vào repo.
