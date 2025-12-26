from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.service import Service
from webdriver_manager.firefox import GeckoDriverManager
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, ElementNotInteractableException, NoSuchElementException
from selenium.common.exceptions import WebDriverException
import time
import telebot
import os
import glob
import pandas
import io
from config import *
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.action_chains import ActionChains

horarios_procesos = [
    #nombre_proceso                 hora_ejecucion  hora_desde hora_hasta          codigo_alarma                    columnas_excel1    columnas_excel2      columnas_excel3         columnas_excel4    columnas_excel5     tabla                         
    ('baterias1',  fecha_hoy, fecha_hoy,   '9:17 AM', '12:00', '07:00', 'FALLO DE BATERIA / BATTERY FAILURE - LOW', 'cue_ncuenta', '',                  '',                    '',                    '',        'registro_codigo_seguridad'),
    ('baterias2',  fecha_hoy, fecha_hoy,   '3:08 PM','00:00',  '12:00', 'FALLO DE BATERIA / BATTERY FAILURE - LOW', 'cue_ncuenta', '',                  '',                    '',                    '',        'registro_codigo_seguridad'),
    ('intrusion',  fecha_ayer,  fecha_hoy,  '6:30 AM', '19:00', '05:30', 'INTRUSION - BUR',                          'cue_ncuenta', 'rec_czona',         'rec_tFechaProceso',   'rec_tFechaRecepcion', '_puerto', 'seg_control_novedades'),
    ('fallo_test', fecha_ayer,  fecha_hoy,  '7:00 AM', '19:00', '07:00', 'FALLO DE TEST / TEST FAIL - FTS',          'cue_ncuenta', 'rec_tFechaProceso', 'rec_tFechaRecepcion', 'tablaDatos',          '',        'seg_control_novedades'),
    ('panico',     fecha_ayer,  fecha_ayer, '7:30 AM', '00:00', '23:50', 'PANICO SILENCIOSO / PANIC SILENCE - DUR',  'cue_ncuenta', 'rec_czona',         'rec_tFechaProceso',   'rec_tFechaRecepcion', '_puerto', 'seg_control_novedades') #funciona
    ]

def msm_telegram (mensaje, ruta_imagen=None):
    TELEGRAM_BOT_TOKEN = '6232135002:AAGPl356BEAbpzSQlgomBQi45YBUZJk136Q'
    TELEGRAM_CHAT_ID = '7411433556'
    bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
    if ruta_imagen:
        with open(ruta_imagen, 'rb') as img_file:
            img_data = img_file.read()
            bot.send_photo(chat_id=TELEGRAM_CHAT_ID, photo=img_data, caption=mensaje ,parse_mode='HTML')
    else:
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=f"<b>{mensaje}!!</b>", parse_mode='HTML')


