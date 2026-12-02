"""Nghiên cứu mở rộng: Đo hiệu năng hàm daily_report với 3.000 đơn bằng cProfile."""
from bao_cao_ngay import daily_report

if __name__ == "__main__":
    n = 3000
    orders = [
        {"code": f"DH{i:05d}", "buyer": f"khach_{i % 750}", "amount": (i % 50 + 1) * 10000}
        for i in range(n)
    ]
    daily_report(orders)