"""Controlador básico BMP180 para MicroPython (lectura de presión en hPa)."""

import time


class BMP180:
    REG_CALIBRACION = 0xAA
    REG_CONTROL = 0xF4
    REG_DATOS = 0xF6
    COMANDO_TEMPERATURA = 0x2E
    COMANDO_PRESION = 0x34

    def __init__(self, i2c, address=0x77, oversampling=0):
        self.i2c = i2c
        self.address = address
        self.oversampling = max(0, min(3, int(oversampling)))
        self._leer_calibracion()

    def _leer_calibracion(self):
        datos = self.i2c.readfrom_mem(self.address, self.REG_CALIBRACION, 22)
        valores = []
        for indice in range(0, 22, 2):
            valor = (datos[indice] << 8) | datos[indice + 1]
            if indice not in (6, 8, 10):
                if valor & 0x8000:
                    valor -= 65536
            valores.append(valor)

        (
            self.ac1, self.ac2, self.ac3, self.ac4, self.ac5, self.ac6,
            self.b1, self.b2, self.mb, self.mc, self.md,
        ) = valores

    def _leer_temperatura_sin_compensar(self):
        self.i2c.writeto_mem(
            self.address, self.REG_CONTROL, bytes([self.COMANDO_TEMPERATURA])
        )
        time.sleep_ms(5)
        datos = self.i2c.readfrom_mem(self.address, self.REG_DATOS, 2)
        return (datos[0] << 8) | datos[1]

    def _leer_presion_sin_compensar(self):
        comando = self.COMANDO_PRESION + (self.oversampling << 6)
        self.i2c.writeto_mem(self.address, self.REG_CONTROL, bytes([comando]))
        time.sleep_ms(5 + (3 << self.oversampling))
        datos = self.i2c.readfrom_mem(self.address, self.REG_DATOS, 3)
        valor = (datos[0] << 16) | (datos[1] << 8) | datos[2]
        return valor >> (8 - self.oversampling)

    def leer(self):
        """Retorna temperatura en °C y presión en Pa."""
        ut = self._leer_temperatura_sin_compensar()
        up = self._leer_presion_sin_compensar()

        x1 = ((ut - self.ac6) * self.ac5) >> 15
        denominador = x1 + self.md
        if denominador == 0:
            raise OSError("Coeficientes de calibración BMP180 inválidos")
        x2 = (self.mc << 11) // denominador
        b5 = x1 + x2
        temperatura = ((b5 + 8) >> 4) / 10.0

        b6 = b5 - 4000
        x1 = (self.b2 * ((b6 * b6) >> 12)) >> 11
        x2 = (self.ac2 * b6) >> 11
        x3 = x1 + x2
        b3 = (((self.ac1 * 4 + x3) << self.oversampling) + 2) >> 2

        x1 = (self.ac3 * b6) >> 13
        x2 = (self.b1 * ((b6 * b6) >> 12)) >> 16
        x3 = (x1 + x2 + 2) >> 2
        b4 = (self.ac4 * (x3 + 32768)) >> 15
        if b4 == 0:
            raise OSError("Lectura BMP180 inválida")

        b7 = (up - b3) * (50000 >> self.oversampling)
        if b7 < 0x80000000:
            presion = (b7 * 2) // b4
        else:
            presion = (b7 // b4) * 2

        x1 = (presion >> 8) * (presion >> 8)
        x1 = (x1 * 3038) >> 16
        x2 = (-7357 * presion) >> 16
        presion += (x1 + x2 + 3791) >> 4

        return temperatura, presion
