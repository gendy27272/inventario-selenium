import pytest
from helpers import crear_producto, entrar, esperar_texto, llenar_formulario
from selenium.webdriver.common.by import By


def test_hu02_camino_feliz_crear_producto(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Laptop", "10", "25.50")
    assert esperar_texto(driver, "mensaje-exito", "Producto creado correctamente.") == "Producto creado correctamente."
    assert driver.find_element(By.CLASS_NAME, "col-nombre").text == "Laptop"
    assert driver.find_element(By.CLASS_NAME, "col-cantidad").text == "10"
    assert driver.find_element(By.CLASS_NAME, "col-precio").text == "25.50"


@pytest.mark.parametrize(
    "nombre, cantidad, precio, esperado",
    [
        pytest.param("", "10", "25.50", "El nombre es obligatorio.", id="nombre_vacio"),
        pytest.param("Laptop", "abc", "25.50", "La cantidad debe ser un número entero.", id="cantidad_no_numerica"),
    ],
)
def test_hu02_negativa_datos_invalidos(driver, url, nombre, cantidad, precio, esperado):
    entrar(driver, url)
    driver.get(url + "/productos/nuevo")
    llenar_formulario(driver, nombre, cantidad, precio)
    assert esperar_texto(driver, "mensaje-error", esperado) == esperado
    driver.get(url + "/")
    assert driver.find_element(By.ID, "sin-productos").text == "No hay productos registrados."


@pytest.mark.parametrize(
    "nombre, cantidad, precio",
    [
        pytest.param("a" * 50, "10", "5", id="nombre_50_acepta"),
        pytest.param("Caja", "0", "5", id="cantidad_0_acepta"),
        pytest.param("Caja", "10000", "5", id="cantidad_10000_acepta"),
    ],
)
def test_hu02_limites_valores_aceptados(driver, url, nombre, cantidad, precio):
    entrar(driver, url)
    crear_producto(driver, url, nombre, cantidad, precio)
    assert esperar_texto(driver, "mensaje-exito", "Producto creado correctamente.") == "Producto creado correctamente."
    assert driver.find_element(By.CLASS_NAME, "col-nombre").text == nombre


@pytest.mark.parametrize(
    "nombre, cantidad, precio, esperado",
    [
        pytest.param("a" * 51, "10", "5", "El nombre no puede tener más de 50 caracteres.", id="nombre_51_rechaza"),
        pytest.param("Caja", "10001", "5", "La cantidad debe estar entre 0 y 10000.", id="cantidad_10001_rechaza"),
        pytest.param("Caja", "10", "0", "El precio debe ser mayor que 0 y no más de 1000000.", id="precio_0_rechaza"),
    ],
)
def test_hu02_limites_valores_rechazados(driver, url, nombre, cantidad, precio, esperado):
    entrar(driver, url)
    driver.get(url + "/productos/nuevo")
    llenar_formulario(driver, nombre, cantidad, precio)
    assert esperar_texto(driver, "mensaje-error", esperado) == esperado