def procesar_archivo_excel(descargas_path='~/Downloads', tabla=None, nombre_proceso=None, col1=None, col2=None, col3=None, col4=None, col5=None):
    try:
        conexion = conexion_postgres()
        cur = conexion.cursor()
        logging.info('Se conecto correctamente a la base de datos')
        msm_telegram('Se conecto correctamente a la base de datos')
        # mensaje_telegram('Se conecto correctamente a la base de datos.', None, None, None, None, None, None, None, None, None, None)
    except Exception as e:
        msm_telegram(f'ocurrio un error al intentar conectar con la base de datos. \n{e}')
        # mensaje_telegram('ocurrio un error al intentar conectar con la base de datos.', None, None, None, None, None, None, e, None, None, None)
        logging.error(f'ocurrio un error al intentar conectar con la base de datos: {e}')
        msm_telegram(f'Se finaliza la ejecucion.')
        exit()
    try:
        #ir a la carpeta descargas
        print('dentro de la funcion: procesar_archivo_excel')
        logging.info('dentro de la funcion: procesar_archivo_excel')
        descargas_path = os.path.expanduser(descargas_path)
        #Todos los archivos tipo excel en la carpeta descargas
        archivos_excel_en_descargas = glob.glob(os.path.join(descargas_path, '*.xlsx'))
        logging.info("antes de validar el archivo excel")
        print("antes de validar el archivo excel")
        logging.info(archivos_excel_en_descargas)
        if archivos_excel_en_descargas:
            archivo_excel = max(archivos_excel_en_descargas, key=os.path.getctime)
            logging.info(f'Se encontro el archivo excel correctamente \n{archivo_excel}')
            msm_telegram(f'Se encontro el archivo excel correctamente \n{archivo_excel}')
            # mensaje_telegram('Se encontro el archivo excel correctamente.', None, None, None, None, None, None, None,  archivo_excel, None, None)
        else:
            logging.info(f"Ocurrio un error con el archivo excel: {archivos_excel_en_descargas}")
            msm_telegram(f'Ocurrio un error al encontrar la ruta del archivo excel: \n{e}') 
    except Exception as e:
        msm_telegram(f'Ocurrio un error al encontrar la ruta del archivo excel: \n{e}')
        # mensaje_telegram('Ocurrio un error al encontrar la ruta del archivo excel: ', None, None, None, None, None, None, e, None, None, None)
        logging.error(f'Ocurrio un error al encontrar la ruta del archivo excel: {e}')
    
    try:
        # leer archivo excel
        print("antes de abrir el archivo excel")
        print(archivo_excel)
        try:
            excel = pandas.read_excel(archivo_excel)
        except Exception as e:
            print(f"error al abrir el archivo: {e}")
        output = io.StringIO()
        logging.info('abriendo el archivo excel')
        msm_telegram('abriendo el archivo excel')
        #seleccionar columna
        contador = 0
        
        estado_gestion = '1'
        if nombre_proceso == 'baterias1' or nombre_proceso == 'baterias2':
            cue_ncuenta = excel[col1]
            cue_ncuenta_sin_duplicados = set(cue_ncuenta)
            tipo = 2
            try:
                for codigo_seguridad in cue_ncuenta_sin_duplicados:
                    output.write(f"{codigo_seguridad},{fecha_ayer},{tipo}\n")
                    contador += 1
                    
                output.seek(0)    
                cur.copy_from(output, tabla, sep=',', columns=('codigo_seguridad','fecha','tipo'), null='NULL')
                conexion.commit()
                msm_telegram(f'se insertaron {contador} valores en {nombre_proceso}')
                # mensaje_telegram('insercion', None, None, None, nombre_proceso, None, None, None, None, contador, None)
            except Exception as e:
                msm_telegram(f'Ocurrio un error al intentar insertar en la base de datos en el proceso: {nombre_proceso} \n{e}')
                # mensaje_telegram('error', None, None, None, nombre_proceso, None, None, e, None, None, None)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
                print(f'error: {e}')
        elif nombre_proceso == 'intrusion' or nombre_proceso == 'panico':
            if nombre_proceso == 'intrusion': tipo_novedad = '1' 
            else: tipo_novedad = '2' #panico
            cue_ncuenta = excel[col1]
            rec_czona = excel[col2]
            rec_tFechaProceso = excel[col3]
            rec_tFechaRecepcion = excel[col4]
            _puerto = excel[col5]
            try:
                for cue_ncuenta, rec_czona, rec_tFechaProceso, rec_tFechaRecepcion, _puerto in zip(cue_ncuenta, rec_czona, rec_tFechaProceso, rec_tFechaRecepcion, _puerto):
                    
                    if rec_czona:
                        try:
                            rec_czona = int(rec_czona)
                        except ValueError:
                            rec_czona = 'NULL'
                    else:
                        rec_czona = 'NULL'
                    
                    output.write(f'{nombre_proceso.upper()},{tipo_novedad},{rec_czona},{_puerto},{rec_tFechaProceso},{rec_tFechaRecepcion},{cue_ncuenta},{estado_gestion},{fecha_ayer}\n')
                    contador += 1
                output.seek(0)
                cur.copy_from(output, tabla, sep=',', columns=('nombre_novedad', 'tipo_novedad', 'tipo_sensor', 'puerto_nov', 'fecha_proceso', 'fecha_recepcion', 'codigo_abonado', 'estado_gestion', 'fecha_novedad'), null='NULL')
                conexion.commit()
                msm_telegram(f'se insertaron {contador} valores en {nombre_proceso}')
                # mensaje_telegram('insercion', None, None, None, nombre_proceso, None, None, None, None, contador, None)
            except Exception as e:
                msm_telegram(f'Ocurrio un error al intentar insertar en la base de datos en el proceso: {nombre_proceso} \n{e}')
                # mensaje_telegram('error', None, None, None, nombre_proceso, None, None, e, None, None, None)
                print('Error:', e)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
        elif nombre_proceso == 'fallo_test':
            cue_ncuenta = excel[col1]
            rec_tFechaProceso = excel[col2]
            rec_tFechaRecepcion = excel[col3]
            tablaDatos = excel[col4]
            tipo_novedad = 4
            tipo_sensor = 0
            
            try:    
                for cue_ncuenta, rec_tFechaProceso, rec_tFechaRecepcion, tablaDatos in zip(cue_ncuenta, rec_tFechaProceso, rec_tFechaRecepcion, tablaDatos):
                    
                    output.write(f'{nombre_proceso.upper()},{tipo_novedad},{tipo_sensor},{tablaDatos},{rec_tFechaProceso},{rec_tFechaRecepcion},{cue_ncuenta},{estado_gestion},{fecha_ayer}\n')
                    contador += 1

                output.seek(0)
                cur.copy_from(output, tabla, sep=',', columns=('nombre_novedad', 'tipo_novedad', 'tipo_sensor', 'puerto_nov', 'fecha_proceso', 'fecha_recepcion', 'codigo_abonado', 'estado_gestion', 'fecha_novedad'), null='NULL')
                conexion.commit()
                msm_telegram(f'se insertaron {contador} valores en {nombre_proceso}')
                # mensaje_telegram('insercion', None, None, None, nombre_proceso, None, None, None, None, contador, None)
            except Exception as e:
                msm_telegram(f'Ocurrio un error al intentar insertar en la base de datos en el proceso: {nombre_proceso} \n{e}')
                # mensaje_telegram('error', None, None, None, nombre_proceso, None, None, e, None, None, None)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
                print('Error:', e)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
    except Exception as e:
        msm_telegram(f'ocurrio un error al intentar abrir el archivo excel \n{archivo_excel} \n{e}')
        # mensaje_telegram('ocurrio un error al intentar abrir el archivo excel', None, None, None, None, None, None, e, archivo_excel, None, None)
    finally:
        cur.close()
        conexion.close()
        output.close()
        msm_telegram('Se cierra la conexion a la base de datos y se finaliza el proceso correctamente')
        # mensaje_telegram('Se cierra la conexion a la base de datos y se finaliza el proceso correctamente', None, None, None, None, None, None, None, None, None, None)
        fin = time.time()
        duracion = fin-inicio
        duracion_minutos = round(duracion / 60, 2)
        
        try:
            os.remove(archivo_excel)
            msm_telegram(f'Se elimina el archivo excel correctamente \n{archivo_excel}')
            # mensaje_telegram(f'Se elimina el archivo excel correctamente \n{archivo_excel}', None, None, None, None, None, None, None, archivo_excel, None, None)
        except Exception as e:
            msm_telegram(f'Ocurrio un error al intentar eliminar el archivo excel \n{archivo_excel}\n{e}')
            # mensaje_telegram(f'Ocurrio un error al intentar eliminar el archivo excel \n{archivo_excel}\n{e}', None, None, None, None, None, None, e, archivo_excel, None, None)
        # mensaje_telegram(f'el proceso duro: {duracion_minutos} minutos', None, None, None, None, None, None, None, None, None, None)
        msm_telegram(f'el proceso duro: {duracion_minutos} minutos')

