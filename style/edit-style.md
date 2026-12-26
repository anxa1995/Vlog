# Style dựng video

> Mặc định: talking-head / b-roll + đồ hoạ scrapbook. Câu lệnh khởi tạo có thể đổi theo video mẫu của bạn.

## Khung hình
- 1080×1920, 30fps, dài đúng bằng voice.
- **Cảnh theo thứ tự thời gian quay** (xem `creation_time` bằng ffprobe): chạy hết clip này rồi mới sang clip khác,
  **không cắt xen kẽ**, không quay lại clip cũ. Chỉ cắt ở ranh giới câu (lấy từ `transcript.json`); bỏ bớt phần đầu/cuối clip nếu dư.
- Mỗi clip zoom chậm 7% suốt đoạn cho đỡ tĩnh.

## Màu
**Không làm đẹp mặt / chỉnh dáng tự động** (đã thử, kết quả không đẹp). Chủ kênh tự chỉnh source trước khi up nếu cần.
Toàn khung chỉ chỉnh nhẹ: brightness +0.015, saturation 1.06, contrast 1.03.

## Đồ hoạ (`pipeline/gfx/lib.py`)
- **Hook**: chữ viết tay (Dancing Script) + tiêu đề lớn Fraunces 800 màu kem `#f8eda0`. **Hiện đủ cả câu ngay từ 0s** (dùng `t0` âm, không reveal từng chữ) để người xem biết ngay nội dung.
- **Giấy ghi chú** dán băng keo, giấy xé (`paper(..., cls="paper torn")`), chữ tay Patrick Hand, chữ đánh máy IBM Plex Mono.
- **Nhãn highlight vàng** + **ngôi sao đánh số** cho từng ý (`star(n)` + `label lg`).
- **Gạch ngang** `S(t, text)` khi nói điều sai / kém hiệu quả; **highlight** `H(t, text)` cho từ khoá đúng.
- Số liệu to: `num red` / `num grey`.
- Giấy nhớ vàng có dòng kẻ cho danh sách N ý.
- Đặt đồ hoạ ở vùng **y 90–650** (trên đầu người), không che mặt. Xuất hiện đúng từ khoá (lấy mốc từ word timestamps).
- **Phụ đề**: Fraunces italic 58px, 1–3 chữ/cụm, góc trái y≈1240, ẩn trong lúc hook.

## Âm thanh
highpass 80Hz → khử ồn → compressor → loudnorm −14 LUFS. Chưa có nhạc nền (chờ chủ kênh gửi nhạc).

## Góp ý chủ kênh (vlog "day in my life" / làm móng)
- Hook 0–3s **có mặt chủ kênh**; chữ hook hiện đủ từ 0s, đặt nửa dưới để không che mặt.
- Hook dùng 2 font: chữ nối ("POV: I", "to") = Cormorant Garamond **nghiêng đậm 700** (không dùng nét mảnh, không dùng Dancing quá nặng); động từ/từ khoá = Fraunces 800 + nền tô hồng `#ff5c93`.
- Mỗi cut 2–3s, chọn khoảnh khắc có hành động. Video ~30s, phần lớn là quy trình làm móng.
- **Không tăng tốc, không zoom** — quá trình dài thì dùng **jump cut** (nhiều đoạn liên tiếp cùng clip).
- Chữ trong video to (Fraunces 800 ~104px), căn giữa; mốc giờ thật (lấy từ `creation_time` của clip) căn giữa phía trên. Cut nối tiếp cùng clip thì không lặp mốc giờ.
- Cảnh inspo: **collage ảnh vuông viền trắng chèn quanh khung** (texture / chất liệu gợi phong cách móng, vd ngọc trai × hoa hồng), không dán ảnh pin của người khác.
- Cảnh kết quả: chọn khung thấy **đủ cả bộ móng**, không zoom từng ngón; kết thúc bằng ảnh final của bộ móng.
- Chỉ xuất bản có âm thanh.
- Ảnh final: chỉnh sáng + bớt vàng cam cho khớp tông clip (eq gamma 1.28, colorbalance thêm xanh lam ở vùng giữa).

## Góp ý chủ kênh (video gia đình / đi chơi, vd Cabazon Dinosaurs)
- **Đơn giản, vui, đáng nhớ, không giống AI làm**: cắt thẳng, không zoom, không hiệu ứng; chữ viết tay trắng nhỏ (Patrick Hand), ít chữ, giọng nói chuyện.
- Giữ **tiếng thật** của clip (cân mức từng clip) + nhạc nền vui nhẹ dưới tiếng thật. Nhạc mặc định: "Monkeys Spinning Monkeys" (Kevin MacLeod, CC BY 4.0, phải ghi nguồn trong caption đăng).
- Luôn kèm trang edit để xem trước: `projects/cabazon-dino/panel.html` (lưu ở db `edits/current`, chép vào `edl.json` rồi chạy `build.py`).
