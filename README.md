# Estación de Monitoreo Ambiental con ESP32

**Aplicación de referencia:** monitoreo de condiciones ambientales en un cultivo protegido o invernadero.  
**Asignatura:** Programación II · **Programa:** Ingeniería Electrónica · Universidad Tecnológica de Pereira (UTP)  
**Integrantes registrados en el proyecto:** Claudio Tovar Tovar y Juan Esteban Gómez Loaiza

---

## 1. Descripción general

La Estación de Monitoreo Ambiental es un prototipo basado en una placa ESP32, firmware MicroPython y una interfaz de escritorio desarrollada en Python con Tkinter. Su propósito es registrar algunas condiciones ambientales, comunicar las lecturas mediante MQTT y avisar localmente cuando se superan los umbrales configurados.

El sistema está compuesto por:

- **ESP32:** adquiere las lecturas de los sensores, evalúa las alarmas y controla los indicadores locales.
- **Sensores:** DHT22 para temperatura y humedad relativa; BMP180 para presión atmosférica; y un potenciómetro conectado a una entrada analógica como señal de prueba.
- **Actuadores e indicadores:** LED verde, LED rojo, buzzer y pantalla OLED SSD1306.
- **Broker MQTT:** intermediario de mensajes entre la ESP32 y el computador.
- **Interfaz gráfica:** presenta mediciones, gráficas, alertas, historial y controles remotos.

La misma solución se entrega en dos variantes de firmware: `wokwi/` para simulación y `firmware/` para una ESP32 física. La interfaz gráfica es común para ambas.

### Alcance y limitaciones

El proyecto permite consultar temperatura, humedad relativa y presión atmosférica; observar un índice analógico de prueba; activar LED y buzzer ante condiciones que superen los umbrales; visualizar información en la OLED; y modificar remotamente umbrales, intervalo de muestreo, página OLED y silencio del buzzer.

**El proyecto no controla riego, ventilación, calefacción, nebulización ni otros equipos del cultivo.** Tampoco sustituye instrumentos agrícolas calibrados ni constituye un sistema certificado de seguridad o control industrial.

**Importante sobre el índice analógico:** en el circuito base, GPIO34 recibe la señal de un potenciómetro. El porcentaje de 0 a 100 es un índice relativo utilizado para probar la entrada analógica; no es una medición real de gases ni un AQI oficial. Para incorporar un sensor de gases se debe adaptar el circuito, verificar que su salida nunca supere 3.3 V y modificar/calibrar la conversión del firmware. El proyecto tampoco incluye un sensor de humedad del suelo.

---

## 2. Arquitectura del sistema

La ESP32 y la interfaz no se conectan directamente entre sí por `localhost`. Cada una se conecta al mismo broker MQTT. El broker recibe los mensajes publicados por un dispositivo y los entrega al otro según los tópicos a los que esté suscrito.

```mermaid
flowchart TD
    A[ DHT22 ] --> C[ ESP32 con MicroPython ]
    B[ BMP180 ] --> C
    P[ Potenciómetro de prueba ] --> C
    C <--> D[ Wi-Fi / Internet ]
    D <--> E[ Broker MQTT ]
    E <--> F[ Interfaz Python / Tkinter ]
    C --> G[ LED verde / LED rojo ]
    C --> H[ Buzzer ]
    C <--> I[ Pantalla OLED SSD1306 ]
```

**Flujo de datos:**

1. La ESP32 consulta los sensores y calcula el estado de las alarmas.
2. La ESP32 publica telemetría, alertas, estado y configuración mediante MQTT.
3. La interfaz recibe los mensajes y actualiza los indicadores, gráficas e historial.
4. Cuando el usuario cambia un control, la interfaz publica un comando MQTT.
5. La ESP32 recibe el comando, valida el valor, actualiza su configuración y publica la configuración activa.

### Parámetros MQTT del proyecto

| Parámetro | Valor configurado |
|---|---|
| Broker | `broker.hivemq.com` |
| Puerto | `1883` |
| Protocolo | MQTT 3.1.1 sobre TCP |
| Prefijo | `utp/programacion2/estacion01_7f3a/` |
| Cifrado | No se utiliza TLS en la configuración académica actual |

El prefijo MQTT está definido en `firmware/config.py`, `wokwi/config.py` e `interfaz/mqtt_client.py`. Si se modifica, debe actualizarse de forma idéntica en los tres archivos.

**Aviso de seguridad:** el broker configurado es público y la conexión utiliza el puerto 1883 sin cifrado ni autenticación en esta práctica. Está destinado a pruebas académicas con datos no sensibles. Para una instalación permanente en un cultivo se recomienda migrar a un broker privado con autenticación y TLS, cambiar las credenciales y revisar la seguridad de la red.

