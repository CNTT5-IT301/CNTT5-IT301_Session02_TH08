"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""
    # Chuẩn hóa mã voucher: xóa khoảng trắng hai đầu và chuyển sang chữ in hoa
    code = code_text.strip().upper()
    if len(code) != 8 or not code.startswith("LZ") or not (code.isascii() and code.isalnum()):
        raise ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    # Kiểm tra giá trị voucher phải là số nguyên nằm trong tập mệnh giá hợp lệ
    raw_value = value_text.strip()
    if not (raw_value.isascii() and raw_value.isdigit()):
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")
    value = int(raw_value)
    if value not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    # Thêm voucher mới vào cuối lô (cho phép trùng mã) và trả về voucher vừa phát
    new_voucher = [code, value]
    vouchers.append(new_voucher)
    return new_voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    total = 0
    for voucher in vouchers:
        total += voucher[1]
    return total


def find_duplicates_v1(vouchers):
    """Giải pháp 1. List bộ (mã, số lần xuất hiện) của các mã xuất hiện từ 2 lần, xếp tăng dần theo mã;
    không làm đổi vouchers."""
    # Cách tiếp cận vét cạn O(n^2): với từng vị trí i, bỏ qua nếu mã đã xuất hiện trước đó,
    # ngược lại đếm số lần xuất hiện trên phần còn lại của lô.
    batch_size = len(vouchers)
    duplicates = []
    for i in range(batch_size):
        current_code = vouchers[i][0]

        # Kiểm tra mã đã từng xuất hiện trước vị trí i chưa để tránh báo trùng nhiều lần
        already_checked = False
        for j in range(i):
            if vouchers[j][0] == current_code:
                already_checked = True
                break
        if already_checked:
            continue

        # Đếm tổng số lần mã xuất hiện trong lô (tính từ vị trí i trở đi)
        count = 1
        for k in range(i + 1, batch_size):
            if vouchers[k][0] == current_code:
                count += 1
        if count >= 2:
            duplicates.append((current_code, count))

    # Sắp xếp kết quả theo mã tăng dần
    duplicates.sort()
    return duplicates


def find_duplicates_v2(vouchers):
    """Giải pháp 2: cùng đầu ra với giải pháp 1, cách làm khác và nhanh hơn rõ rệt khi lô lớn."""
    # Cách tiếp cận sắp xếp rồi duyệt kề nhau O(n log n):
    # Tạo danh sách bản sao chỉ chứa mã voucher và sắp xếp tăng dần (không làm đổi vouchers).
    if not vouchers:
        return []

    sorted_codes = sorted(voucher[0] for voucher in vouchers)
    duplicates = []
    current_code = sorted_codes[0]
    count = 1

    # Duyệt một lượt duy nhất; các mã giống nhau đã đứng liền kề sau khi sắp xếp
    for i in range(1, len(sorted_codes)):
        if sorted_codes[i] == current_code:
            count += 1
        else:
            if count >= 2:
                duplicates.append((current_code, count))
            current_code = sorted_codes[i]
            count = 1

    # Xử lý nhóm mã cuối cùng sau khi kết thúc vòng lặp
    if count >= 2:
        duplicates.append((current_code, count))

    return duplicates


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for size in sizes:
        sample_batch = make_big_vouchers(size)
        # Đo thời gian chạy của từng giải pháp bằng timeit và đổi từ giây sang mili giây
        elapsed_v1_ms = timeit.timeit(lambda: find_duplicates_v1(sample_batch), number=number) * 1000 / number
        elapsed_v2_ms = timeit.timeit(lambda: find_duplicates_v2(sample_batch), number=number) * 1000 / number
        results.append((size, elapsed_v1_ms, elapsed_v2_ms))
    return results
