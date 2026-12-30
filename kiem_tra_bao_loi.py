def set_price(prices, code, price):
    if price <= 0:
        raise ValueError("giá phải lớn hơn 0")
    if code not in prices:
        raise KeyError(code)
    prices[code] = price


def expect_error(func, args, error_type, text=""):
    try:
        func(*args)
    except error_type as error:
        if text not in str(error):
            return f"không đạt: lời báo lỗi {str(error)!r} không chứa {text!r}"
        return "đạt"
    except Exception as error:
        return f"không đạt: báo {type(error).__name__}, chờ {error_type.__name__}"
    return f"không đạt: không báo lỗi, chờ {error_type.__name__}"


if __name__ == "__main__":
    prices = {"SP01": 30, "SP02": 55}
    print(expect_error(set_price, (prices, "SP01", 0), ValueError, "lớn hơn 0"))
    print(expect_error(set_price, (prices, "SP99", 50), KeyError))
    print(expect_error(set_price, (prices, "SP01", "ba mươi"), ValueError))
    print(expect_error(set_price, (prices, "SP01", 45), ValueError))
    print(expect_error(set_price, (prices, "SP01", -5), ValueError, "phải là số"))
