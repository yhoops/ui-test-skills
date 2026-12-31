# 浏览器对照任务

项目用 pytest 和 Selenium。cart fixture 已打开购物车，返回 WebDriver，自动清理。已有同类用例：

```python
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def test_product(cart):
    assert cart.find_element(By.ID, "product").text == "Green tea"
```

为此文件新增 test_add_one(cart)。Green tea 已在购物车中，初始数量可变。按一次 id=add 按钮，等 id=status 文本变为 Saved 后，核对商品名和 id=quantity 显示的数量。只输出新增的 Python 函数，环境由我运行。