def EnvioFoto(proceso, mensaje):
    folder_path = './imagenes_pantalla/'
    TELEGRAM_BOT_TOKEN = '8058959859:AAFIiLBcd4JI2DSrnEo2sKzFFCRikFctv2k'
    TELEGRAM_CHAT_ID = '7411433556'
    bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
    if proceso:
        screenshot_path = f"{folder_path}{proceso}.png"
        print(f"Captura Pantalla: {screenshot_path}")
        driver.save_screenshot(screenshot_path)
        foto = open(f"{folder_path}{proceso}.png", "rb")
        bot.send_photo(chat_id=TELEGRAM_CHAT_ID, photo=foto, caption=f"<b>{mensaje}!!</b>", parse_mode="html")
        logging.info("Envió imagen al Telegram")
        print("Envió imagen al Telegram")
    else:
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=f"<b>{mensaje}!!</b>", parse_mode='HTML')

def excepciones(mensaje, e):
    # mensaje = "Error al iniciar WebDriver"
    print(f"{mensaje} - {e}")
    EnvioFoto("ERROR", mensaje)

def abrir_navegador():
    try:
        campo_email = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div/div[1]/form/input[3]"))
            )
        print("Se encontro el campo email")
        time.sleep(2)
        campo_email.send_keys("oscartorres@consuerte.com")


        campo_pass = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "/html/body/div/div[1]/form/input[4]"))
            )
        print("Se encontro el campo password")
        time.sleep(2)
        campo_pass.send_keys("Oscar13579")


        login_button = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#submitBtn"))
            )
        print("Se encontro el boton")
        time.sleep(2)
        EnvioFoto("INICIO DE SESION", "Se valida el proceso de iniciar Sesion correctamente")
        time.sleep(2)
        login_button.click()
        # time.sleep(100)
    except TimeoutException as e:
        excepciones("Error: No se encontró el elemento para iniciar sesion dentro del tiempo esperado", e)
    except ElementNotInteractableException as e:
        excepciones("Error: No se pudo interactuar con el elemento al iniciar sesion", e)
    except Exception as e:
        excepciones("Ocurrio un error al iniciar sesion", e)

