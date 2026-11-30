# Giai đoạn 3 · Video Studio trên web

Trang riêng: https://gia-minh-video-studio.wirylodge16.chatgpt.site

## Việc đã làm

- Giao diện tiếng Việt, kiểm tra desktop và khung 390px, nhập link hoặc văn bản.
- Tạo kịch bản, sửa tiêu đề/lời đọc/bảng/ý chính của từng cảnh; xác nhận xem lại rồi tạo video.
- Theo dõi công việc, lưu lịch sử theo tài khoản, mở lại kết quả còn hạn.
- Xem MP4, tải riêng MP4/SRT/thumbnail hoặc toàn bộ ZIP từ artifact GitHub.
- Trang từ chối tải khi artifact đủ 12 giờ, ngay cả khi lịch GitHub dọn file bị trễ.
- Workflow `studio.yml` có mã yêu cầu UUID trong tên lần chạy để không lấy nhầm kết quả.
- D1 đặt chỗ công việc nguyên tử để chống bấm trùng; không tự phát lại lệnh khi gửi chưa rõ kết quả.
- Mã nguồn trang trong `video-studio-web-source.zip`, không chứa token, dependency hoặc video.

## Bước kết nối đầu tiên

Chủ trang đăng nhập bằng ChatGPT rồi bấm **Kết nối GitHub** trên web.
Tự tạo fine-grained token trong GitHub của `lamvideoai4-cyber`:

1. Chọn **Only select repositories → AI-creat-video**.
2. Repository permissions: **Actions → Read and write**. Các quyền khác giữ mặc định.
3. Đặt thời hạn phù hợp và tự dán mã vào ô mật khẩu trên trang riêng.

Không gửi mã trong chat. Token được máy chủ kiểm tra đúng chủ repo rồi mã hóa
AES-GCM trong cookie Secure/HttpOnly/SameSite Strict, ràng buộc danh tính người dùng.
Cookie dùng tối đa 7 ngày, sau đó cần kết nối lại. Ngắt kết nối chỉ xóa cookie của
thiết bị này, không thu hồi mã trên GitHub. Khóa mã hóa nằm ở secret máy chủ;
không có PAT trong source, D1, localStorage hoặc sessionStorage.

Repo Actions công khai, do đó chỉ gửi nội dung có thể chia sẻ. Trang riêng
không che giấu log hoặc artifact vốn công khai của GitHub.

## Cách dùng

Dán URL hoặc văn bản (180–18.000 ký tự), bấm Tạo kịch bản. Chờ tác vụ hoàn tất,
đọc và sửa nội dung. Kiểm tra số tiền, ngày, bảng và phạm vi áp dụng, nhất là
với tin pháp luật/lương/sức khỏe. Đánh dấu đã xem rồi bấm tạo video.
Sau khi xong, xem trực tiếp hoặc tải MP4 trước khi hết thời hạn.

Văn bản gốc chỉ giữ trong sessionStorage của tab để gửi lại khi dựng. Nếu đóng
tab hoặc đổi thiết bị, cần dán lại văn bản và tạo kịch bản mới. Lịch sử lưu ở D1,
nhưng bản sửa chưa gửi tạo video không được đồng bộ liên thiết bị.

## Kiểm chứng

- `tsc --noEmit`: đạt.
- Build triển khai Worker/Vinext: đạt.
- Năm kiểm tra mã hóa/ràng buộc cookie, đầu vào, ZIP thật từ Actions,
  thời hạn 12 giờ và lỗi quyền GitHub: đạt.
- Kiểm tra UI nguồn mẫu, đầu vào văn bản ngắn/hợp lệ, hộp kết nối và khung 390px: đạt.
- [Thử workflow Studio thành công](https://github.com/lamvideoai4-cyber/AI-creat-video/actions/runs/46514894451):
  mode=draft, dùng nội dung tự viết và reviewed_json, không tải AI hoặc dựng video.
  Tên lần chạy chứa đúng UUID, có artifact kịch bản.
- Lần thử đầu phát hiện URL mẫu mặc định của GitHub gây hai nguồn đầu vào;
  đã bỏ default URL trong `studio.yml` và kiểm tra lại thành công.

Chưa xác nhận thao tác live từ nút web tới GitHub hoặc phát/tải video qua API web
khi chủ trang chưa tự cấp kết nối. Kết quả test/build không thay thế bước kiểm tra này.

## Khi nhân rộng

Giải nén source ZIP vào một thư mục riêng, đọc README bên trong. Cấu hình hosting
riêng tư, D1 binding DB, migrations Drizzle và secret STUDIO_SESSION_KEY ngẫu nhiên
64 ký tự hex. Sửa OWNER/REPO trong `lib/studio-core.mjs` về repo của người dùng mới,
đặt workflow Studio cùng pipeline video trong repo đó. Không dùng lại token hoặc
khóa mã hóa của bản triển khai này.

Tải trực tiếp giới hạn ZIP 16 MiB; bộ lớn có thể lấy từ trang Actions bằng GitHub.
Video không lưu trong D1/R2 hoặc repo. Lịch dọn artifact kiểm tra mỗi 15 phút,
retention 1 ngày vẫn là dự phòng. Không bảo đảm GitHub xóa chính xác từng phút.
