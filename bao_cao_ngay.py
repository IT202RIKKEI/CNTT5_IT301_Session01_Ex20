"""Báo cáo cuối ngày của sàn Shopee. Hàm daily_report là bản đang chạy; bạn viết daily_report_fast."""


def daily_report(orders):
    """Có sẵn: bản đang chạy. orders là list dict {"code", "buyer", "amount"}. Không sửa hàm này."""
    total = 0
    for o in orders:
        total += o["amount"]

    buyers = []
    for o in orders:
        if o["buyer"] not in buyers:
            buyers.append(o["buyer"])

    best_buyer, best_spent = None, -1
    for b in buyers:
        spent = 0
        for o in orders:
            if o["buyer"] == b:
                spent += o["amount"]
        if spent > best_spent:
            best_buyer, best_spent = b, spent

    big = []
    for o in orders:
        average = sum(x["amount"] for x in orders) / len(orders)
        if o["amount"] > 2 * average:
            big.append(o["code"])

    orders.sort(key=lambda o: o["amount"], reverse=True)
    return {"total": total, "buyers": len(buyers), "best_buyer": best_buyer,
            "big_orders": big, "largest": orders[0]["code"]}


def daily_report_fast(orders):
    """
    Bản tối ưu: cùng kết quả với daily_report, chạy 200.000 đơn trong 3 giây,
    không sửa list orders gốc và không dùng set/dict/collections để gom khách.
    """
    # Bẫy 4: Ngày không có đơn
    if not orders:
        return {
            "total": 0,
            "buyers": 0,
            "best_buyer": None,
            "big_orders": [],
            "largest": None,
        }

    # 1. Tính tổng doanh thu và trung bình 1 lần duy nhất -> O(n)
    total = sum(o["amount"] for o in orders)
    average = total / len(orders)

    # 2. Tìm các đơn lớn hơn 2 * trung bình và đơn cao nhất (Bẫy 2) -> O(n)
    big_orders = []
    largest_code = orders[0]["code"]
    max_amount = orders[0]["amount"]

    for o in orders:
        amt = o["amount"]
        if amt > 2 * average:
            big_orders.append(o["code"])
        # Dùng dấu '>' nghiêm ngặt để giữ đơn đứng trước nếu bằng giá trị (Bẫy 2)
        if amt > max_amount:
            max_amount = amt
            largest_code = o["code"]

    # 3. Gom nhóm theo khách bằng cách sắp xếp bản sao (buyer, chỉ_số_xuất_hiện, amount) -> O(n log n)
    sorted_records = sorted((o["buyer"], idx, o["amount"])
                            for idx, o in enumerate(orders))

    unique_buyers = 0
    best_buyer = None
    best_spent = -1
    best_first_idx = len(orders)

    curr_buyer = sorted_records[0][0]
    curr_first_idx = sorted_records[0][1]
    curr_spent = 0

    for buyer, idx, amt in sorted_records:
        if buyer == curr_buyer:
            curr_spent += amt
        else:
            # Chốt số liệu của khách vừa duyệt xong
            unique_buyers += 1
            if curr_spent > best_spent or (curr_spent == best_spent and curr_first_idx < best_first_idx):
                best_spent = curr_spent
                best_buyer = curr_buyer
                best_first_idx = curr_first_idx

            # Chuyển sang khách mới
            curr_buyer = buyer
            curr_first_idx = idx
            curr_spent = amt

    # Chốt số liệu cho nhóm khách cuối cùng
    unique_buyers += 1
    if curr_spent > best_spent or (curr_spent == best_spent and curr_first_idx < best_first_idx):
        best_spent = curr_spent
        best_buyer = curr_buyer
        best_first_idx = curr_first_idx

    return {
        "total": total,
        "buyers": unique_buyers,
        "best_buyer": best_buyer,
        "big_orders": big_orders,
        "largest": largest_code,
    }


if __name__ == "__main__":
    def sample():
        return [
            {"code": "DH01", "buyer": "an", "amount": 300000},
            {"code": "DH02", "buyer": "binh", "amount": 1500000},
            {"code": "DH03", "buyer": "an", "amount": 200000},
            {"code": "DH04", "buyer": "chi", "amount": 250000},
            {"code": "DH05", "buyer": "binh", "amount": 100000},
            {"code": "DH06", "buyer": "dung", "amount": 1600000},
            {"code": "DH07", "buyer": "an", "amount": 150000},
        ]
    orders = sample()
    print("Bản đang chạy:", daily_report(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    orders = sample()
    print("Bản của bạn:  ", daily_report_fast(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    print("Ngày chưa có đơn:", daily_report_fast([]))
