# Phân tích và thiết kế: màn hình bếp Jollibee

Tài liệu tham khảo để học; đề quy định AI-0, người học cần tự viết bài nộp và tự đo trên máy của mình.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem màn hình | Lựa chọn `"1"` (str) | In từng tuple mã, món theo thứ tự cũ đến mới và số đơn k/6 | Nếu rỗng, chỉ in `Đang hiện 0/6 đơn` |
| Thêm đơn | `"2"`, tên món (str) | Chuẩn hóa bằng strip; `add_order` trả về (đơn mới, đơn rời hoặc None). CLI in thông báo thêm thành công | Khi đủ 6, báo mã đơn cũ nhất rời màn hình; tên rỗng hoặc dài hơn 40 ký tự báo `Lỗi: Tên món phải có từ 1 đến 40 ký tự`, không tăng issued |
| Bếp làm xong | `"3"`, mã (str) | `finish` trả về tuple đơn bị xóa; CLI in `Đã xong <mã>: <món>.` | Bỏ khoảng trắng, viết hoa mã. Mã không tồn tại báo `Lỗi: Đơn <mã> không có trên màn hình` |
| Đo | `"4"`; sizes là iterable số nguyên dương, m là số nguyên không âm (mặc định 20000) | `bench_window` trả list tuple (n, ms del, ms slice, ms deque); CLI in bảng | Nếu m < N, cả ba hàm giữ mọi phần tử theo thứ tự. N dương là điều kiện đầu vào của các hàm so sánh có sẵn |
| Thoát | `"5"` | In `Bếp đóng ca. Tạm biệt!` và kết thúc | Menu sai báo `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi lặp lại |

Các hàm nghiệp vụ không nhập/xuất console. `Board` lưu `orders` (deque các tuple `(str, str)`) và `issued` (int). `make_board()` tạo Board 5 đơn mẫu. `keep_last_del` và `keep_last_slice` trả list số nguyên; `keep_last_deque` trả deque, cả ba nhận n, m và giữ các số cuối của range(m). Không tái sử dụng mã khi đơn bị xóa. Mã có tối thiểu ba chữ số, ví dụ JB001; sau 999 là JB1000 để tránh trùng.

## 2. Luồng chương trình

1. Khởi tạo board bằng make_board().
2. Lặp: in menu, đọc và strip lựa chọn.
3. Nếu 1, duyệt orders từ trái sang phải; in số lượng.
4. Nếu 2, đọc tên món, strip và kiểm tra độ dài 1–40. Nếu đầy, lưu tuple đầu deque trước khi append. Tăng issued, tạo mã, append, trả đơn mới và đơn rời. CLI in các thông báo.
5. Nếu 3, đọc mã, strip và upper; tìm tuple có mã tương ứng, remove và trả tuple. Nếu không thấy thì raise ValueError.
6. Nếu 4, đo ba hàm bằng cùng m và N, in bảng ms.
7. Nếu 5, in lời chào rồi break. Lựa chọn khác báo lỗi menu.
8. Bắt ValueError ở CLI để in lỗi và tiếp tục, không dừng chương trình.

### Chạy tay các thao tác quan trọng

| Thao tác | Mã đơn trên màn hình (cũ → mới) | issued | Kết quả |
|---|---|---:|---|
| make_board | JB001, JB002, JB003, JB004, JB005 | 5 | 5/6 |
| Thêm Cơm gà sốt cay | JB001, JB002, JB003, JB004, JB005, JB006 | 6 | Không có đơn rời |
| Thêm Khoai tây chiên | JB002, JB003, JB004, JB005, JB006, JB007 | 7 | JB001 rời màn hình |
| finish(" jb004 ") | JB002, JB003, JB005, JB006, JB007 | 7 | Xong JB004 |
| finish("JB001") | Không đổi | 7 | ValueError |
| Thêm "   " | Không đổi | 7 | ValueError |
| Thêm Nước cam | JB002, JB003, JB005, JB006, JB007, JB008 | 8 | Không có đơn rời |

## 3. Ba cách giữ N phần tử gần nhất

Giả sử N > 0, m >= 0. Big-O tính theo số tham chiếu phần tử, không tính độ dài nội dung món.

| Cách | Mỗi lần thêm (Big-O theo N) | m lần thêm |
|---|---|---|
| del items[0] | O(1) khấu hao khi chưa đầy; O(N) khi đầy vì dịch N-1 tham chiếu | O(m + max(0,m-N) × N); O(mN) khi m đủ lớn |
| cắt lát | O(min(k,N)) ở lần thêm k, do tạo list mới | O(m × min(m,N)); O(mN) khi m >= N |
| deque(maxlen) | O(1) mỗi lần thêm, tự loại phần tử đầu khi đầy | O(m) |

Cách del giữ bộ nhớ O(N) và phải dồn phần tử khi đầy; cắt lát tạo list mới mỗi vòng, bộ nhớ tạm O(N), sao chép tham chiếu; deque không dồn cả dãy, giữ O(N) phần tử. Chính xác hơn, nếu m < N thì cả ba chỉ lưu O(m) phần tử, và deque không cấp trước N ô.

### Kết quả đo thật

Python 3.13.5; Linux x86-64; CPU AMD EPYC 9V74 80-Core Processor (môi trường thực thi). Dùng timeit.repeat, repeat=5, number=1; trung vị 5 mẫu nhân 1000 để đổi giây sang ms. Không tính thời gian in. m=20.000. Đây không phải số đo trên máy cá nhân của người học.

| N | del items[0] (ms) | cắt lát (ms) | deque (ms) |
|---:|---:|---:|---:|
| 1000 | 2.605 | 28.284 | 0.526 |
| 2000 | 3.912 | 53.348 | 0.523 |
| 4000 | 6.843 | 99.156 | 0.507 |

### Tỉ lệ thời gian khi N gấp đôi

| N | del | Cắt lát | deque |
|---|---:|---:|---:|
| 1000 → 2000 | 1.50 lần | 1.89 lần | 0.99 lần |
| 2000 → 4000 | 1.75 lần | 1.86 lần | 0.97 lần |

Cắt lát và del chậm dần khi N tăng, nhưng không nhất thiết đúng hai lần vì m cố định, chi phí vòng lặp, cấp phát bộ nhớ và số lần deque/list đầy khác nhau. Deque gần như không đổi; dao động nhỏ do môi trường đo. Các số liệu cần đo lại trên máy nộp bài.

## 4. finish và kết luận

finish duyệt deque tìm mã (tối đa N phép so sánh mã), sau đó remove tìm tuple và xóa phần tử giữa. Tổng thời gian O(N), bộ nhớ phụ O(1). N=6 nên chi phí nhỏ. Với N=100.000, tìm/xóa có thể phải duyệt hoặc dịch nhiều tham chiếu, không thích hợp cho thao tác hoàn thành thường xuyên. Nếu được đổi cấu trúc, cân nhắc OrderedDict (mã → món), hỗ trợ xóa theo mã và loại đơn cũ nhất trung bình O(1), hoặc dict kết hợp danh sách liên kết đôi. Chỉ thêm dict vào deque không tự làm remove thành O(1).

Kết luận: dùng deque(maxlen=6) cho màn hình và deque(maxlen=N) cho báo cáo chỉ cần giữ N sự kiện gần nhất. Việc tự loại đơn cũ chỉ là loại khỏi màn hình, không phải xác nhận đã nấu xong.

## 5. Kiểm tra các bẫy

| Đầu vào | Mong đợi | Kết quả kiểm tra tham khảo |
|---|---|---|
| 5 đơn, thêm JB006 rồi JB007 | None, sau đó JB001 bị loại | Đạt |
| Xong JB004 rồi thêm khi còn chỗ | Không loại đơn nào | Đạt |
| keep_last_deque(5,2) | deque([0,1], maxlen=5) | Đạt |
| keep_last_deque(3,10) | deque([7,8,9], maxlen=3) | Đạt |
| Tên trống hoặc 41 ký tự | ValueError; issued không đổi | Đạt |
| Mã thường, mã không tồn tại | Chuẩn hóa; lỗi đúng đặc tả | Đạt |
| Menu sai, chức năng 4, thoát | Báo lỗi, tiếp tục, in bảng, thoát | Đạt |

Đã chạy python kiem_tra.py: 5/5 mục đạt với bộ kiểm tra tham khảo độc lập. Không tải được tệp gốc trong môi trường thực thi; khi tự làm, giữ nguyên tệp kiem_tra.py gốc từ GitHub của giảng viên và chạy lại. Không coi kết quả này là chứng nhận đã chạy bộ kiểm tra gốc.
