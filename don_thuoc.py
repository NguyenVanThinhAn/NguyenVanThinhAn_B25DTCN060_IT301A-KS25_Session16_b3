"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re

ITEM_PATTERN = re.compile(r"^([A-Za-z0-9]{2,8})\s+[xX](\d+)$")


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def normalize_phone(phone_text):
    """Chuẩn hóa và kiểm tra số điện thoại: 10 chữ số, bắt đầu bằng 0."""
    # Ý tưởng: bỏ khoảng trắng rồi kiểm tra đúng 10 chữ số và ký tự đầu là '0'.
    # Độ phức tạp: thời gian O(1), bộ nhớ phụ O(1).
    phone = phone_text.replace(" ", "").strip()
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    # Ý tưởng: tách theo dấu phẩy, kiểm tra định dạng từng dòng bằng regex, và dùng set để phát hiện thuốc lặp sau khi đổi chữ hoa.
    # Độ phức tạp: thời gian O(m), bộ nhớ phụ O(m) với m là số dòng thuốc.
    items = []
    seen = set()
    for raw_part in text.split(","):
        part = raw_part.strip()
        match = ITEM_PATTERN.match(part)
        if not match:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        code = match.group(1).upper()
        qty = int(match.group(2))
        if qty < 1 or qty > 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")

        seen.add(code)
        items.append((code, qty))

    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    # Ý tưởng: kiểm tra số điện thoại và dòng thuốc trước rồi mới cấp mã đơn để đơn lỗi không làm nhảy book["next"]; gom mã đơn vào by_phone bằng setdefault.
    # Độ phức tạp: thời gian trung bình O(m), bộ nhớ phụ O(m).
    phone = normalize_phone(phone_text)
    items = parse_items(items_text)

    order_id = f"DT{book['next']:04d}"
    book["next"] += 1
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    return order_id


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    # Ý tưởng: tra thẳng khóa phone trong dict by_phone thay vì duyệt toàn bộ đơn.
    # Độ phức tạp: thời gian trung bình O(k) (sao chép list k đơn của riêng khách đó), tra cứu dict O(1).
    phone = normalize_phone(phone_text)
    order_ids = book["by_phone"].get(phone)
    if not order_ids:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    # Ý tưởng: lấy danh sách mã đơn của khách, cộng dồn số lượng từng thuốc vào dict totals rồi chọn thuốc lớn nhất (so sánh > để ưu tiên thuốc xuất hiện trước).
    # Độ phức tạp: thời gian O(t), bộ nhớ phụ O(u) với t là tổng số dòng thuốc của khách, u là số thuốc khác nhau.
    order_ids = orders_of(book, phone_text)
    totals = {}
    for order_id in order_ids:
        for code, qty in book["orders"][order_id]["items"]:
            totals[code] = totals.get(code, 0) + qty

    best_code = None
    best_qty = 0
    for code, qty in totals.items():
        if qty > best_qty:
            best_code = code
            best_qty = qty
    return (best_code, best_qty)


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    # Ý tưởng: xóa đơn khỏi dict orders và gỡ mã đơn khỏi list của khách trong by_phone; nếu khách không còn đơn nào thì xóa luôn khóa phone khỏi by_phone.
    # Độ phức tạp: thời gian O(k) với k là số đơn của riêng khách đó, bộ nhớ phụ O(1).
    order_id = order_text.strip().upper()
    if order_id not in book["orders"]:
        raise ValueError(f"Không có đơn {order_id}")

    phone = book["orders"].pop(order_id)["phone"]
    phone_orders = book["by_phone"][phone]
    phone_orders.remove(order_id)
    if not phone_orders:
        del book["by_phone"][phone]
    return phone