### Tópicos utilizados

Todos los tópicos se construyen concatenando el prefijo anterior con el nombre indicado en la tabla.

| Tópico final | Dirección | Contenido |
|---|---|---|
| `telemetria` | ESP32 → interfaz | JSON con lecturas, estado de alarma y salidas. |
| `alertas` | ESP32 → interfaz | Cambios de estado entre `NORMAL` y `ALERTA`. |
| `estado` | ESP32 → interfaz | Estado de disponibilidad de la ESP32. |
| `config` | ESP32 → interfaz | Configuración activa del dispositivo. |
| `cmd/umbrales` | interfaz → ESP32 | JSON con los valores `temp`, `hum` y `aire`. |
| `cmd/intervalo` | interfaz → ESP32 | Intervalo de muestreo en milisegundos. |
| `cmd/silencio` | interfaz → ESP32 | `1` silencia el buzzer; `0` lo habilita. |
| `cmd/pantalla` | interfaz → ESP32 | `auto`, `0`, `1`, `2` o `3`. |

Si se ejecutan simultáneamente dos estaciones (por ejemplo, Wokwi y una ESP32 física), deben utilizar prefijos MQTT distintos para evitar que sus datos y comandos se mezclen. El prefijo debe cambiarse tanto en el firmware correspondiente como en `interfaz/mqtt_client.py`.

---

## 3. Componentes electrónicos y conexiones

### Diagrama de conexiones

El siguiente diagrama resume la asignación de pines utilizada en el circuito del proyecto. También se incluyen los archivos `firmware/diagram.json` y `wokwi/diagram.json`, que contienen el circuito en formato de Wokwi.

![Diagrama de conexiones de la estación](docs/conexiones_circuito.png)

### Lista de componentes

| Componente | Cantidad | Función |
|---|---:|---|
| ESP32 DevKit | 1 | Unidad de procesamiento y conectividad Wi-Fi. |
| Sensor DHT22 / AM2302 | 1 | Medición de temperatura y humedad relativa. |
| Sensor BMP180 | 1 | Medición de presión atmosférica por I²C. |
| Pantalla OLED SSD1306 I²C | 1 | Visualización local de información. |
| Potenciómetro de 10 kΩ | 1 | Señal analógica de prueba. |
| LED verde | 1 | Indicación de operación normal. |
| LED rojo | 1 | Indicación de alarma. |
| Resistencias de 1 kΩ | 2 | Limitación de corriente para los LED. |
| Buzzer activo | 1 | Alarma sonora. |
| Protoboard, cables y alimentación USB | Según montaje | Ensamblaje y alimentación del prototipo. |

### Asignación de pines

| Componente / señal | Pin ESP32 | Observación |
|---|---|---|
| DHT22 DATA | GPIO15 | Temperatura y humedad relativa. |
| BMP180 SDA | GPIO21 | Bus I²C compartido. |
| BMP180 SCL | GPIO22 | Bus I²C compartido. |
| OLED SDA | GPIO21 | Comparte el bus I²C con el BMP180. |
| OLED SCL | GPIO22 | Comparte el bus I²C con el BMP180. |
| Potenciómetro SIG | GPIO34 | Entrada analógica de prueba. |
| LED verde | GPIO26 | Cada LED lleva una resistencia de 1 kΩ. |
| LED rojo | GPIO27 | Cada LED lleva una resistencia de 1 kΩ. |
| Buzzer | GPIO25 | En montaje físico, utilizar etapa de manejo si la corriente del buzzer supera la capacidad segura del GPIO. |

El BMP180 utiliza la dirección I²C `0x77` y la OLED utiliza `0x3C`. Ambos comparten SDA y SCL. Todos los módulos deben compartir GND y respetar los niveles lógicos de 3.3 V de la ESP32.

### Precauciones para el montaje físico

- Ensamble el circuito con la alimentación desconectada.
- No aplique 5 V a GPIO34 ni a ninguna entrada de la ESP32.
- Compruebe el voltaje de alimentación de cada módulo antes de conectarlo.
- El DHT22 sin placa adaptadora puede necesitar una resistencia pull-up entre DATA y 3V3; verifique si el módulo ya la incorpora.
- Para un buzzer físico, compruebe su tensión y corriente nominales. Si excede la capacidad segura del GPIO, utilice un transistor o etapa de manejo adecuada; no conecte directamente una carga de corriente elevada al pin.
- Mantenga la ESP32 y las conexiones protegidas contra agua, polvo y condensación. El sensor DHT22 debe permanecer expuesto al aire mediante una protección ventilada.

