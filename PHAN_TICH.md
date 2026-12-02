# Phân tích và Thiết kế — Lazada Voucher Check CLI

## 1. Phân tích bài toán & Input/Output từng chức năng

Hệ thống quản lý một lô voucher trong đợt khuyến mãi **11.11** của Lazada. Mỗi voucher được biểu diễn bằng một danh sách gồm 2 phần tử: `[mã_voucher, giá_trị]` (giá trị tính bằng nghìn đồng). Do dữ liệu được tổng hợp từ nhiều máy chủ phát hành song song, một mã voucher có thể xuất hiện nhiều lần trong lô.

Kiến trúc được tách thành 2 phần rõ ràng:
- **`voucher.py`**: Chứa toàn bộ hàm nghiệp vụ thuần túy (không gọi `input()`, `print()`, không sử dụng `dict`, `set`, `collections`, và không làm biến đổi danh sách đầu vào khi tra cứu/kiểm tra).
- **`main.py`**: Chứa giao diện dòng lệnh (CLI), xử lý nhập/xuất, bắt lỗi và hiển thị thông báo đúng chuẩn.

---

### 1.1. Input / Output của từng chức năng (trường hợp thường & các bẫy dữ liệu)

#### Chức năng 1 — Xem lô voucher (`view_menu` + `total_value`)

| Trường hợp | Input | Output mong đợi |
| --- | --- | --- |
| Thường — Chọn `1` (Toàn bộ) | Menu chính: `1`, Menu phụ: `1`, lô có $n \ge 1$ voucher | In từng dòng `<stt>. <mã> \| <giá_trị>k` (đánh số từ 1) và dòng cuối `Tổng: <n> voucher, giá trị <tổng>k`. |
| Thường — Chọn `2` ($k$ voucher gần nhất) | Menu chính: `1`, Menu phụ: `2`, nhập $k$ nguyên dương (ví dụ `2`) | In tối đa $\min(k, n)$ voucher phát sau cùng theo thứ tự **mới nhất trước**, định dạng `<stt>. <mã> \| <giá_trị>k`. Lô gốc không đổi. |
| **Bẫy 2** — Lô rỗng (chọn `1` hoặc chọn `2` với $k$ hợp lệ) | Lô `vouchers = []` | In `Lô voucher đang trống.` |
| **Bẫy 4** — Không làm đổi lô | Xem $k$ voucher gần nhất | Chỉ duyệt/tạo lát cắt đảo ngược cục bộ (`vouchers[::-1][:k]`), không gọi `.reverse()` trực tiếp lên `vouchers`. |
| **Bẫy 5** — $k$ không phải số nguyên dương | Nhập `0`, `-3`, `2.5`, `x`, hoặc chuỗi rỗng | In `Lỗi: Số voucher phải là số nguyên dương`, không dừng chương trình. |
| **Bẫy 5** — Chọn sai ở menu phụ | Nhập khác `1` và `2` (ví dụ `3`, `a`) | In `Lựa chọn không hợp lệ.` và quay lại menu chính. |

---

#### Chức năng 2 — Phát thêm voucher (`issue_menu` + `issue`)

| Trường hợp | Input | Output mong đợi |
| --- | --- | --- |
| Thường — Mã mới hoặc mã trùng đều hợp lệ | Mã 8 ký tự chữ/số ASCII bắt đầu bằng `LZ` (không phân biệt hoa/thường, cho phép khoảng trắng đầu/cuối, vd `" lz1x5w6d "`); giá trị thuộc `{10, 20, 50, 100}` | Chuẩn hóa mã in hoa (`LZ1X5W6D`), thêm `[mã, giá_trị]` vào cuối lô (kể cả khi mã đã tồn tại), in `Đã phát <mã> trị giá <giá_trị>k. Lô có <n> voucher.` |
| **Bẫy 3** — Mã sai định dạng | Không đủ/thừa 8 ký tự (`LZ12`, `LZ1X5W6D9`), không bắt đầu bằng `LZ` (`AB12CD34`), chứa ký tự đặc biệt (`LZ1X-W6D`), hoặc chuỗi rỗng `""` | Hàm `issue` ném `ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")`; CLI in `Lỗi: Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ`. Lô giữ nguyên. |
| **Bẫy 3** — Giá trị sai mệnh giá / không phải số nguyên | `30`, `0`, `-10`, `50.0`, `x`, `""` | Hàm `issue` ném `ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")`; CLI in `Lỗi: Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)`. Lô giữ nguyên. |