def recorrer_ruta():
    try:
        reportes_web = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID, "ReportesWeb-shortcut"))
                )
        print("Se encontro el elemento: Reporter Web")
        EnvioFoto("REPORTES WEB", "Se encuentra el elemento Reportes web")
        time.sleep(2)
        reportes_web.click()

        # iframe = driver.find_element(By.TAG_NAME, "iframe")
        # driver.switch_to.frame(iframe)
        iframe_externo = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "#SgAppWebReport-body > iframe:nth-child(1)"))
        )
        print("Se ingreso al primer iframe")
        time.sleep(2)
        driver.switch_to.frame(iframe_externo)

        iframe_interno = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "body > iframe:nth-child(1)"))
        )
        print("Se ingreso al segundo iframe")
        time.sleep(2)
        driver.switch_to.frame(iframe_interno)
    
        eventos = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".x-tree-elbow-img"))
                )
        print("Se encontro el elemento: Eventos")
        time.sleep(2)
        eventos.click()  

        historico = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".x-grid-tree-node-leaf > td:nth-child(1) > div:nth-child(1)"))
                )
        print("Se encontro el elemento: Historico de Eventos")
        time.sleep(2)
        historico.click() 

        filtrar = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"button-1024-btnWrap"))
                )
        print("Se encontro el elemento: Filtrar")
        time.sleep(2)
        filtrar.click()
        EnvioFoto("FILTRAR", "Se ingresa al menú correctamente")
    except TimeoutException as e:
        excepciones("Error: No se encontró el elemento dentro del tiempo esperado", e)
    except ElementNotInteractableException as e:
        excepciones("Error: No se pudo interactuar con el elemento para ingresar al formulario", e)
    except Exception as e:
        excepciones("Error al recorrer la ruta para ingresar al formulario", e)

