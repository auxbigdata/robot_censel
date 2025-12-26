from config import *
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

# horarios_procesos = [
#     #nombre_proceso                 hora_ejecucion  hora_desde hora_hasta          codigo_alarma                    columnas_excel1    columnas_excel2      columnas_excel3         columnas_excel4    columnas_excel5     tabla                         
#     ('baterias1',  fecha_hoy, fecha_hoy,   '7:00 PM', '12:00', '07:00', 'FALLO DE BATERIA / BATTERY FAILURE - LOW', 'cue_ncuenta', '',                  '',                    '',                    '',        'registro_codigo_seguridad'),
#     ('baterias2',  fecha_hoy, fecha_hoy,   '3:03 PM','00:00',  '12:00', 'FALLO DE BATERIA / BATTERY FAILURE - LOW', 'cue_ncuenta', '',                  '',                    '',                    '',        'registro_codigo_seguridad'),
#     ('intrusion',  fecha_ayer,  fecha_hoy,  '3:07 PM', '19:00', '05:30', 'INTRUSION - BUR',                          'cue_ncuenta', 'rec_czona',         'rec_tFechaProceso',   'rec_tFechaRecepcion', '_puerto', 'seg_control_novedades'),
#     ('fallo_test', fecha_ayer,  fecha_hoy,  '10:31 AM', '19:00', '07:00', 'FALLO DE TEST / TEST FAIL - FTS',          'cue_ncuenta', 'rec_tFechaProceso', 'rec_tFechaRecepcion', 'tablaDatos',          '',        'seg_control_novedades'),
#     ('panico',     fecha_ayer,  fecha_ayer, '8:59 AM', '00:00', '23:50', 'PANICO SILENCIOSO / PANIC SILENCE - DUR',  'cue_ncuenta', 'rec_czona',         'rec_tFechaProceso',   'rec_tFechaRecepcion', '_puerto', 'seg_control_novedades') #funciona
#     ]


# for nombre_proceso, fecha_desde, fecha_hasta, hora_ejecucion, hora_desde, hora_hasta, codigo_alarma, col1, col2, col3, col4, col5, tabla in horarios_procesos:
#     if hora_ejecucion == hora_actual:
#         # Guardamos cada valor en una variable individual
#         nombre_proceso = nombre_proceso
#         fecha_desde = fecha_desde
#         fecha_hasta = fecha_hasta
#         hora_ejecucion = hora_ejecucion
#         hora_desde = hora_desde
#         hora_hasta = hora_hasta
#         codigo_alarma = codigo_alarma
#         col1 = col1
#         col2 = col2
#         col3 = col3
#         col4 = col4
#         col5 = col5
#         tabla = tabla

#         break  # Salir del bucle al encontrar coincidencia

# if "nombre_proceso" in locals():
#     print(f"Proceso encontrado: {nombre_proceso}, Tabla: {tabla}, Código de alarma: {codigo_alarma}")
# else:
#     print("No hay procesos programados para esta hora.")  
driver = webdriver.Firefox()
boton_salir = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID,"button-1034"))
                )