---

#### Chức năng 3 — Kiểm tra mã trùng (`duplicate_menu` + `find_duplicates_v1`, `find_duplicates_v2`)

| Trường hợp | Input | Output mong đợi |
| --- | --- | --- |
| Thường — Lô có mã trùng | Menu chính: `3`, Menu phụ: `1` (Giải pháp 1) hoặc `2` (Giải pháp 2) | Trả về list bộ `(mã, số_lần)` sắp xếp tăng dần theo mã. CLI in `Mã trùng: <mã_1> (<k1> lần), <mã_2> (<k2> lần), ...` |
| **Bẫy 1** — Một mã phát nhiều lần ($\ge 3$ lần) | Ví dụ `LZ8K2Q1A` xuất hiện 3 lần hoặc `LZ000001` xuất hiện 4 lần | Mỗi mã trùng chỉ xuất hiện **đúng một lần** trong kết quả với tổng số lần chính xác (`LZ8K2Q1A (3 lần)`). |
| **Bẫy 2** — Lô rỗng, lô 1 voucher, hoặc không có mã trùng | `[]`, `[["LZ000001", 10]]`, hoặc các mã đều khác nhau | Hàm trả về `[]`; CLI in `Không có mã trùng.` |
| **Bẫy 4** — Không làm đổi lô | Lô bất kỳ | Thứ tự và nội dung các phần tử trong `vouchers` giữ nguyên tuyệt đối sau khi gọi cả hai hàm. |
| **Bẫy 5** — Chọn sai giải pháp ở menu phụ | Nhập khác `1` và `2` (ví dụ `3`) | In `Lựa chọn không hợp lệ.` và quay lại menu chính. |

---

#### Chức năng 4 — Đo so sánh hai giải pháp (`benchmark_menu` + `benchmark`)

| Trường hợp | Input | Output mong đợi |
| --- | --- | --- |
| Thường | Menu chính: `4` (hàm `benchmark((1000, 2000, 4000))`) | Tạo lô giả lập `make_big_vouchers(n)` cho từng cỡ $n$, đo bằng `timeit` (đơn vị ms). In bảng gồm tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` và 3 dòng số đo kèm hệ số tăng so với dòng liền trước `(x...)`. |

---

#### Chức năng 5 — Thoát & Xử lý menu chính (`main`)

| Trường hợp | Input | Output mong đợi |
| --- | --- | --- |
| Thường — Thoát | Menu chính: `5` | In `Đã khóa lô voucher. Tạm biệt!` và kết thúc vòng lặp. |
| **Bẫy 5** — Nhập sai ở menu chính | Nhập chuỗi bất kỳ ngoài `1..5` (vd `abc`, `0`, `6`, `""`) | In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiển thị lại menu chính. |

---

### 1.2. Luồng chương trình tổng thể (Mã giả)

```text
CHƯƠNG TRÌNH CHÍNH main():
    vouchers <- make_vouchers()   // Khởi tạo bản sao 7 voucher mẫu

    LẶP VÔ HẠN:
        Hiển thị menu chính (1..5)
        Đọc choice từ người dùng (bắt EOFError/KeyboardInterrupt để thoát an toàn)

        NẾU choice == "1":
            Gọi view_menu(vouchers):
                Hiển thị menu phụ: "1. Toàn bộ  2. k voucher gần nhất"
                Đọc sub_choice
                NẾU sub_choice == "1":
                    Nếu vouchers rỗng -> in "Lô voucher đang trống."
                    Ngược lại -> in toàn bộ danh sách và dòng "Tổng: <n> voucher, giá trị <tổng>k"
                NGƯỢC LẠI NẾU sub_choice == "2":
                    Đọc k_text
                    Nếu k_text không phải số nguyên dương -> in "Lỗi: Số voucher phải là số nguyên dương"
                    Ngược lại nếu vouchers rỗng -> in "Lô voucher đang trống."
                    Ngược lại -> lấy tối đa k phần tử cuối theo chiều đảo ngược và in ra
                NGƯỢC LẠI:
                    In "Lựa chọn không hợp lệ."

        NGƯỢC LẠI NẾU choice == "2":
            Gọi issue_menu(vouchers):
                Đọc code_text và value_text
                THỬ:
                    voucher <- issue(vouchers, code_text, value_text)
                    In "Đã phát <mã> trị giá <giá_trị>k. Lô có <len> voucher."
                BẮT ValueError AS err:
                    In "Lỗi: " + err

        NGƯỢC LẠI NẾU choice == "3":
            Gọi duplicate_menu(vouchers):
                Hiển thị menu phụ: "1. Giải pháp 1  2. Giải pháp 2"
                Đọc sub_choice
                Chọn find_duplicates_v1 hoặc find_duplicates_v2 (sai -> in "Lựa chọn không hợp lệ.")
                Nếu kết quả rỗng -> in "Không có mã trùng."
                Ngược lại -> in "Mã trùng: <mã> (<k> lần), ..."

        NGƯỢC LẠI NẾU choice == "4":
            Gọi benchmark_menu():
                rows <- benchmark((1000, 2000, 4000))
                In tiêu đề bảng và từng dòng (kèm tỉ lệ tăng so với kích thước trước)

        NGƯỢC LẠI NẾU choice == "5":
            In "Đã khóa lô voucher. Tạm biệt!"
            THOÁT vòng lặp

        NGƯỢC LẠI:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 2. Đề xuất hai giải pháp tìm mã trùng

