# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn | số điện thoại (str), dòng thuốc (str dạng MÃ xSỐ_LƯỢNG cách nhau dấu phẩy) | Đã tạo đơn DTxxxx. | Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0; Dòng thuốc sai dạng: <phần sai>; Thuốc lặp trong đơn: <MÃ> (đơn lỗi không làm nhảy mã đơn) |
| 2. Tra cứu theo khách (1. Danh sách đơn) | số điện thoại (str), chọn 1 (str) | Các đơn: DTxxxx, ... theo thứ tự tạo | Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0; Khách <số> chưa có đơn |
| 2. Tra cứu theo khách (2. Thuốc mua nhiều nhất) | số điện thoại (str), chọn 2 (str) | Mua nhiều nhất: <MÃ> (<tổng>) (bằng nhau lấy thuốc xuất hiện trước) | Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0; Khách <số> chưa có đơn; chọn menu phụ khác 1-2 in Lựa chọn không hợp lệ. |
| 3. Hủy đơn | mã đơn (str, không phân biệt hoa thường, bỏ khoảng trắng) | Đã hủy đơn của khách <số>. | Không có đơn <MÃ> (kể cả khi hủy lại đơn đã hủy) |
| 4. Thoát | chọn 4 (str) | Đang lưu <n> đơn. Tạm biệt! | Lựa chọn ngoài 1-4 in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4. |

## 2. Luồng chương trình

1. Khởi tạo sổ mẫu book = make_book() gồm 3 đơn DT0001..DT0003 của 2 khách.
2. Lặp vô hạn: in menu chính, đọc lựa chọn choice (bỏ khoảng trắng hai đầu).
3. Nếu choice là 1: đọc số điện thoại và chuỗi thuốc, gọi add_order(book, phone, items) để kiểm tra hợp lệ trước khi cấp mã DTxxxx, rồi in Đã tạo đơn <mã>.
4. Nếu choice là 2: đọc số điện thoại, in menu phụ 1-2; chọn 1 gọi orders_of để in danh sách mã đơn; chọn 2 gọi top_medicine để in thuốc mua nhiều nhất; khác 1-2 in Lựa chọn không hợp lệ.
5. Nếu choice là 3: đọc mã đơn, gọi cancel_order(book, order_text) để xóa khỏi orders và gỡ khỏi by_phone[phone], rồi in Đã hủy đơn của khách <số>.
6. Nếu choice là 4: in Đang lưu <số đơn> đơn. Tạm biệt! và thoát vòng lặp.
7. Bắt ValueError ở mọi thao tác và in Lỗi: <thông báo> mà không dừng chương trình.

## 3. Hai dict sau từng thao tác

Trạng thái ban đầu sau make_book():
- orders: {DT0001: {0912345678, [(PARA, 2), (VITC, 1)]}, DT0002: {0987654321, [(AMOX, 1)]}, DT0003: {0912345678, [(VITC, 3)]}}
- by_phone: {0912345678: [DT0001, DT0003], 0987654321: [DT0002]}

| Thao tác | orders | by_phone |
|---|---|---|
| Ban đầu (make_book) | DT0001 (0912345678), DT0002 (0987654321), DT0003 (0912345678) | {0912345678: [DT0001, DT0003], 0987654321: [DT0002]} |
| Chọn 2 -> 0912345678 -> 1 (danh sách đơn) | Không đổi | Không đổi (trả [DT0001, DT0003]) |
| Chọn 2 -> 0912345678 -> 2 (mua nhiều nhất) | Không đổi | Không đổi (cộng PARA: 2, VITC: 4 -> VITC (4)) |
| Chọn 1 -> 0987654321 -> PARA x1, VITC x2, para x3 | Không đổi (báo lỗi thuốc lặp PARA, next vẫn là 4) | Không đổi |
| Chọn 1 -> 0987654321 -> AMOX 2 | Không đổi (báo lỗi sai dạng AMOX 2, next vẫn là 4) | Không đổi |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

Lý do tạo mã đơn sau khi đã kiểm tra xong dữ liệu:
Trong add_order, nếu tăng book[next] trước khi gọi normalize_phone và parse_items thì mỗi khi gặp đơn lỗi (sai số điện thoại, sai định dạng thuốc hoặc thuốc lặp), mã đơn bị tiêu hao và nhảy cóc (ví dụ từ DT0003 nhảy lên DT0005). Kiểm tra xong toàn bộ mới cấp mã đảm bảo mã đơn DTxxxx luôn liên tục và không tạo dữ liệu rác trong orders hoặc by_phone.

So sánh Big-O của tra đơn theo khách (n là tổng số đơn của cả chuỗi, k là số đơn của riêng khách đó):
- Duyệt list toàn bộ đơn: mỗi lần tra phải duyệt cả n đơn nên tốn O(n). Với 30.000 đơn và 3.000 lần tra sẽ lên tới 90.000.000 bước.
- Gom đơn bằng dict by_phone (khóa là số điện thoại, giá trị là list mã đơn): tra thẳng khóa phone trong O(1) trung bình và chỉ sao chép k đơn của riêng khách đó nên tốn O(k). Khi tra 3.000 khách với tổng 30.000 đơn, tổng chi phí chỉ còn O(n), rất nhanh và không duyệt toàn bộ đơn.
- Dùng set khi đọc dòng thuốc giúp kiểm tra thuốc lặp viết khác kiểu (như PARA và para) trong O(1) mỗi dòng, tổng O(m) với m là số dòng thuốc.
