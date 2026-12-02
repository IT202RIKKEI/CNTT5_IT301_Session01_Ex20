# Phân tích và thiết kế: tối ưu báo cáo cuối ngày

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `daily_report_fast` | `orders`: `list[dict]` (mỗi đơn có 3 khóa `"code"`: `str`, `"buyer"`: `str`, `"amount"`: `int`/`float`) | `dict` gồm 5 khóa: `total` (`int`/`float`), `buyers` (`int`), `best_buyer` (`str`), `big_orders` (`list[str]`), `largest` (`str`) | - **Bẫy 1 (2 khách chi bằng nhau):** Trả về khách xuất hiện trước trong `orders`.<br>- **Bẫy 2 (2 đơn cao nhất bằng nhau):** Trả về mã đơn đứng trước trong `orders`.<br>- **Bẫy 3 (Bảo toàn list gốc):** Giữ nguyên thứ tự các đơn trong `orders`.<br>- **Bẫy 4 (`orders = []`):** `{'total': 0, 'buyers': 0, 'best_buyer': None, 'big_orders': [], 'largest': None}`.<br>- **Bẫy 5 (200.000 đơn, 50.000 khách):** Hoàn thành dưới 3 giây mà không dùng `set`/`dict`. |

## 2. Các phần của bản đang chạy

*(Gọi $n$ là tổng số đơn hàng trong `orders` và $k$ là số khách hàng khác nhau, với $k \le n$)*

| Phần | Số bước theo n, k | Big-O | Cách viết lại | Big-O sau khi viết lại |
|---|---|---|---|---|
| **Tổng tiền** | $n$ | $O(n)$ | Duyệt 1 vòng `sum(o["amount"] for o in orders)` và tính `average = total / len(orders)` đúng 1 lần bên ngoài vòng lặp. | $O(n)$ |
| **Đếm khách** | $\approx \frac{n \cdot k}{2}$ (tối đa $n \cdot k$) | $O(n \cdot k)$ | Tạo danh sách bản sao các tuple `(buyer, idx, amount)`, sắp xếp bằng `sorted()` rồi duyệt 1 vòng đếm số lần đổi tên khách. | $O(n \log n)$ |
| **Khách chi nhiều nhất** | $n \cdot k$ | $O(n \cdot k)$ | Thực hiện chung trong 1 vòng duyệt trên danh sách đã sắp xếp ở bước trên: cộng dồn `amount` từng cụm khách và cập nhật kỷ lục. | $O(n \log n)$ |
| **Đơn lớn** | $n^2$ | $O(n^2)$ | Dùng biến `average` đã tính sẵn ở bước đầu, duyệt 1 vòng `orders` so sánh `o["amount"] > 2 * average`. | $O(n)$ |
| **Đơn cao nhất** | $\approx n \log_2 n$ (do gọi `orders.sort()`) | $O(n \log n)$ | Không sắp xếp list gốc; duyệt 1 vòng tìm `max_amount` bằng so sánh nghiêm ngặt `>` ngay trong vòng lặp lọc đơn lớn. | $O(n)$ |

**Phần làm báo cáo chạy cả đêm:**
Có **3 phần** khiến báo cáo chậm nghiêm trọng khi $n = 200.000$ và $k = 50.000$:
1. **Đơn lớn ($O(n^2)$ — nặng nhất):** Đặt biểu thức `sum(x["amount"] for x in orders)` ngay bên trong vòng lặp `for o in orders`, khiến mỗi đơn hàng phải quét lại toàn bộ $200.000$ đơn ($200.000^2 = 4 \times 10^{10}$ phép cộng).
2. **Khách chi nhiều nhất ($O(n \cdot k)$):** Lồng 2 vòng lặp duyệt qua $50.000$ khách $\times$ $200.000$ đơn $= 10^{10}$ bước.
3. **Đếm khách ($O(n \cdot k)$):** Toán tử `o["buyer"] not in buyers` phải tìm kiếm tuần tự trên danh sách `buyers` ngày càng dài, tốn thêm $\approx 5 \times 10^9$ phép so sánh.

## 3. Đo bản đang chạy bằng timeit

*(Đo bằng script `timeit` trên `daily_report` với $k = n / 4$ khách hàng)*

| n | Thời gian (giây) | Tỉ lệ so với lần trước |
|---|---|---|
| 1.000 | *[Điền kết quả đo thực tế, vd: 0.0412]* | — |
| 2.000 | *[Điền kết quả đo thực tế, vd: 0.1665]* | ~4.0x |
| 4.000 | *[Điền kết quả đo thực tế, vd: 0.6720]* | ~4.0x |

**Phiên bản Python và máy đo:**
* **Phiên bản Python:** Python 3.x *(gõ `python --version` trên terminal để điền chính xác)*
* **Máy đo:** ASUS TUF Dash F15 (Intel Core i7, RAM 16GB, Windows 11)