---

## 4. Organización del repositorio

```text
estacion-monitoreo-esp32/
├── firmware/
│   ├── config.py
│   ├── main.py
│   ├── red_mqtt.py
│   ├── umqtt_simple.py
│   ├── sensores.py
│   ├── bmp180.py
│   ├── alarmas.py
│   ├── pantalla.py
│   ├── ssd1306.py
│   └── diagram.json
├── interfaz/
│   ├── main.py
│   ├── app.py
│   ├── componentes.py
│   ├── mqtt_client.py
│   └── simulador.py
├── docs/
│   └── conexiones_circuito.png
├── MANUAL_USUARIO.pdf
└── README.md
```

### ¿Qué carpeta se debe utilizar?

- **`firmware/`:** para programar una ESP32 física. Deben configurarse el SSID y la contraseña de la red Wi-Fi real de 2.4 GHz.
- **`interfaz/`:** contiene la aplicación de escritorio común a ambas variantes.

---

## 5. Simulación en Wokwi

**Enlace directo a la simulación del proyecto:** [Abrir Estación de Monitoreo Ambiental en Wokwi](https://wokwi.com/projects/482505117400578049).

La simulación compartida permite abrir directamente el circuito del proyecto en Wokwi. Para revisar o modificar sus archivos, utilice la carpeta `firmware/` incluida en este repositorio.

La carpeta `firmware/` contiene los archivos que deben utilizarse para la simulación. Esta variante está configurada para conectarse a la red virtual `Wokwi-GUEST` de Wokwi, sin contraseña. No se debe reemplazar por el nombre de la red Wi-Fi personal.

---

## 6. Instalación y ejecución de la interfaz gráfica

La interfaz se ejecuta desde un computador con Python instalado. La aplicación inicia en modo MQTT y trata de conectarse al mismo broker utilizado por la ESP32.

1. Instale Python 3 en el computador.
2. Abra una terminal en la carpeta raíz `estacion-monitoreo-esp32/`.
3. Instale las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Ejecute la aplicación:

   ```bash
   python interfaz/main.py
   ```

La dependencia externa es `paho-mqtt`. Tkinter forma parte de muchas instalaciones de Python para escritorio; si su distribución de Python no lo incluye, deberá instalar el paquete Tk correspondiente a su sistema operativo.

Para la operación por MQTT, el computador y la ESP32 deben tener acceso a Internet y coincidir en broker, puerto y prefijo MQTT. La simulación local de escritorio se puede activar desde el menú **Conexión → Usar simulador local**; este modo no representa una conexión con la ESP32.

---

## 7. Uso de la interfaz

La interfaz contiene las siguientes vistas y controles:

### Monitoreo en vivo

Presenta las lecturas recibidas de la ESP32: temperatura, humedad relativa, presión e índice analógico de prueba. También informa el estado de las alarmas y de las salidas LED/buzzer. El indicador de conexión permite distinguir el estado del broker y la disponibilidad de la ESP32.

### Gráficas en tiempo real

Muestra la evolución reciente de las variables supervisadas. Las gráficas conservan una ventana de muestras recientes durante la ejecución de la aplicación. La escala visual de las series no debe interpretarse como una equivalencia entre unidades diferentes.

### Configuración y control

Permite enviar a la ESP32:

- Umbral de temperatura: valor inicial 35 °C; rango aceptado de 0 a 80 °C.
- Umbral de humedad relativa: valor inicial 80 %; rango aceptado de 10 a 100 %.
- Umbral del índice analógico: valor inicial 60 %; rango aceptado de 5 a 100 %.
- Intervalo de muestreo: 2000, 3000, 5000 o 10000 ms.
- Página de la pantalla OLED: `auto`, `0`, `1`, `2` o `3`.
- Silencio del buzzer: permite silenciar o habilitar la alarma sonora.

Los umbrales incluidos son valores iniciales de software y no recomendaciones agronómicas universales. Deben ajustarse según el cultivo, la etapa de crecimiento y el criterio técnico de quien opere la estación.

### Historial de eventos

Registra eventos de conexión, alertas y cambios realizados durante la sesión actual. El historial se conserva en memoria y se pierde al cerrar la aplicación; no se guarda automáticamente en un archivo.

### Otros controles

- **Pausar panel:** detiene la actualización visual de la interfaz; no detiene las lecturas ni las publicaciones realizadas por la ESP32.
- **Simular Alerta:** solo está disponible en el simulador local de escritorio. No genera una alarma artificial en una ESP32 conectada por MQTT.
- **Limpiar Historial:** elimina los eventos mostrados durante la sesión actual.
- **Conectar / Reconectar ESP32 por MQTT:** solicita nuevamente la conexión de la interfaz al broker.

### Funcionamiento de las alarmas

La alarma se activa cuando una de las variables supervisadas supera su umbral configurado. El LED rojo y el buzzer indican el estado de alerta; el LED verde indica operación normal. La recuperación utiliza una histéresis de 1.5 unidades: la alarma se desactiva cuando las variables quedan por debajo de sus respectivos umbrales menos ese margen.

---

## 8. Recomendaciones para instalar la estación en un cultivo

- Instale el DHT22 aproximadamente a la altura de las plantas, en un lugar ventilado y sombreado. Evite radiación solar directa, salpicaduras, paredes calientes y fuentes de humedad directa.
- Proteja la ESP32, la pantalla y las conexiones dentro de una caja adecuada para el ambiente. No encierre herméticamente el DHT22; utilice una protección ventilada que permita el intercambio de aire.
- El BMP180 debe estar expuesto a la presión atmosférica. Evite sellarlo en un recinto hermético y protéjalo de gotas y condensación.
- Compruebe que exista cobertura Wi-Fi de 2.4 GHz en el punto de instalación. La interfaz requiere conectividad con el broker para recibir datos en vivo.
- Revise periódicamente la alimentación, fijación de cables, conectores, humedad, condensación y coherencia de las lecturas.
- Compare periódicamente los datos con instrumentos de referencia antes de utilizarlos para apoyar decisiones de manejo del cultivo.

Estas recomendaciones son orientativas. La ubicación definitiva depende del tipo de cultivo, estructura del invernadero, circulación de aire y condiciones ambientales del lugar.

---

## 9. Limitaciones y uso responsable

La estación es un prototipo académico de monitoreo. No mide humedad del suelo, radiación solar, luminosidad, CO₂ ni concentración calibrada de gases. El índice analógico de la versión base corresponde a un potenciómetro. No activa automáticamente sistemas de riego, ventilación, calefacción o nebulización.

No utilice estas lecturas como único fundamento para decisiones críticas del cultivo. Contrástelas con instrumentos de referencia y criterios agronómicos apropiados. La estación no es un dispositivo certificado de seguridad ni de control industrial.

La interfaz mantiene gráficas e historial en memoria durante la sesión; no dispone de almacenamiento persistente automático. El broker MQTT actual es público y no cifra la comunicación. Para un despliegue permanente se requiere endurecer la seguridad, validar la alimentación y protección física, y verificar/calibrar los sensores en el entorno real.

---

## 10. Lista de verificación para la primera puesta en marcha

- [ ] El circuito está montado con la alimentación desconectada y las conexiones revisadas.
- [ ] Todos los módulos comparten GND y las señales respetan el nivel de 3.3 V.
- [ ] El DHT22 y el BMP180 entregan lecturas válidas.
- [ ] El potenciómetro se reconoce como entrada analógica de prueba.
- [ ] La ESP32 se conecta al Wi-Fi configurado.
- [ ] El monitor serial confirma la conexión MQTT y la suscripción a comandos.
- [ ] La interfaz muestra la ESP32 en línea y recibe telemetría.
- [ ] Un cambio de umbral desde la interfaz se refleja en la configuración recibida desde la ESP32.
- [ ] El cambio de intervalo, pantalla OLED y silencio del buzzer funciona.
- [ ] Se verifica una alerta de prueba y posteriormente se restauran los umbrales de operación.

---

## 11. Manual de usuario

El archivo [`MANUAL_USUARIO.pdf`](MANUAL_USUARIO.pdf) contiene la guía ilustrada de instalación y operación. Incluye lista de materiales, montaje físico, ubicación de sensores, configuración de Wi-Fi, carga del firmware en ESP32 física, simulación en Wokwi, conexión MQTT, explicación de las vistas de la interfaz, mantenimiento y solución de problemas.

---

## 12. Referencias técnicas

- Espressif Systems, *ESP32-DevKitC V4 Getting Started Guide*: <https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html>
- Espressif Systems, *ESP32 Series Datasheet*: <https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf>
- Aosong, *AM2302 Technical Manual*: <https://www.aosong.com/uploadfiles/2025/04/20250417105409216.pdf>
- Bosch Sensortec, *BMP180 Data Sheet*: <https://www.mouser.com/datasheet/2/783/BST-BMP180-DS000-1509579.pdf>
- Wokwi, *ESP32 WiFi Networking*: <https://docs.wokwi.com/guides/esp32-wifi>
- MicroPython, *ESP32 Quick Reference*: <https://docs.micropython.org/en/latest/esp32/quickref.html>
