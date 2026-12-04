"""Cliente MQTT de escritorio para recibir telemetría y enviar comandos a la ESP32."""

import json
import queue
import uuid

import paho.mqtt.client as mqtt


MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_PREFIX = "utp/programacion2/estacion01_7f3a/"


class ClienteMQTT:
    """Mantiene MQTT en un hilo independiente y entrega eventos mediante una cola."""

    def __init__(self):
        self.eventos = queue.Queue()
        self.conectado = False
        self._iniciado = False
        self._client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id="pc_estacion01_" + uuid.uuid4().hex[:8],
            protocol=mqtt.MQTTv311,
        )
        self._client.on_connect = self._on_connect
        self._client.on_disconnect = self._on_disconnect
        self._client.on_message = self._on_message
        self._client.on_connect_fail = self._on_connect_fail
        self._client.reconnect_delay_set(min_delay=1, max_delay=30)

    def iniciar(self):
        """Inicia la conexión de forma no bloqueante."""
        if self._iniciado:
            return
        self._iniciado = True
        try:
            self._client.connect_async(MQTT_BROKER, MQTT_PORT, keepalive=60)
            self._client.loop_start()
            self.eventos.put(("estado_cliente", "Conectando al broker MQTT"))
        except Exception as exc:
            self.conectado = False
            self.eventos.put(("error", f"No fue posible iniciar MQTT: {exc}"))

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        correcto = getattr(reason_code, "value", reason_code) == 0
        self.conectado = bool(correcto)
        if correcto:
            client.subscribe(MQTT_PREFIX + "#", qos=0)
            self.eventos.put(("estado_cliente", "Conectado al broker MQTT"))
        else:
            self.eventos.put(("error", f"El broker rechazó la conexión: {reason_code}"))

    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        self.conectado = False
        self.eventos.put(("estado_cliente", "Desconectado del broker MQTT"))

    def _on_connect_fail(self, client, userdata):
        self.conectado = False
        self.eventos.put(("estado_cliente", "No se pudo conectar al broker; reintentando"))

    def _on_message(self, client, userdata, mensaje):
        try:
            contenido = mensaje.payload.decode("utf-8")
        except UnicodeDecodeError:
            contenido = ""
        self.eventos.put(("mensaje", mensaje.topic, contenido))

    def publicar_comando(self, comando, contenido):
        """Publica un comando en cmd/<comando>. Devuelve True si se envió a MQTT."""
        if not self.conectado:
            return False
        if isinstance(contenido, (dict, list)):
            contenido = json.dumps(contenido)
        resultado = self._client.publish(
            MQTT_PREFIX + "cmd/" + comando,
            str(contenido),
            qos=1,
            retain=False,
        )
        return resultado.rc == mqtt.MQTT_ERR_SUCCESS

    def cerrar(self):
        """Detiene limpiamente el hilo de red."""
        try:
            if self._iniciado:
                self._client.disconnect()
                self._client.loop_stop()
        except Exception:
            pass
        self._iniciado = False
        self.conectado = False