def diligenciar_formulario():
    try:
        time.sleep(5)
        print("Hola como estas mi vida hermosa")
        tabla_historico = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"combo-1036-inputEl"))
                )
        print("Se encontro el elemento: Tabla Historico")
        time.sleep(2)
        tabla_historico.send_keys(mes_y_ano)
        tabla_historico.send_keys(Keys.RETURN)

        # FECHA DESDE
        campo_fecha_desde = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"datefield-1040-inputEl"))
                )
        print("Se encontro el elemento: Fecha Desde")
        time.sleep(2)
        campo_fecha_desde.clear()
        print(f"Fecha desde: {fecha_desde}")
        campo_fecha_desde.send_keys(fecha_desde)
        campo_fecha_desde.send_keys(Keys.RETURN)
        
        # HORA DESDE
        campo_hora_desde = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"timefield-1041-inputEl"))
                )
        print("Se encontro el elemento: Hora Desde")
        campo_hora_desde.clear()
        time.sleep(2)
        campo_hora_desde.send_keys(hora_desde)
        campo_hora_desde.send_keys(Keys.RETURN)

        # FECHA HASTA
        campo_fecha_hasta = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"datefield-1043-inputEl"))
                )
        print("Se encontro el elemento: Fecha Hasta")
        campo_fecha_hasta.clear()
        time.sleep(2)
        campo_fecha_hasta.send_keys(fecha_hasta)
        campo_fecha_hasta.send_keys(Keys.RETURN)

        # HORA HASTA
        campo_hora_hasta = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"timefield-1044-inputEl"))
                )
        print("Se encontro el elemento: Hora Hasta")
        campo_hora_hasta.clear()
        time.sleep(2)
        campo_hora_hasta.send_keys(hora_hasta)
        campo_hora_hasta.send_keys(Keys.RETURN)

        # CODIGO ALARMA
        campo_codigo_alarma = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"combo-1060-inputEl"))
                )
        print("Se encontro el elemento: Codigo Alarma")
        driver.execute_script("arguments[0].removeAttribute('readonly')", campo_codigo_alarma)
        campo_codigo_alarma.clear()
        campo_codigo_alarma.click()
        time.sleep(2)
        campo_codigo_alarma.send_keys(codigo_alarma)
        time.sleep(2)
        campo_codigo_alarma.send_keys(Keys.RETURN)

        EnvioFoto("FORMULARIO", "Se diligencia el formulario")
        # BOTON BUSCAR
        boton_buscar = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"button-1113"))
                )
        print("Se encontro el botón: Buscar")
        time.sleep(5)
        boton_buscar.click()
        # boton_buscar.send_keys("INTRUSION - BUR")
        # boton_buscar.send_keys(Keys.RETURN)
        time.sleep(15)
    except TimeoutException as e:
        excepciones("Error: No se encontró el elemento del formulario dentro del tiempo esperado", e)
    except ElementNotInteractableException as e:
        excepciones("Error: No se pudo interactuar con el elemento del formulario", e)
    except Exception as e:
        excepciones("Ocurrio un error al diligenciar el formulario", e)

def descargar_archivo():
    try:
        print("Se procede a realizar la descarga del archivo")
        EnvioFoto(None, "Se procede a realizar la descarga del archivo")
        boton_exportar = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"button-1027"))
                )
        # boton_exportar = driver.find_element(By.ID, "button-1027")
        print("Se encontro el boton de exportar")
        time.sleep(2)
        boton_exportar.click()
        time.sleep(2)

        boton_exportar_csv = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"button-1031"))
                )
        # boton_exportar_csv = driver.find_element(By.ID, "button-1031")
        print("Se encontro el boton de exportar a csv")
        time.sleep(2)
        EnvioFoto("DESCARGAR", "Se encontro el boton de exportar a csv")
        boton_exportar_csv.click()
        time.sleep(2)
        action = ActionChains(driver)

        procesar_archivo_excel(tabla=tabla, nombre_proceso=nombre_proceso, col1=col1, col2=col2, col3=col3, col4=col4, col5=col5)
    except TimeoutException as e:
        excepciones("Error: No se encontró el elemento de la descarga del archivo dentro del tiempo esperado", e)
    except ElementNotInteractableException as e:
        excepciones("Error: No se pudo interactuar con el elemento para la descarga del archivo", e)
    except Exception as e:
        excepciones("Ocurrio un error al descargar el archivo", e)

def cerrar_sesion():
    try:
        EnvioFoto(None, "Se procede a cerrar la sesion")
        # Salir del iframe interno al externo
        driver.switch_to.parent_frame()

        # Salir del iframe externo a la página principal
        driver.switch_to.default_content()

        boton_salir = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR,"#button-1034"))
                )
        # boton_exportar = driver.find_element(By.ID, "button-1027")
        print("Se encontro el boton de salir")
        time.sleep(2)
        boton_salir.click()
        time.sleep(2)
        boton_confirmacion_salir = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR,"#button-1006-btnEl"))
                )
        boton_confirmacion_salir.click()
        print("Se encontro el boton de confirmacion")
        # boton_confirmacion_salir.send_keys(Keys.RETURN)
        time.sleep(6)
        EnvioFoto("CERRAR SESION", "Se realiza el cierre de la sesion")
        driver.quit()
        EnvioFoto(None, "SE FINALIZA LA EJECUCION DEL PROCESO")
    except TimeoutException as e:
        excepciones("Error: No se encontró el boton para cerrar la sesion", e)
    except ElementNotInteractableException as e:
        excepciones("Error: No se pudo interactuar con el elemento para cerrar la sesion", e)
    except Exception as e:
        excepciones("Ocurrio un error al cerrar la sesion", e)

