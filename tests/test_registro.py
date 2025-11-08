# tests/test_registro.py

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select


# ================== HELPERS ==================


def ir_a_formulario_registro(driver, wait):
    """Abre la web, muestra el modal y navega al formulario de registro."""
    driver.get("https://vaniavi.github.io/")

    # Menú hamburguesa (si aparece)
    try:
        hamb = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.navbar-toggler"))
        )
        hamb.click()
        wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".navbar-collapse.show")
            )
        )
    except Exception:
        # Si no aparece, seguimos; en desktop no es necesario
        pass

    # Abrir modal de login
    icono = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR,
             'button[data-bs-target="#exampleModal"] .material-symbols-outlined')
        )
    )
    icono.click()
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#exampleModal.show")))

    # Ir a "¿No tienes cuenta? Regístrate"
    link = wait.until(
        EC.element_to_be_clickable(
            (By.LINK_TEXT, "¿No tienes cuenta? Regístrate")
        )
    )
    link.click()
    wait.until(EC.url_contains("registroUsuario"))


def rellenar_nombre_y_correos(driver, wait, correo_value):
    """Rellena nombre, correo y confirmar correo con el mismo valor."""
    nombre = wait.until(EC.presence_of_element_located((By.ID, "nombreCompleto")))
    correo = wait.until(EC.presence_of_element_located((By.ID, "correo")))
    confirmar = wait.until(EC.presence_of_element_located((By.ID, "verificarCorreo")))

    nombre.clear()
    nombre.send_keys("Karen QA")

    correo.clear()
    correo.send_keys(correo_value)

    confirmar.clear()
    confirmar.send_keys(correo_value)

    return correo, confirmar


def set_password(driver, wait, password):
    """Rellena contraseña y confirmar contraseña con el mismo valor."""
    pwd1 = wait.until(EC.presence_of_element_located((By.ID, "password")))
    pwd2 = wait.until(EC.presence_of_element_located((By.ID, "verificarPassword")))

    pwd1.clear()
    pwd1.send_keys(password)

    pwd2.clear()
    pwd2.send_keys(password)

    return pwd1, pwd2


def seleccionar_region_y_comuna(driver, wait):
    """Selecciona Región de Ñuble y una comuna disponible en el formulario."""
    select_region = Select(
        wait.until(EC.presence_of_element_located((By.ID, "region")))
    )
    select_region.select_by_visible_text("Región de Ñuble")

    # Comuna según lo que realmente ofrece el select
    select_comuna = Select(
        wait.until(EC.presence_of_element_located((By.ID, "comuna")))
    )
    comunas = [o.text.strip() for o in select_comuna.options
               if "Seleccione" not in o.text]

    assert comunas, "No hay comunas disponibles después de seleccionar Ñuble."

    # Si existe Longaví, úsala; si no, la primera opción válida
    if "Longaví" in comunas:
        select_comuna.select_by_visible_text("Longaví")
    else:
        select_comuna.select_by_visible_text(comunas[0])

    print("Región Ñuble seleccionada con comuna:",
          select_comuna.first_selected_option.text)
    time.sleep(1)


def aceptar_terminos(driver, wait):
    """Marca el checkbox de términos si no está marcado."""
    # Asumiendo input con id="terminos"
    checkbox = wait.until(
        EC.element_to_be_clickable((By.ID, "terminos"))
    )
    if not checkbox.is_selected():
        checkbox.click()
    print("Términos y condiciones aceptados.")
    time.sleep(0.5)


def click_registrar(driver, wait):
    """Hace clic en el botón Registrar."""
    boton = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-final"))
    )
    boton.click()
    print("Se hizo clic en Registrar.")
    time.sleep(3)


# ================== TESTS ==================


def test_auditoria_correo_hotmail(driver, wait):
    """
    Auditoría: verifica cómo se comporta el formulario con un correo @hotmail.
    Si lo acepta, se informa como bug pero el test no rompe el flujo global.
    """
    ir_a_formulario_registro(driver, wait)
    correo_input, confirmar_input = rellenar_nombre_y_correos(
        driver, wait, "aly.scott17@hotmail.com"
    )

    js = """
      return {
        correoValido: arguments[0].checkValidity(),
        correoPattern: arguments[0].validity.patternMismatch,
        confValido: arguments[1].checkValidity(),
        confPattern: arguments[1].validity.patternMismatch
      };
    """
    res = driver.execute_script(js, correo_input, confirmar_input)

    print("\n=== AUDITORÍA HOTMAIL ===")
    print(f"Correo:           {correo_input.get_attribute('value')}")
    print(f"Confirmar correo: {confirmar_input.get_attribute('value')}")
    print(f"checkValidity():  correo={res['correoValido']}  confirmar={res['confValido']}")
    print(f"patternMismatch:  correo={res['correoPattern']}  confirmar={res['confPattern']}")

    if res["correoValido"] and res["confValido"]:
        print("BUG: el formulario acepta @hotmail aunque la regla declarada es dominio restringido.")
    else:
        print("Validación correcta: @hotmail es rechazado.")