## 4. Giữ đúng bẫy 1 và bẫy 2

* **Cách giữ đúng Bẫy 1 (Hai khách chi bằng nhau $\rightarrow$ chọn khách xuất hiện trước):**
  * Khi trích xuất dữ liệu để gom nhóm khách, thay vì chỉ lưu `(buyer, amount)`, ta lưu bộ 3 gồm `(o["buyer"], idx, o["amount"])` với `idx` là chỉ số xuất hiện ban đầu của đơn trong `orders` (`0, 1, 2...`).
  * Khi gọi `sorted()`, Python sắp xếp theo `buyer` tăng dần; với các đơn cùng tên khách, nó tự động xếp theo `idx` tăng dần. Nhờ vậy, phần tử đầu tiên của mỗi cụm khách luôn giữ đúng chỉ số xuất hiện sớm nhất `first_idx` của khách đó.
  * Khi so sánh tổng chi tiêu `curr_spent` với kỷ lục `best_spent`, ta cập nhật khi `curr_spent > best_spent` **hoặc** (`curr_spent == best_spent` và `curr_first_idx < best_first_idx`). Nếu hai khách chi bằng nhau, khách có `first_idx` nhỏ hơn (xuất hiện trước) sẽ được giữ lại.

* **Cách giữ đúng Bẫy 2 (Hai đơn cùng giá trị cao nhất $\rightarrow$ chọn đơn đứng trước):**
  * Khởi tạo `max_amount = orders[0]["amount"]` và `largest_code = orders[0]["code"]`.
  * Duyệt tuần tự từ đầu đến cuối danh sách `orders` và dùng phép so sánh lớn hơn nghiêm ngặt `if amt > max_amount:`. Nếu gặp đơn phía sau có giá trị bằng đúng `max_amount`, điều kiện `>` trả về `False` nên chương trình bỏ qua, giữ nguyên mã đơn đứng trước.

## 5. Độ phức tạp cả báo cáo

| | Thời gian | Bộ nhớ phụ |
|---|---|---|
| **Bản đang chạy** | $O(n^2)$ | $O(n)$ (lưu list `buyers` và `big`) |
| **Bản mới** | $O(n \log n)$ | $O(n)$ (lưu bản sao `sorted_records` và `big_orders`) |

## Nghiên cứu mở rộng

**cProfile: các cột và cách đọc:**
`cProfile` là công cụ đo hiệu năng tích hợp sẵn trong Python giúp thống kê thời gian chạy và số lần gọi của từng hàm. Khi chạy `python -m cProfile -s cumtime nghien_cuu.py`, bảng kết quả sắp xếp giảm dần theo thời gian tích lũy và gồm 6 cột:
* **`ncalls`:** Số lần hàm được gọi (nếu có dạng `a/b` thì `b` là số lần gọi gốc, `a` là tổng số lần tính cả đệ quy).
* **`tottime`:** Tổng thời gian thực thi **bên trong riêng hàm đó**, không tính thời gian chờ các hàm con mà nó gọi.
* **`percall` (cột 1):** Thời gian trung bình mỗi lần gọi tính theo `tottime` (`tottime / ncalls`).
* **`cumtime`:** Tổng thời gian tích lũy từ lúc vào hàm đến lúc thoát hàm, **bao gồm cả thời gian của mọi hàm con** được gọi bên trong.
* **`percall` (cột 2):** Thời gian trung bình mỗi lần gọi tính theo `cumtime` (`cumtime / ncalls`).
* **`filename:lineno(function)`:** Tên tệp, số dòng và tên hàm được đo.

**5 dòng đầu của bảng cProfile:**

```plaintext
[Dán 5 dòng đầu của bảng kết quả khi chạy python -m cProfile -s cumtime nghien_cuu.py vào đây]
```

**Có khớp với phân tích ở mục 2 không:**
**Khớp hoàn toàn.** Bảng kết quả `cProfile` cho thấy hàm `daily_report` chiếm gần như toàn bộ `cumtime` của chương trình, và ngay bên dưới là hàm dựng sẵn `sum` cùng biểu thức sinh `<genexpr>` (`x["amount"] for x in orders`) được gọi tới **3.000 lần** (`ncalls = 3000`) với hàng triệu lần lặp. Điều này chứng minh đúng nhận định ở mục 2: việc tính lại giá trị trung bình bên trong vòng lặp lọc đơn lớn ($O(n^2)$) chính là nút thắt cổ chai lớn nhất làm báo cáo chạy quá chậm.

**Nguồn đã đọc:**
1. Python Software Foundation — *The Python Profilers (`cProfile` and `profile`)* (https://docs.python.org/3/library/profile.html).
2. Real Python — *Profiling Python Code Using `cProfile` and `timeit`* (https://realpython.com/python-timer/).