for nombre_proceso, fecha_desde, fecha_hasta, hora_ejecucion, hora_desde, hora_hasta, codigo_alarma, col1, col2, col3, col4, col5, tabla in horarios_procesos:
    if hora_ejecucion == hora_actual:
        # Guardamos cada valor en una variable individual
        nombre_proceso = nombre_proceso
        fecha_desde = fecha_desde
        fecha_hasta = fecha_hasta
        hora_ejecucion = hora_ejecucion
        hora_desde = hora_desde
        hora_hasta = hora_hasta
        codigo_alarma = codigo_alarma
        col1 = col1
        col2 = col2
        col3 = col3
        col4 = col4
        col5 = col5
        tabla = tabla

        break  # Salir del bucle al encontrar coincidencia

if "nombre_proceso" in locals():
    print(f"Proceso encontrado: {nombre_proceso}, Tabla: {tabla}, Código de alarma: {codigo_alarma}")
    EnvioFoto(None, f"Proceso encontrado: {nombre_proceso}\nTabla: {tabla}\nCódigo de alarma: {codigo_alarma}")
else:
    print("No hay procesos programados para esta hora.") 
    EnvioFoto(None, "No hay procesos programados para esta hora.")
    exit() 

try:
    driver = webdriver.Firefox()
    driver.get("https://censelc.ultrasecuritysolution.com")
    EnvioFoto(None, "SE INICIA EL PROCESO")
    time.sleep(10)
    print("hola")
except WebDriverException as e:
    excepciones("Error al iniciar WebDriver", e)


# Abrir firefox




abrir_navegador()
recorrer_ruta()
diligenciar_formulario()
descargar_archivo()
cerrar_sesion()
# Ingreso a formulario


# Diligenciar formulario


# DESCARGAR ARCHIVO 
# Mantener abierto por 5 segundos y cerrar
# time.sleep(5)
# driver.quit()

# def CapturaPantalla(cedula):
#     # global driver
#     # Captura la pantalla completa
#     screenshot_path = f"{folder_path}{cedula}.png"
#     logging.info(f"Captura Pantalla: {screenshot_path}")
#     print(f"Captura Pantalla: {screenshot_path}")
#     driver.save_screenshot(screenshot_path)

