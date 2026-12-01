from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def esperar(driver, segundos=10):
    return WebDriverWait(driver, segundos)


def iniciar_sesion(driver, url, usuario="admin", clave="admin123"):
    driver.get(url + "/login")
    driver.find_element(By.ID, "username").send_keys(usuario)
    driver.find_element(By.ID, "password").send_keys(clave)
    driver.find_element(By.ID, "btn-login").click()


def entrar(driver, url):
    iniciar_sesion(driver, url)
    esperar(driver).until(EC.text_to_be_present_in_element((By.TAG_NAME, "h2"), "Productos"))


def llenar(driver, campo_id, valor):
    campo = driver.find_element(By.ID, campo_id)
    campo.clear()
    campo.send_keys(valor)


def llenar_formulario(driver, nombre, cantidad, precio):
    llenar(driver, "nombre", nombre)
    llenar(driver, "cantidad", cantidad)
    llenar(driver, "precio", precio)
    driver.find_element(By.ID, "btn-guardar").click()


def crear_producto(driver, url, nombre="Laptop", cantidad="10", precio="25.50"):
    driver.get(url + "/productos/nuevo")
    llenar_formulario(driver, nombre, cantidad, precio)
    esperar(driver).until(EC.presence_of_element_located((By.ID, "mensaje-exito")))


def esperar_texto(driver, elemento_id, esperado):
    esperar(driver).until(EC.text_to_be_present_in_element((By.ID, elemento_id), esperado))
    return driver.find_element(By.ID, elemento_id).text


def abrir_edicion(driver):
    driver.find_element(By.CSS_SELECTOR, "a[id^='editar-']").click()
    esperar(driver).until(EC.text_to_be_present_in_element((By.ID, "titulo-form"), "Editar producto"))