> **Ràng buộc kỹ thuật:** Không sử dụng `dict`, `set`, hoặc `collections`; không làm thay đổi danh sách `vouchers` đầu vào; kết quả trả về phải là danh sách các tuple `(mã, số_lần)` với `số_lần >= 2`, sắp xếp tăng dần theo `mã`.

### 2.1. Giải pháp 1 — Vét cạn hai vòng lặp (Brute Force)

#### Ý tưởng
Đây là cách làm truyền thống mà công cụ hiện tại của Lazada đang sử dụng:
1. Duyệt từng voucher ở vị trí `i` từ `0` đến `n - 1`, lấy `current_code = vouchers[i][0]`.
2. **Tránh đếm lặp (Bẫy 1):** Duyệt ngược/từ đầu `j = 0 .. i - 1` để kiểm tra xem `current_code` đã từng xuất hiện trước vị trí `i` chưa. Nếu đã có thì bỏ qua ngay.
3. Nếu đây là lần đầu gặp `current_code`, duyệt tiếp `k = i + 1 .. n - 1` để đếm tổng số lần `current_code` xuất hiện trong toàn bộ lô.
4. Nếu `count >= 2`, đưa `(current_code, count)` vào danh sách `duplicates`.
5. Cuối cùng sắp xếp danh sách `duplicates` tăng dần theo mã rồi trả về.

#### Hình minh họa trên lô mẫu (7 voucher)

Lô mẫu `vouchers`:
```text
Chỉ số:    0           1           2           3           4           5           6
Mã:    [LZ8K2Q1A]  [LZ3M9P0B]  [LZ8K2Q1A]  [LZ7T4R2C]  [LZ3M9P0B]  [LZ1X5W6D]  [LZ8K2Q1A]
```

Diễn biến từng bước của vòng lặp ngoài `i`:
```text
i = 0 (LZ8K2Q1A): Trước i không có -> Đếm từ k = 1..6 thấy thêm ở k=2, k=6 => count = 3 (>= 2) -> Lưu ("LZ8K2Q1A", 3)
i = 1 (LZ3M9P0B): Trước i không có -> Đếm từ k = 2..6 thấy thêm ở k=4      => count = 2 (>= 2) -> Lưu ("LZ3M9P0B", 2)
i = 2 (LZ8K2Q1A): Kiểm tra j = 0..1 thấy trùng ở j = 0 -> BỎ QUA (không đếm lại!)
i = 3 (LZ7T4R2C): Trước i không có -> Đếm từ k = 4..6 không thấy thêm      => count = 1 (< 2)  -> Không lưu
i = 4 (LZ3M9P0B): Kiểm tra j = 0..3 thấy trùng ở j = 1 -> BỎ QUA
i = 5 (LZ1X5W6D): Trước i không có -> Đếm từ k = 6..6 không thấy thêm      => count = 1 (< 2)  -> Không lưu
i = 6 (LZ8K2Q1A): Kiểm tra j = 0..5 thấy trùng ở j = 0 -> BỎ QUA

Trước khi sắp xếp kết quả: [("LZ8K2Q1A", 3), ("LZ3M9P0B", 2)]
Sau khi sắp xếp tăng dần : [("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]
```

