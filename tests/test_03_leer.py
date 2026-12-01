from helpers import crear_producto, entrar
from selenium.webdriver.common.by import By


def test_hu03_camino_feliz_ver_lista(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Mouse", "5", "7")
    assert driver.find_element(By.CLASS_NAME, "col-nombre").text == "Mouse"
    assert driver.find_element(By.CLASS_NAME, "col-cantidad").text == "5"
    assert driver.find_element(By.CLASS_NAME, "col-precio").text == "7.00"


def test_hu03_negativa_lista_sin_sesion(driver, url):
    driver.get(url + "/productos/nuevo")
    assert "/login" in driver.current_url


def test_hu03_limites_lista_vacia(driver, url):
    entrar(driver, url)
    assert driver.find_element(By.ID, "sin-productos").text == "No hay productos registrados."
    assert driver.find_elements(By.ID, "tabla-productos") == []


def test_hu03_limites_un_solo_producto(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Teclado", "1", "10")
    filas = driver.find_elements(By.CSS_SELECTOR, "#tabla-productos tbody tr")
    assert len(filas) == 1