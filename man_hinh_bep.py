import timeit
from collections import deque

SCREEN_SIZE = 6


class Board:
    def __init__(self):
        self.orders = deque(maxlen=SCREEN_SIZE)
        self.issued = 0


def add_order(board, text):
    dish = text.strip()
    if not 1 <= len(dish) <= 40:
        raise ValueError("Tên món phải có từ 1 đến 40 ký tự")

    # Ghi nhớ đơn cũ nhất trước khi append tự động loại bỏ nó.
    removed = board.orders[0] if len(board.orders) == board.orders.maxlen else None
    board.issued += 1
    order = (f"JB{board.issued:03d}", dish)
    board.orders.append(order)
    return order, removed


def make_board():
    board = Board()
    for item in ["Gà giòn 2 miếng", "Mì Ý sốt bò", "Burger tôm", "Gà giòn 1 miếng", "Kem sundae"]:
        add_order(board, item)
    return board


def finish(board, text):
    code = text.strip().upper()
    # Tìm và xóa theo mã: O(N), với màn hình chỉ có 6 đơn.
    for order in board.orders:
        if order[0] == code:
            board.orders.remove(order)
            return order
    raise ValueError(f"Đơn {code} không có trên màn hình")


def keep_last_del(n, m):
    items = []
    for k in range(m):
        if len(items) == n:
            del items[0]
        items.append(k)
    return items


def keep_last_slice(n, m):
    items = []
    for k in range(m):
        items.append(k)
        items = items[-n:]
    return items


def keep_last_deque(n, m):
    # maxlen tự giới hạn kích thước; mỗi lần thêm O(1).
    items = deque(maxlen=n)
    for k in range(m):
        items.append(k)
    return items


def bench_window(sizes, m=20000):
    # Mỗi mẫu đo đúng một lần xử lý m phần tử; lấy trung vị 5 mẫu.
    rows = []
    for n in sizes:
        times = []
        for method in (keep_last_del, keep_last_slice, keep_last_deque):
            samples = timeit.repeat(lambda: method(n, m), repeat=5, number=1)
            times.append(sorted(samples)[2] * 1000)
        rows.append((n, *times))
    return rows