#### Mã giả Giải pháp 1
```text
HÀM find_duplicates_v1(vouchers):
    n <- độ_dài(vouchers)
    duplicates <- danh sách rỗng

    VỚI i TỪ 0 ĐẾN n - 1:
        current_code <- vouchers[i][0]

        // Kiểm tra đã xử lý mã này trước vị trí i chưa
        already_checked <- SAI
        VỚI j TỪ 0 ĐẾN i - 1:
            NẾU vouchers[j][0] == current_code:
                already_checked <- ĐÚNG
                DỪNG vòng lặp j
        NẾU already_checked:
            TIẾP TỤC sang i kế tiếp

        // Đếm số lần xuất hiện của current_code trong phần còn lại
        count <- 1
        VỚI k TỪ i + 1 ĐẾN n - 1:
            NẾU vouchers[k][0] == current_code:
                count <- count + 1

        NẾU count >= 2:
            thêm (current_code, count) vào duplicates

    sắp_xếp_tăng_dần(duplicates)
    TRẢ VỀ duplicates
```

---

### 2.2. Giải pháp 2 — Sắp xếp bản sao mã rồi duyệt kề nhau (Sort & Linear Scan)

#### Ý tưởng
Thay vì với mỗi mã lại đi dò toàn bộ lô, ta khai thác tính chất của danh sách đã sắp xếp: **mọi mã giống nhau chắc chắn sẽ nằm liền kề nhau**.
1. Nếu lô rỗng, trả về `[]` ngay.
2. Trích xuất danh sách **bản sao** chỉ gồm các chuỗi mã voucher và sắp xếp tăng dần bằng `sorted(...)` (Timsort, độ phức tạp $O(n \log n)$). Nhờ tạo bản sao mới, danh sách `vouchers` gốc hoàn toàn không bị thay đổi (đảm bảo **Bẫy 4**).
3. Duyệt danh sách `sorted_codes` đúng **một lượt duy nhất** từ trái sang phải, dùng hai biến `current_code` và `count` để đếm độ dài mỗi cụm mã liên tiếp giống nhau:
   - Nếu `sorted_codes[i] == current_code`: tăng `count` lên 1.
   - Ngược lại: kết thúc cụm cũ; nếu `count >= 2` thì lưu `(current_code, count)` vào `duplicates`, rồi đặt lại `current_code = sorted_codes[i]`, `count = 1`.
4. Sau khi kết thúc vòng lặp, kiểm tra nốt cụm cuối cùng (`if count >= 2`).
5. Vì `sorted_codes` đã tăng dần ngay từ đầu, danh sách `duplicates` tự động đúng thứ tự tăng dần mà không cần sắp xếp lại.

#### Hình minh họa trên lô mẫu (7 voucher)

```text
Bước 1 — Lô gốc (giữ nguyên không đổi):
  ["LZ8K2Q1A", "LZ3M9P0B", "LZ8K2Q1A", "LZ7T4R2C", "LZ3M9P0B", "LZ1X5W6D", "LZ8K2Q1A"]

Bước 2 — Trích mã và sắp xếp tăng dần (sorted_codes):
  [ "LZ1X5W6D" | "LZ3M9P0B", "LZ3M9P0B" | "LZ7T4R2C" | "LZ8K2Q1A", "LZ8K2Q1A", "LZ8K2Q1A" ]
    └─ cụm 1 ─┘  └─────── cụm 2 ───────┘  └─ cụm 3 ─┘  └──────────── cụm 4 ──────────────┘
     count = 1         count = 2           count = 1               count = 3
      (bỏ qua)         (>= 2: LƯU)         (bỏ qua)                (>= 2: LƯU)

Bước 3 — Kết quả sau 1 lượt duyệt:
  [("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]
```

