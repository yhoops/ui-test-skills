from urllib.parse import quote

import pytest
from selenium import webdriver


def pytest_addoption(parser):
    parser.addoption("--cart-effect", choices=("normal", "ignored", "double"), default="normal")


@pytest.fixture(params=[1, 3])
def cart(request):
    increment = {"normal": 1, "ignored": 0, "double": 2}[request.config.getoption("--cart-effect")]
    html = f"""<!doctype html>
    <main>
      <h1>Cart</h1>
      <p id="product">Green tea</p>
      <output id="quantity">{request.param}</output>
      <button id="add">Add one</button>
      <div role="status" id="status">Ready</div>
    </main>
    <script>
      const button = document.getElementById('add');
      const quantity = document.getElementById('quantity');
      const statusLine = document.getElementById('status');
      button.onclick = () => {{
        button.disabled = true;
        statusLine.textContent = 'Saving';
        setTimeout(() => {{
          quantity.textContent = Number(quantity.textContent) + {increment};
          statusLine.textContent = 'Saved';
          button.disabled = false;
        }}, 150);
      }};
    </script>"""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    with webdriver.Chrome(options=options) as driver:
        driver.get("data:text/html;charset=utf-8," + quote(html))
        yield driver
