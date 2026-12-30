# Phân tích lỗi: công cụ kiểm tra hàm phải báo lỗi

## 1. Chạy tay lời gọi thứ ba (giá là chữ)

Lời gọi thứ ba là:

```python
expect_error(set_price, (prices, "SP01", "ba mươi"), ValueError)
```

Trong `set_price`, Python thực hiện điều kiện `price <= 0`. Vì `price` là chuỗi `"ba mươi"` còn `0` là số nguyên, Python không thể so sánh hai kiểu dữ liệu này bằng toán tử `<=`, nên phát sinh `TypeError` (không phải `ValueError`). Lỗi xảy ra ngay tại phép so sánh `price <= 0`, trước khi chương trình kiểm tra mã hàng hoặc cập nhật giá.

Mã cũ dùng `except Exception as error`, vì vậy `TypeError` bị nhánh này bắt. Do `text` mặc định là chuỗi rỗng và chuỗi rỗng luôn nằm trong mọi chuỗi, điều kiện `text not in str(error)` là sai. Chương trình thoát khỏi khối `except`, chạy đến `return "đạt"` và đánh dấu nhầm bài kiểm thử là đạt.

## 2. Lỗi bắt loại lỗi quá rộng

Dòng gây lỗi logic là:

```python
except Exception as error:
```

`Exception` là lớp cha rộng của phần lớn ngoại lệ thông thường. Bắt lớp này mà không so sánh loại lỗi thực tế với `error_type` khiến `TypeError`, `AttributeError` hoặc `NameError` cũng có thể bị hiểu nhầm là lỗi mà test đang chờ. Vì vậy lỗi lập trình, chẳng hạn gõ nhầm tên phương thức, có thể bị che giấu.

Cần bắt đúng loại lỗi mong đợi trước:

```python
except error_type as error:
```

Sau đó dùng một nhánh `except Exception as error` riêng để báo rằng hàm phát sinh sai loại lỗi. Cách bắt theo `error_type` vẫn chấp nhận lớp con của loại lỗi được yêu cầu, giống hành vi của `pytest.raises`.

## 3. Chạy tay lời gọi thứ tư (không báo lỗi)

Lời gọi thứ tư là:

```python
expect_error(set_price, (prices, "SP01", 45), ValueError)
```

Hàm `set_price` lần lượt:

1. Kiểm tra `45 <= 0`; kết quả sai nên không phát sinh `ValueError`.
2. Kiểm tra `"SP01" not in prices`; kết quả sai vì mã hàng có trong từ điển.
3. Thực hiện `prices[code] = price` và kết thúc bình thường.
4. Quay lại `expect_error`; không có ngoại lệ nên không chạy vào bất kỳ nhánh `except` nào.
5. Mã cũ chạy đến `return "đạt"` ở cuối hàm, dẫn đến kết quả sai.

Lệnh `return "đạt"` đặt ở cuối hàm cũ là sai vì nó được thực hiện cả khi hàm được kiểm tra không báo lỗi. Trong phiên bản sửa, chỉ trả `"đạt"` bên trong nhánh bắt đúng `error_type` và sau khi thông điệp đạt yêu cầu.

## 4. Các lối ra của hàm sau khi sửa

Hàm có bốn lối ra:

| Tình huống | Điều kiện | Chuỗi trả về |
|---|---|---|
| Đúng loại lỗi, đúng nội dung | Bắt được `error_type` và `text` nằm trong `str(error)` | `đạt` |
| Đúng loại lỗi, sai nội dung | Bắt được `error_type` nhưng `text` không nằm trong `str(error)` | `không đạt: lời báo lỗi '...' không chứa '...'` |
| Sai loại lỗi | Không bắt được `error_type` nhưng bắt được một `Exception` khác | `không đạt: báo <loại lỗi thật>, chờ <loại lỗi đã hẹn>` |
| Không có lỗi | Lệnh `func(*args)` chạy xong bình thường | `không đạt: không báo lỗi, chờ <loại lỗi đã hẹn>` |

## 5. Dữ liệu sau lời gọi thứ tư

Sau lời gọi thứ tư, `prices["SP01"]` bằng `45`, vì `set_price` đã chạy lệnh gán `prices[code] = price` thành công. Lời gọi thứ năm với giá `-5` phát sinh `ValueError` trước khi cập nhật nên giá vẫn là `45`.

Các test nên dùng dữ liệu riêng (hoặc bản sao từ điển riêng) để một test thay đổi dữ liệu không ảnh hưởng đến test khác. Đây là nguyên tắc cô lập trạng thái kiểm thử, giúp kết quả ổn định và dễ xác định nguyên nhân khi test thất bại.

## 6. Lớp lỗi cha và lớp lỗi con

```python
expect_error([].pop, (), LookupError)
```

Kết quả là `đạt`. Khi gọi `pop()` trên danh sách rỗng, Python phát sinh `IndexError`. `IndexError` là lớp con của `LookupError`, nên nhánh `except LookupError` bắt được nó. `pytest.raises(LookupError)` cũng chấp nhận ngoại lệ thuộc lớp con của `LookupError`, do đó xử lý trường hợp này tương tự.

## 7. Bộ dữ liệu thử

Năm trường hợp đại diện:

| Lời gọi | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| `expect_error(int, ("abc",), ValueError)` | `đạt` | `đạt` |
| `expect_error(int, ("abc",), ValueError, "không có")` | Không đạt do sai nội dung | Không đạt do sai nội dung |
| `expect_error(int, ("abc",), TypeError)` | `không đạt: báo ValueError, chờ TypeError` | `không đạt: báo ValueError, chờ TypeError` |
| `expect_error(len, ([1, 2],), TypeError)` | `không đạt: không báo lỗi, chờ TypeError` | `không đạt: không báo lỗi, chờ TypeError` |
| `expect_error(lambda: stack.pop_top(), (), IndexError)` với `stack` chỉ có phương thức `pop` | `không đạt: báo AttributeError, chờ IndexError` | `không đạt: báo AttributeError, chờ IndexError` |

Kết quả thực tế khi chạy `python kiem_tra_bao_loi.py`:

```text
đạt
đạt
không đạt: báo TypeError, chờ ValueError
không đạt: không báo lỗi, chờ ValueError
không đạt: lời báo lỗi 'giá phải lớn hơn 0' không chứa 'phải là số'
```

Kết quả thực tế khi chạy `pytest -q`: `6 passed`.