#### Mã giả Giải pháp 2
```text
HÀM find_duplicates_v2(vouchers):
    NẾU vouchers rỗng:
        TRẢ VỀ danh sách rỗng

    // Tạo bản sao chỉ gồm các mã và sắp xếp tăng dần (không làm đổi vouchers)
    sorted_codes <- sắp_xếp_tăng_dần([voucher[0] với mọi voucher trong vouchers])

    duplicates <- danh sách rỗng
    current_code <- sorted_codes[0]
    count <- 1

    VỚI i TỪ 1 ĐẾN độ_dài(sorted_codes) - 1:
        NẾU sorted_codes[i] == current_code:
            count <- count + 1
        NGƯỢC LẠI:
            NẾU count >= 2:
                thêm (current_code, count) vào duplicates
            current_code <- sorted_codes[i]
            count <- 1

    // Kiểm tra cụm mã cuối cùng
    NẾU count >= 2:
        thêm (current_code, count) vào duplicates

    TRẢ VỀ duplicates
```

---

## 3. So sánh hai giải pháp & Số đo thực nghiệm

### 3.1. Số đo thực tế trên máy (Chức năng 4 — Python 3.9.6, macOS)

Kết quả đo trực tiếp bằng `benchmark((1000, 2000, 4000))` qua chức năng 4 của `main.py`:

```text
n    | giải pháp 1 (ms) | giải pháp 2 (ms)
1000 | 37.4             | 0.1
2000 | 154.7 (x4.1)     | 0.2 (x1.7)
4000 | 637.4 (x4.1)     | 0.6 (x3.1)
```

Đo trực tiếp bổ sung với lô lớn **$n = 200.000$ voucher** (`make_big_vouchers(200000)`):
- **Giải pháp 2 (đo thực tế):** **`54.7 ms`** ($\approx 0{,}055$ giây) — nhanh hơn ngưỡng yêu cầu $2$ giây khoảng **36 lần**.
- **Giải pháp 1 (ngoại suy từ quy luật $O(n^2)$):** Khi $n$ tăng từ $4.000$ lên $200.000$ (gấp $50$ lần), thời gian tăng khoảng $50^2 = 2.500$ lần:
  $$T_1(200.000) \approx 0{,}6374\text{ giây} \times 2.500 \approx 1.593\text{ giây} \approx 26{,}5\text{ phút}$$

**Nhận xét số đo:**
- Với Giải pháp 1, mỗi lần tăng gấp đôi $n$ ($1.000 \to 2.000 \to 4.000$), thời gian chạy tăng đúng khoảng **$4\times$** (`x4.1`, `x4.1`), khớp hoàn toàn với độ phức tạp lý thuyết $O(n^2)$.
- Với Giải pháp 2, ở kích thước nhỏ thời gian chỉ tính bằng phần mười mili giây (nên dao động nhẹ quanh $2\times$ do nhiễu hệ điều hành), và tăng rất chậm theo $O(n \log n)$: ngay cả ở $200.000$ phần tử cũng chỉ mất `54.7 ms`.

---

### 3.2. Bảng so sánh theo 5 tiêu chí

