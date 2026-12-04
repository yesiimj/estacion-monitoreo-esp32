import machine


class GestorAlarmas:
    def __init__(self, pin_verde, pin_rojo, pin_buzzer, umbrales):
        self.led_verde = machine.Pin(pin_verde, machine.Pin.OUT)
        self.led_rojo = machine.Pin(pin_rojo, machine.Pin.OUT)
        self.buzzer = machine.Pin(pin_buzzer, machine.Pin.OUT)
        self.umbrales = umbrales
        self.silenciado = False
        self.estado_alerta = False
        self.histeresis = 1.5
        self.variable_activa = "ok"

    def evaluar(self, datos):
        temp = datos.get("temp", 0)
        hum = datos.get("hum", 0)
        aire = datos.get("aire", 0)

        temp_alerta = temp > self.umbrales.get("temp", 35)
        hum_alerta = hum > self.umbrales.get("hum", 80)
        aire_alerta = aire > self.umbrales.get("aire", 60)
        alerta_detectada = temp_alerta or hum_alerta or aire_alerta

        if alerta_detectada:
            self.estado_alerta = True
            if temp_alerta:
                self.variable_activa = "temp"
            elif hum_alerta:
                self.variable_activa = "hum"
            else:
                self.variable_activa = "aire"
        elif self.estado_alerta:
            temp_ok = temp <= (self.umbrales.get("temp", 35) - self.histeresis)
            hum_ok = hum <= (self.umbrales.get("hum", 80) - self.histeresis)
            aire_ok = aire <= (self.umbrales.get("aire", 60) - self.histeresis)
            if temp_ok and hum_ok and aire_ok:
                self.estado_alerta = False
                self.variable_activa = "ok"

        if self.estado_alerta:
            self.led_verde.value(0)
            self.led_rojo.value(1)
            self.buzzer.value(0 if self.silenciado else 1)
        else:
            self.led_verde.value(1)
            self.led_rojo.value(0)
            self.buzzer.value(0)

        if not self.estado_alerta:
            return False, "ok", 0, 0

        if self.variable_activa == "temp":
            return True, "temp", temp, self.umbrales.get("temp", 35)
        if self.variable_activa == "hum":
            return True, "hum", hum, self.umbrales.get("hum", 80)
        return True, "aire", aire, self.umbrales.get("aire", 60)
