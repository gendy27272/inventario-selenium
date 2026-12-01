from helpers import abrir_edicion, crear_producto, entrar, esperar, esperar_texto
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


def test_hu05_camino_feliz_eliminar_producto(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Laptop", "10", "25.50")
    driver.find_element(By.CSS_SELECTOR, "button[id^='eliminar-']").click()
    assert esperar_texto(driver, "mensaje-exito", "Producto eliminado correctamente.") == "Producto eliminado correctamente."
    assert driver.find_element(By.ID, "sin-productos").text == "No hay productos registrados."


def test_hu05_negativa_eliminar_sin_sesion(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Laptop", "10", "25.50")
    id_producto = driver.find_element(By.CSS_SELECTOR, "button[id^='eliminar-']").get_attribute("id").split("-")[1]

    driver.find_element(By.ID, "btn-logout").click()
    esperar(driver).until(EC.url_contains("/login"))

    script = """
    const hecho = arguments[arguments.length - 1];
    fetch('/productos/' + arguments[0] + '/eliminar', {method: 'POST'}).then(r => hecho(r.url));
    """
    url_final = driver.execute_async_script(script, id_producto)
    assert "/login" in url_final

    entrar(driver, url)
    assert driver.find_element(By.CLASS_NAME, "col-nombre").text == "Laptop"


def test_hu05_negativa_cancelar_no_elimina(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Laptop", "10", "25.50")
    abrir_edicion(driver)
    driver.find_element(By.ID, "btn-cancelar").click()
    esperar(driver).until(EC.text_to_be_present_in_element((By.TAG_NAME, "h2"), "Productos"))
    assert driver.find_element(By.CLASS_NAME, "col-nombre").text == "Laptop"


def test_hu05_limites_eliminar_hasta_dejar_lista_vacia(driver, url):
    entrar(driver, url)
    crear_producto(driver, url, "Laptop", "10", "25.50")
    crear_producto(driver, url, "Mouse", "5", "7")

    driver.find_element(By.CSS_SELECTOR, "button[id^='eliminar-']").click()
    esperar_texto(driver, "mensaje-exito", "Producto eliminado correctamente.")
    filas = driver.find_elements(By.CSS_SELECTOR, "#tabla-productos tbody tr")
    assert len(filas) == 1

    driver.find_element(By.CSS_SELECTOR, "button[id^='eliminar-']").click()
    esperar(driver).until(EC.presence_of_element_located((By.ID, "sin-productos")))
    assert driver.find_element(By.ID, "sin-productos").text == "No hay productos registrados."