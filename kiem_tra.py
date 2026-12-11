"""Bộ kiểm tra tham khảo độc lập, không phải tệp gốc của giảng viên."""
import inspect
import subprocess
import sys
from collections import deque
from man_hinh_bep import add_order, make_board, finish, keep_last_del, keep_last_slice, keep_last_deque, bench_window


def expect_error(fn, message):
    try:
        fn()
    except ValueError as error:
        assert str(error) == message
    else:
        raise AssertionError("Thiếu ValueError")


def check_add():
    board = make_board()
    assert len(board.orders) == 5
    assert add_order(board, " Cơm gà sốt cay ") == (("JB006", "Cơm gà sốt cay"), None)
    assert add_order(board, "Khoai tây chiên") == (("JB007", "Khoai tây chiên"), ("JB001", "Gà giòn 2 miếng"))
    assert isinstance(board.orders, deque) and board.orders.maxlen == 6
    assert [code for code, _ in board.orders] == [f"JB{i:03d}" for i in range(2, 8)]
    for bad in ("", "  ", "a" * 41):
        expect_error(lambda: add_order(board, bad), "Tên món phải có từ 1 đến 40 ký tự")
    assert board.issued == 7


def check_finish():
    board = make_board()
    assert finish(board, " jb004 ") == ("JB004", "Gà giòn 1 miếng")
    for bad in ("JB004", "jb999"):
        expect_error(lambda: finish(board, bad), f"Đơn {bad.upper()} không có trên màn hình")
    assert add_order(board, "A")[1] is None
    assert add_order(board, "B")[1] is None
    assert add_order(board, "C")[1][0] == "JB001"
    assert [code for code, _ in board.orders] == ["JB002", "JB003", "JB005", "JB006", "JB007", "JB008"]


def check_keep():
    for n, m in ((3, 10), (5, 5), (5, 2), (1, 4), (5, 0)):
        result = keep_last_deque(n, m)
        expected = list(range(max(0, m-n), m))
        assert isinstance(result, deque) and result.maxlen == n
        assert list(result) == keep_last_del(n, m) == keep_last_slice(n, m) == expected
    source = inspect.getsource(keep_last_deque)
    assert "maxlen" in source and "popleft" not in source and "del " not in source


def check_bench():
    for sizes, m in (((50, 100), 2000), ((1000, 4000), 20000)):
        rows = bench_window(sizes, m)
        assert [row[0] for row in rows] == list(sizes)
        assert all(len(row) == 4 and min(row[1:]) > 0 for row in rows)
    assert rows[1][2] > 2 * rows[0][2]
    assert rows[1][3] < 3 * rows[0][3]


def check_cli():
    keys = "1\n2\nCơm gà sốt cay\n2\nKhoai tây chiên\n1\n3\njb004\n3\nJB001\n2\n   \n2\nNước cam\n1\nx\n4\n5\n"
    result = subprocess.run([sys.executable, "main.py"], input=keys, encoding="utf-8", capture_output=True, timeout=10)
    assert result.returncode == 0, result.stderr
    expected = ["Đang hiện 5/6 đơn", "Đã thêm JB006: Cơm gà sốt cay.", "Đã thêm JB007: Khoai tây chiên.", "JB001 rời màn hình.", "Đang hiện 6/6 đơn", "Đã xong JB004: Gà giòn 1 miếng.", "Lỗi: Đơn JB001 không có trên màn hình", "Lỗi: Tên món phải có từ 1 đến 40 ký tự", "Đã thêm JB008: Nước cam.", "JB008 | Nước cam", "Đang hiện 6/6 đơn", "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.", "n | del items[0] (ms) | cắt lát (ms) | deque (ms)", "Bếp đóng ca. Tạm biệt!"]
    pos = 0
    for message in expected:
        index = result.stdout.find(message, pos)
        assert index >= 0, message
        pos = index + len(message)
    assert "rời màn hình" not in result.stdout.split("Đã thêm JB008", 1)[1]


if __name__ == "__main__":
    checks = (check_add, check_finish, check_keep, check_bench, check_cli)
    passed = 0
    for check in checks:
        try:
            check()
        except Exception as error:
            print(f"CHƯA ĐẠT | {check.__name__}: {error}")
        else:
            passed += 1
            print(f"ĐẠT | {check.__name__}")
    print(f"Kết quả: {passed}/{len(checks)} mục đạt (bộ tham khảo)")
    sys.exit(0 if passed == len(checks) else 1)