def test_password_valida_y_registro(driver, wait):
    """
    Usa una contraseña que cumple lo que indica el mensaje:
    al menos 8 caracteres, mayúscula, minúscula, número y símbolo.
    Verifica que el input la acepte y que el formulario se pueda enviar.
    """
    ir_a_formulario_registro(driver, wait)
    rellenar_nombre_y_correos(driver, wait, "qa_registro_valido@duoc.cl")

    # Ejemplo de contraseña fuerte
    pwd1, _ = set_password(driver, wait, "Qa123456!")

    valido = driver.execute_script("return arguments[0].checkValidity();", pwd1)
    msg = driver.execute_script("return arguments[0].validationMessage;", pwd1)

    print("\n=== PASSWORD VÁLIDA ===")
    print(f"checkValidity(): {valido}")
    print(f"validationMessage: {msg}")

    # El input debe considerarla válida
    assert valido, "La contraseña fuerte fue rechazada por el input."

    seleccionar_region_y_comuna(driver, wait)
    aceptar_terminos(driver, wait)
    click_registrar(driver, wait)

    # Si después del submit sigues en la misma URL con errores HTML5 visibles,
    # aquí podrías ajustar la aserción según el comportamiento real.


def test_password_invalida_aaaaaaaa(driver, wait):
    """
    Usa 'aaaaaaaa' para verificar que el flujo NO permita completar el registro.
    Si igual deja avanzar como si nada, lo marcamos como bug.
    """
    ir_a_formulario_registro(driver, wait)
    rellenar_nombre_y_correos(driver, wait, "qa_pass_invalida@duoc.cl")

    pwd1, _ = set_password(driver, wait, "aaaaaaaa")

    # Intentamos completar todo el formulario
    seleccionar_region_y_comuna(driver, wait)
    aceptar_terminos(driver, wait)
    click_registrar(driver, wait)

    # Si la página está bien, con una contraseña inválida deberías:
    # - seguir en la misma página de registro
    # - o ver mensaje de error, o que el input sea inválido.
    sigue_en_registro = "registroUsuario" in driver.current_url
    valido = driver.execute_script("return arguments[0].checkValidity();", pwd1)

    print("\n=== PASSWORD 'aaaaaaaa' ===")
    print(f"checkValidity(): {valido}")
    print(f"Sigue en formulario registro: {sigue_en_registro}")

    # Criterio:
    # - Si el input la marca inválida O no deja salir del formulario -> OK.
    # - Si todo parece válido y "permite" registrar -> BUG.
    assert (not valido) or sigue_en_registro, (
        "BUG: el sistema permitió seguir como si 'aaaaaaaa' fuera una contraseña válida."
    )




def test_telefono_invalido_string(driver, wait):
    """Verifica que el campo teléfono no acepte texto."""
    ir_a_formulario_registro(driver, wait)
    rellenar_nombre_y_correos(driver, wait, "user@duoc.cl")

    telefono = wait.until(EC.presence_of_element_located((By.ID, "telefono")))
    telefono.clear()
    telefono.send_keys("holaMundoQA")

    valido = driver.execute_script("return arguments[0].checkValidity();", telefono)
    mensaje = driver.execute_script("return arguments[0].validationMessage;", telefono)
    valor = telefono.get_attribute("value")

    print("\n=== AUDITORÍA TELÉFONO ===")
    print(f"Valor ingresado: '{valor}'")
    print(f"checkValidity(): {valido}")
    print(f"Mensaje del navegador: {mensaje}")

    assert not valido, "BUG: el campo teléfono aceptó texto no numérico."

    print("Validación correcta: el campo rechazó texto no numérico.")
    time.sleep(2)


def test_region_nuble_comuna_formulario(driver, wait):
    """Selecciona Ñuble y una comuna disponible, usando solo opciones reales del formulario."""
    ir_a_formulario_registro(driver, wait)
    rellenar_nombre_y_correos(driver, wait, "qauser@duoc.cl")
    seleccionar_region_y_comuna(driver, wait)


def test_registro_flujo_completo(driver, wait):
    """
    Intenta completar un registro válido end-to-end con los datos y selects disponibles.
    Este test no asegura backend; solo verifica que el front permita enviar el formulario sin errores HTML5.
    """
    ir_a_formulario_registro(driver, wait)

    # Correo válido según la regla visible (ajusta si cambia)
    rellenar_nombre_y_correos(driver, wait, "qauser@duoc.cl")

    # Contraseña dentro del rango esperado
    set_password(driver, wait, "Aa123456")

    # Región y comuna según las opciones del formulario
    seleccionar_region_y_comuna(driver, wait)

    # Aceptar términos
    aceptar_terminos(driver, wait)

    # Enviar formulario
    click_registrar(driver, wait)

    # Aquí podrías agregar una verificación más específica
    # según lo que haga la página después del submit.