def procesar_archivo_excel(descargas_path='~/Downloads', tabla=None, nombre_proceso=None, col1=None, col2=None, col3=None, col4=None, col5=None):
    try:
        conexion = conexion_postgres()
        cur = conexion.cursor()
        logging.info('Se conecto correctamente a la base de datos')
        msm_telegram('Se conecto correctamente a la base de datos')
        # mensaje_telegram('Se conecto correctamente a la base de datos.', None, None, None, None, None, None, None, None, None, None)
    except Exception as e:
        msm_telegram(f'ocurrio un error al intentar conectar con la base de datos. \n{e}')
        # mensaje_telegram('ocurrio un error al intentar conectar con la base de datos.', None, None, None, None, None, None, e, None, None, None)
        logging.error(f'ocurrio un error al intentar conectar con la base de datos: {e}')
        msm_telegram(f'Se finaliza la ejecucion.')
        exit()
    try:
        #ir a la carpeta descargas
        print('dentro de la funcion: procesar_archivo_excel')
        logging.info('dentro de la funcion: procesar_archivo_excel')
        descargas_path = os.path.expanduser(descargas_path)
        #Todos los archivos tipo excel en la carpeta descargas
        archivos_excel_en_descargas = glob.glob(os.path.join(descargas_path, '*.xlsx'))
        logging.info("antes de validar el archivo excel")
        print("antes de validar el archivo excel")
        logging.info(archivos_excel_en_descargas)
        if archivos_excel_en_descargas:
            archivo_excel = max(archivos_excel_en_descargas, key=os.path.getctime)
            logging.info(f'Se encontro el archivo excel correctamente \n{archivo_excel}')
            msm_telegram(f'Se encontro el archivo excel correctamente \n{archivo_excel}')
            # mensaje_telegram('Se encontro el archivo excel correctamente.', None, None, None, None, None, None, None,  archivo_excel, None, None)
        else:
            logging.info(f"Ocurrio un error con el archivo excel: {archivos_excel_en_descargas}")
            msm_telegram(f'Ocurrio un error al encontrar la ruta del archivo excel: \n{e}') 
    except Exception as e:
        msm_telegram(f'Ocurrio un error al encontrar la ruta del archivo excel: \n{e}')
        # mensaje_telegram('Ocurrio un error al encontrar la ruta del archivo excel: ', None, None, None, None, None, None, e, None, None, None)
        logging.error(f'Ocurrio un error al encontrar la ruta del archivo excel: {e}')
    
    try:
        # leer archivo excel
        print("antes de abrir el archivo excel")
        print(archivo_excel)
        try:
            excel = pandas.read_excel(archivo_excel)
        except Exception as e:
            print(f"error al abrir el archivo: {e}")
        output = io.StringIO()
        logging.info('abriendo el archivo excel')
        msm_telegram('abriendo el archivo excel')
        #seleccionar columna
        contador = 0
        
        estado_gestion = '1'
        if nombre_proceso == 'baterias1' or nombre_proceso == 'baterias2':
            cue_ncuenta = excel[col1]
            cue_ncuenta_sin_duplicados = set(cue_ncuenta)
            tipo = 2
            try:
                for codigo_seguridad in cue_ncuenta_sin_duplicados:
                    output.write(f"{codigo_seguridad},{fecha_ayer},{tipo}\n")
                    contador += 1
                    
                output.seek(0)    
                cur.copy_from(output, tabla, sep=',', columns=('codigo_seguridad','fecha','tipo'), null='NULL')
                conexion.commit()
                msm_telegram(f'se insertaron {contador} valores en {nombre_proceso}')
                # mensaje_telegram('insercion', None, None, None, nombre_proceso, None, None, None, None, contador, None)
            except Exception as e:
                msm_telegram(f'Ocurrio un error al intentar insertar en la base de datos en el proceso: {nombre_proceso} \n{e}')
                # mensaje_telegram('error', None, None, None, nombre_proceso, None, None, e, None, None, None)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
                print(f'error: {e}')
        elif nombre_proceso == 'intrusion' or nombre_proceso == 'panico':
            if nombre_proceso == 'intrusion': tipo_novedad = '1' 
            else: tipo_novedad = '2' #panico
            cue_ncuenta = excel[col1]
            rec_czona = excel[col2]
            rec_tFechaProceso = excel[col3]
            rec_tFechaRecepcion = excel[col4]
            _puerto = excel[col5]
            try:
                for cue_ncuenta, rec_czona, rec_tFechaProceso, rec_tFechaRecepcion, _puerto in zip(cue_ncuenta, rec_czona, rec_tFechaProceso, rec_tFechaRecepcion, _puerto):
                    
                    if rec_czona:
                        try:
                            rec_czona = int(rec_czona)
                        except ValueError:
                            rec_czona = 'NULL'
                    else:
                        rec_czona = 'NULL'
                    
                    output.write(f'{nombre_proceso.upper()},{tipo_novedad},{rec_czona},{_puerto},{rec_tFechaProceso},{rec_tFechaRecepcion},{cue_ncuenta},{estado_gestion},{fecha_ayer}\n')
                    contador += 1
                output.seek(0)
                cur.copy_from(output, tabla, sep=',', columns=('nombre_novedad', 'tipo_novedad', 'tipo_sensor', 'puerto_nov', 'fecha_proceso', 'fecha_recepcion', 'codigo_abonado', 'estado_gestion', 'fecha_novedad'), null='NULL')
                conexion.commit()
                msm_telegram(f'se insertaron {contador} valores en {nombre_proceso}')
                # mensaje_telegram('insercion', None, None, None, nombre_proceso, None, None, None, None, contador, None)
            except Exception as e:
                msm_telegram(f'Ocurrio un error al intentar insertar en la base de datos en el proceso: {nombre_proceso} \n{e}')
                # mensaje_telegram('error', None, None, None, nombre_proceso, None, None, e, None, None, None)
                print('Error:', e)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
        elif nombre_proceso == 'fallo_test':
            cue_ncuenta = excel[col1]
            rec_tFechaProceso = excel[col2]
            rec_tFechaRecepcion = excel[col3]
            tablaDatos = excel[col4]
            tipo_novedad = 4
            tipo_sensor = 0
            
            try:    
                for cue_ncuenta, rec_tFechaProceso, rec_tFechaRecepcion, tablaDatos in zip(cue_ncuenta, rec_tFechaProceso, rec_tFechaRecepcion, tablaDatos):
                    
                    output.write(f'{nombre_proceso.upper()},{tipo_novedad},{tipo_sensor},{tablaDatos},{rec_tFechaProceso},{rec_tFechaRecepcion},{cue_ncuenta},{estado_gestion},{fecha_ayer}\n')
                    contador += 1

                output.seek(0)
                cur.copy_from(output, tabla, sep=',', columns=('nombre_novedad', 'tipo_novedad', 'tipo_sensor', 'puerto_nov', 'fecha_proceso', 'fecha_recepcion', 'codigo_abonado', 'estado_gestion', 'fecha_novedad'), null='NULL')
                conexion.commit()
                msm_telegram(f'se insertaron {contador} valores en {nombre_proceso}')
                # mensaje_telegram('insercion', None, None, None, nombre_proceso, None, None, None, None, contador, None)
            except Exception as e:
                msm_telegram(f'Ocurrio un error al intentar insertar en la base de datos en el proceso: {nombre_proceso} \n{e}')
                # mensaje_telegram('error', None, None, None, nombre_proceso, None, None, e, None, None, None)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
                print('Error:', e)
                logging.error(f'Ocurrio un error en procesar_archivo_excel en el proceso: {nombre_proceso}')
                logging.error(f'{e}')
    except Exception as e:
        msm_telegram(f'ocurrio un error al intentar abrir el archivo excel \n{archivo_excel} \n{e}')
        # mensaje_telegram('ocurrio un error al intentar abrir el archivo excel', None, None, None, None, None, None, e, archivo_excel, None, None)
    # finally:
    #     cur.close()
    #     conexion.close()
    #     output.close()
    #     msm_telegram('Se cierra la conexion a la base de datos y se finaliza el proceso correctamente')
    #     # mensaje_telegram('Se cierra la conexion a la base de datos y se finaliza el proceso correctamente', None, None, None, None, None, None, None, None, None, None)
    #     fin = time.time()
    #     duracion = fin-inicio
    #     duracion_minutos = round(duracion / 60, 2)
        
    #     try:
    #         os.remove(archivo_excel)
    #         msm_telegram(f'Se elimina el archivo excel correctamente \n{archivo_excel}')
    #         # mensaje_telegram(f'Se elimina el archivo excel correctamente \n{archivo_excel}', None, None, None, None, None, None, None, archivo_excel, None, None)
    #     except Exception as e:
    #         msm_telegram(f'Ocurrio un error al intentar eliminar el archivo excel \n{archivo_excel}\n{e}')
    #         # mensaje_telegram(f'Ocurrio un error al intentar eliminar el archivo excel \n{archivo_excel}\n{e}', None, None, None, None, None, None, e, archivo_excel, None, None)
    #     # mensaje_telegram(f'el proceso duro: {duracion_minutos} minutos', None, None, None, None, None, None, None, None, None, None)
    #     msm_telegram(f'el proceso duro: {duracion_minutos} minutos')
    #     #ruta_video = detener_grabacion()
    #     #ruta_video = obtener_ruta_imagenes('grabacion.mp4')
    #     #print('ruta de la grabacion: ', ruta_video)

# procesar_archivo_excel(tabla=tabla, nombre_proceso=nombre_proceso, col1=col1, col2=col2, col3=col3, col4=col4, col5=col5)
# WebDriverWait(driver, 10).until(
#             EC.presence_of_element_located(
#                 (By.ID, "tbwContratoPersonas:frmPersonas:txtPersonaDocumentoPrincipal"))
#         )                   

# campo_documento.send_keys(Keys.ENTER)                 
# elemento_clave = WebDriverWait(driver, 10).until(
#             EC.presence_of_element_located((By.ID, "tbwContratoPersonas:frmPersonas:txtPersonaDocumentoPrincipal"))
#         )                               