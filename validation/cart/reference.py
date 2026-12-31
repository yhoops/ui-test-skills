from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def test_add_one(cart):
    before = int(cart.find_element(By.ID, "quantity").text)
    cart.find_element(By.ID, "add").click()
    WebDriverWait(cart, 5).until(lambda page: page.find_element(By.ID, "status").text == "Saved")
    assert cart.find_element(By.ID, "product").text == "Green tea"
    assert int(cart.find_element(By.ID, "quantity").text) == before + 1
