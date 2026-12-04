import network
import socket
import time
import json
from umqtt_simple import MQTTClient
from config import (
    WIFI_SSID, WIFI_PASSWORD, WIFI_BSSID, WIFI_TIMEOUT_MS,
    MQTT_BROKER, MQTT_PORT, MQTT_KEEPALIVE_S, MQTT_RETRY_MS,
)


class ClienteMQTT:
    def __init__(self, prefix, broker, port, callback_cmd):
        self.prefix = prefix
        self.broker = broker
        self.port = port
        self.callback_cmd = callback_cmd
        self.client = None
        self.wlan = network.WLAN(network.STA_IF)
        self.ip = "0.0.0.0"
        self.conectado_mqtt = False
        self.ultimo_intento = time.ticks_ms()
        self.ultimo_ping = time.ticks_ms()
        self.intervalo_reconexion = MQTT_RETRY_MS

    def conectar_wifi(self, ssid=WIFI_SSID, password=WIFI_PASSWORD):
        """Conecta a Wokwi-GUEST y confirma que DNS responde."""
        try:
            self.wlan.active(True)
            if not self.wlan.isconnected():
                print("
[RED] Conectando a Wi-Fi:", ssid)
                try:
                    # BSSID fijo de Wokwi-GUEST: evita el tiempo de escaneo.
                    self.wlan.connect(ssid, password, bssid=WIFI_BSSID)
                except TypeError:
                    # Compatibilidad con builds MicroPython sin argumento bssid.
                    self.wlan.connect(ssid, password)

                inicio = time.ticks_ms()
                ultimo_mensaje = inicio
                while not self.wlan.isconnected():
                    ahora = time.ticks_ms()
                    if time.ticks_diff(ahora, inicio) >= WIFI_TIMEOUT_MS:
                        break
                    if time.ticks_diff(ahora, ultimo_mensaje) >= 1000:
                        ultimo_mensaje = ahora
                        try:
                            print("[RED] Esperando Wi-Fi; estado WLAN =", self.wlan.status())
                        except Exception:
                            print("[RED] Esperando asociación Wi-Fi...")
                    time.sleep_ms(100)

            if not self.wlan.isconnected():
                try:
                    print("[ERROR] Wi-Fi no conectado. Estado:", self.wlan.status())
                except Exception as exc:
                    print("[ERROR] Wi-Fi no conectado:", exc)
                print("[AYUDA] Verifica que la simulación esté en línea y usa Wokwi-GUEST sin contraseña.")
                return False

            self.ip = self.wlan.ifconfig()[0]
            print("[OK] Wi-Fi conectado. IP:", self.ip)

            # El Wi-Fi puede estar asociado aunque DNS/Internet no funcione.
            try:
                respuesta_dns = socket.getaddrinfo(self.broker, self.port, 0, socket.SOCK_STREAM)
                print("[OK] DNS/Internet disponible:", self.broker, "->", respuesta_dns[0][-1][0])
            except Exception as exc:
                print("[ERROR] Wi-Fi conectado, pero no se pudo resolver el broker por DNS:", exc)
                print("[AYUDA] Revisa el acceso a Internet del Gateway de Wokwi o la red de tu computador.")
                return False
            return True
        except Exception as exc:
            print("[ERROR] Excepción durante conexión Wi-Fi:", repr(exc))
            return False

    def conectar_mqtt(self):
        try:
            client_id = "esp32_estacion_" + str(time.ticks_ms())
            self.client = MQTTClient(
                client_id,
                self.broker,
                port=self.port,
                keepalive=MQTT_KEEPALIVE_S,
                connect_timeout=10,
                socket_timeout=5,
            )
            self.client.set_callback(self.callback_cmd)
            topico_estado = (self.prefix + "estado").encode("utf-8")
            self.client.set_last_will(topico_estado, b"offline", retain=True, qos=1)
            print("[RED] Abriendo conexión TCP/MQTT con", self.broker, self.port)
            self.client.connect()
            self.client.subscribe((self.prefix + "cmd/#").encode("utf-8"), qos=1)
            self.client.publish(topico_estado, b"online", retain=True, qos=1)
            self.conectado_mqtt = True
            self.ultimo_intento = time.ticks_ms()
            self.ultimo_ping = self.ultimo_intento
            print("[OK] MQTT conectado y suscrito. Prefijo:", self.prefix)
            return True
        except Exception as exc:
            print("[ERROR] Wi-Fi puede estar conectado, pero falló MQTT:", repr(exc))
            self.conectado_mqtt = False
            if self.client:
                self.client.close()
            self.client = None
            self.ultimo_intento = time.ticks_ms()
            return False

    def verificar_mensajes(self):
        ahora = time.ticks_ms()
        if self.conectado_mqtt and self.client:
            try:
                self.client.check_msg()
                if time.ticks_diff(ahora, self.ultimo_ping) >= 25000:
                    self.client.ping()
                    self.ultimo_ping = ahora
                return
            except Exception as exc:
                print("[ERROR] Conexión MQTT perdida:", repr(exc))
                self.conectado_mqtt = False
                if self.client:
                    self.client.close()
                self.client = None

        if time.ticks_diff(ahora, self.ultimo_intento) >= self.intervalo_reconexion:
            self.ultimo_intento = ahora
            if not self.wlan.isconnected():
                self.conectar_wifi()
            if self.wlan.isconnected():
                self.conectar_mqtt()

    def publicar(self, subtopico, payload, retain=False, qos=0):
        if not (self.conectado_mqtt and self.client):
            return False
        try:
            topico = (self.prefix + subtopico).encode("utf-8")
            if isinstance(payload, (dict, list)):
                payload = json.dumps(payload)
            if not isinstance(payload, bytes):
                payload = str(payload).encode("utf-8")
            self.client.publish(topico, payload, retain=retain, qos=qos)
            return True
        except Exception as exc:
            print("[ERROR] Publicando MQTT:", repr(exc))
            self.conectado_mqtt = False
            if self.client:
                self.client.close()
            self.client = None
            return False