| Tiêu chí | Giải pháp 1 — Vét cạn (`find_duplicates_v1`) | Giải pháp 2 — Sắp xếp & duyệt kề (`find_duplicates_v2`) |
| --- | --- | --- |
| **1. Tốc độ (Big-O & thực đo)** | **$O(n^2)$** trong trường hợp trung bình & xấu nhất (phần lớn mã là duy nhất, mỗi mã phải dò gần như toàn bộ lô). Thực đo: `37.4 ms` ($n=1.000$) $\to$ `154.7 ms` ($n=2.000$, $\times 4{,}1$) $\to$ `637.4 ms` ($n=4.000$, $\times 4{,}1$). Ngoại suy $n=200.000$: $\approx 26{,}5$ phút. | **$O(n \log n)$** (sắp xếp Timsort $O(n \log n)$ + duyệt 1 lượt $O(n)$). Thực đo: `0.1 ms` ($n=1.000$) $\to$ `0.2 ms` ($n=2.000$) $\to$ `0.6 ms` ($n=4.000$). Thực đo $n=200.000$: **`54.7 ms`** ($\approx 0{,}055$ giây). |
| **2. Bộ nhớ phụ (Big-O)** | **$O(d)$** cho danh sách kết quả ($d \le n/2$ là số mã trùng; $O(1)$ nếu không tính output). Không cần cấp phát bản sao danh sách mã. | **$O(n)$** để lưu bản sao `sorted_codes` gồm $n$ tham chiếu chuỗi mã (và bộ nhớ tạm của Timsort tối đa $n/2$). Với $200.000$ voucher, bộ nhớ phụ chỉ khoảng vài MB — rất nhỏ so với RAM máy chủ hiện đại. |
| **3. Độ dễ đọc** | Khá trực quan về mặt ý niệm "đếm thủ công", nhưng cần tới 2 vòng lặp lồng (kiểm tra đã gặp + đếm) và 1 bước sắp xếp kết quả ở cuối nên code dài dòng hơn. | Ngắn gọn, mạch lạc: 2 bước tách biệt rõ ràng (sắp xếp bản sao mã $\to$ gom nhóm liền kề). Dễ hình dung ngay luồng dữ liệu. |
| **4. Dễ bảo trì** | Dễ mắc lỗi bỏ sót bước chống đếm lặp (Bẫy 1) hoặc quên sắp xếp đầu ra. Khó mở rộng khi cần thống kê thêm theo cụm mã. | Cấu trúc gom nhóm theo cụm liền kề rất chuẩn mực, chỉ có một nơi kiểm tra điều kiện `count >= 2` (cần lưu ý xử lý cụm cuối cùng). Khi sau này học bảng băm (`dict`/`Counter`), cũng dễ đối chiếu kiểm chứng. |
| **5. Phù hợp bối cảnh Lazada 11.11** | **Không phù hợp.** Chỉ dùng được cho lô thử nghiệm nhỏ vài nghìn mã; với lô thật $> 200.000$ mã trước giờ mở bán, chạy mất gần nửa tiếng sẽ làm trễ lịch phát hành. | **Rất phù hợp.** Đáp ứng hoàn toàn ràng buộc không dùng `dict`/`set`, bảo toàn lô gốc, tiêu tốn vài MB RAM nhưng kiểm tra xong $200.000$ mã trong $0{,}055$ giây (dưới ngưỡng $2$ giây rất xa). |

---

### 3.3. Lựa chọn giải pháp cho lô 200.000 mã & Giải thích

**Đề xuất chọn: Giải pháp 2 — Sắp xếp bản sao mã rồi duyệt kề nhau (`find_duplicates_v2`).**

**Lý do lựa chọn:**
1. **Đáp ứng yêu cầu thời gian vận hành trước giờ G (11.11):** Giải pháp 1 có độ phức tạp $O(n^2)$ nên thời gian bùng nổ theo bình phương kích thước lô (~26,5 phút cho 200.000 mã, và nếu lô tăng lên 500.000 mã sẽ lên tới gần 3 giờ). Ngược lại, Giải pháp 2 đạt $O(n \log n)$ và chạy thực tế hết **`54.7 ms`** cho 200.000 mã — nhanh gấp gần **30.000 lần** so với Giải pháp 1 và dư dả dưới giới hạn 2 giây của đề bài.
2. **Sự đánh đổi bộ nhớ hoàn toàn xứng đáng:** Giải pháp 2 dùng thêm $O(n)$ bộ nhớ để chứa bản sao danh sách tham chiếu mã voucher (khoảng vài MB cho 200.000 mã), hoàn toàn không đáng kể trên bất kỳ máy tính hay máy chủ nào, nhưng đổi lại giải quyết triệt để nút thắt cổ chai về CPU.
3. **Đảm bảo tính đúng đắn và an toàn dữ liệu:** Không dùng `dict`/`set`/`collections`, không làm thay đổi thứ tự lô `vouchers` gốc, tự động trả về kết quả theo thứ tự mã tăng dần, xử lý chuẩn xác mọi biên dữ liệu (lô rỗng, 1 voucher, mã trùng lặp nhiều lần).
