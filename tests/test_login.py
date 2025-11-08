
import time # Módulo utilizado para implementar pausas.
import pytest # Framework utilizado para la ejecución y gestión de tests.
from selenium.webdriver.common.by import By # Clase utilizada para definir los localizadores de elementos.
from selenium.webdriver.support import expected_conditions as EC # Módulo para definir condiciones de espera explícitas.
from selenium.common.exceptions import StaleElementReferenceException # Excepción manejada para la re-localización de elementos.

URL = "https://vaniavi.github.io/"

def abrir_modal_login(driver, wait):
    driver.get(URL)
    try:
        # Intenta abrir el menú hamburguesa si la ventana es pequeña.
        hamb = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.navbar-toggler")))
        hamb.click()
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".navbar-collapse.show")))
    except Exception:
        pass
    icono = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-bs-target="#exampleModal"]')))
    icono.click()
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#exampleModal.show")))

def obtener_campos_login(driver, wait):
    correo = wait.until(EC.presence_of_element_located((By.ID, "validationCustomEmail")))
    password = wait.until(EC.presence_of_element_located((By.ID, "validationCustomPassword")))
    boton = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn.btn-primary")))
    return correo, password, boton

# Función auxiliar: Reintenta obtener el valor de un elemento para evitar StaleElementReferenceException.
def get_valor_seguro(driver, locator):
    for _ in range(3):
        try:
            elem = driver.find_element(*locator)
            return elem.get_attribute("value")
        except StaleElementReferenceException:
            time.sleep(0.3)
    return None

# Utilizo @pytest.mark.usefixtures para asegurar que los fixtures 'driver' y 'wait' estén disponibles.
@pytest.mark.usefixtures("driver", "wait")
def test_login_correo_no_permitido(driver, wait):
    abrir_modal_login(driver, wait)
    correo, password, boton = obtener_campos_login(driver, wait)
    correo.send_keys("usuario@hotmail.com")
    password.send_keys("Contra1@")
    
    # Se añade la clase 'was-validated' para forzar la validación de Bootstrap/HTML5
    driver.execute_script("document.querySelector('#exampleModal form').classList.add('was-validated');")
    
    # Evalúa la validez del campo directamente usando la API de validación de HTML5
    valido = driver.execute_script("""
        let el = document.getElementById('validationCustomEmail');
        return el ? el.checkValidity() : null;
    """)

    # Afirma que la validación nativa debe ser False (no es válido)
    assert not valido, "El formulario aceptó un correo con dominio no permitido."

@pytest.mark.usefixtures("driver", "wait")
def test_login_contrasena_debil(driver, wait):
    abrir_modal_login(driver, wait)
    correo, password, boton = obtener_campos_login(driver, wait)
    correo.send_keys("phillips@duoc.cl")
    password.send_keys("aaaaaaa")
    
    # Se añade la clase 'was-validated' para forzar la validación de Bootstrap/HTML5
    driver.execute_script("document.querySelector('#exampleModal form').classList.add('was-validated');")

    # Evalúa la validez del campo directamente usando la API de validación de HTML5
    valido = driver.execute_script("""
        let el = document.getElementById('validationCustomPassword');
        return el ? el.checkValidity() : null;
    """)

    # Afirma que la validación nativa debe ser False (no es válida)
    assert not valido, "El formulario aceptó una contraseña débil no permitida."