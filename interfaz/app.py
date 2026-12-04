import json
import time
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from simulador import SimuladorEstacion
from mqtt_client import ClienteMQTT
from componentes import PanelSensores, PanelGraficas, PanelControl, PanelHistorial


class InterfazEstacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Estación de Monitoreo Ambiental - estacion01")
        self.geometry("980x660")
        self.minsize(880, 580)
        self.configure(bg="#f0f4f8")

        self.simulador = SimuladorEstacion()
        self.mqtt = ClienteMQTT()
        self.modo = "mqtt"  # mqtt: ESP32/Wokwi; local: simulador de escritorio
        self.pausado = False
        self.alerta_previa = False
        self.id_after = None
        self.botones_menu = {}
        self.vista_actual = "monitoreo"
        self.umbrales = {"temp": 35.0, "hum": 80.0, "aire": 60}
        self.intervalo_ms = 2000
        self.modo_pantalla = "auto"
        self.silenciado = False
        self.estado_esp32 = "desconocido"
        self.ultima_telemetria = None
        self.ultimo_muestreo_local = 0.0

        self._configurar_estilos()
        self._crear_barra_menu()
        self._construir_interfaz()
        self._mostrar_vista("monitoreo")
        self.protocol("WM_DELETE_WINDOW", self._cerrar_aplicacion)
        self._registrar_evento("SISTEMA", "Interfaz gráfica iniciada", "OK")

        self._conectar_mqtt(mostrar_mensaje=False)
        self._ciclo_actualizacion()

    def _configurar_estilos(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#e2e8f0",
            foreground="#1e293b",
        )
        style.configure("Horizontal.TProgressbar", thickness=14)

    def _crear_barra_menu(self):
        barra_menu = tk.Menu(self)

        menu_vistas = tk.Menu(barra_menu, tearoff=0)
        menu_vistas.add_command(label="Monitoreo en Vivo", command=lambda: self._mostrar_vista("monitoreo"))
        menu_vistas.add_command(label="Gráficas en Tiempo Real", command=lambda: self._mostrar_vista("graficas"))
        menu_vistas.add_command(label="Configuración y Control", command=lambda: self._mostrar_vista("control"))
        menu_vistas.add_command(label="Historial de Eventos", command=lambda: self._mostrar_vista("historial"))
        menu_vistas.add_separator()
        menu_vistas.add_command(label="Panel Completo", command=lambda: self._mostrar_vista("general"))
        barra_menu.add_cascade(label="Vistas", menu=menu_vistas)

        menu_conexion = tk.Menu(barra_menu, tearoff=0)
        menu_conexion.add_command(label="Conectar / Reconectar ESP32 por MQTT", command=self._conectar_mqtt)
        menu_conexion.add_command(label="Usar simulador local", command=self._usar_simulador_local)
        barra_menu.add_cascade(label="Conexión", menu=menu_conexion)

        menu_acciones = tk.Menu(barra_menu, tearoff=0)
        menu_acciones.add_command(label="Simular Alerta (solo modo local)", command=self._simular_pico)
        menu_acciones.add_command(label="Limpiar Historial", command=self._limpiar_historial_menu)
        menu_acciones.add_separator()
        menu_acciones.add_command(label="Salir", command=self._cerrar_aplicacion)
        barra_menu.add_cascade(label="Acciones", menu=menu_acciones)

        menu_ayuda = tk.Menu(barra_menu, tearoff=0)
        menu_ayuda.add_command(
            label="Acerca del Proyecto",
            command=lambda: messagebox.showinfo(
                "Información del Proyecto",
                "Estación de Monitoreo Ambiental (estacion01)\n"
                "Sensores: DHT22, BMP180 y potenciómetro como señal analógica\n"
                "Actuadores: LED Verde, LED Rojo, Buzzer y OLED\n"
                "Comunicación: MQTT bidireccional",
            ),
        )
        barra_menu.add_cascade(label="Ayuda", menu=menu_ayuda)
        self.config(menu=barra_menu)

    def _construir_interfaz(self):
        frame_header = tk.Frame(self, bg="#2b3674", padx=20, pady=12)
        frame_header.pack(fill="x")

        tk.Label(
            frame_header,
            text="ESTACIÓN DE MONITOREO AMBIENTAL",
            bg="#2b3674",
            fg="white",
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left")

        self.lbl_info_sys = tk.Label(
            frame_header,
            text="ID: estacion01 | Modo: MQTT | Conectando...",
            bg="#2b3674",
            fg="#c7d2fe",
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_info_sys.pack(side="right")

        self.banner_alerta = tk.Label(
            self,
            text="ESPERANDO DATOS DE LA ESP32...",
            bg="#64748b",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            pady=8,
        )
        self.banner_alerta.pack(fill="x")

        cuerpo = tk.Frame(self, bg="#f0f4f8")
        cuerpo.pack(fill="both", expand=True)

        menu_lateral = tk.Frame(cuerpo, bg="#3b4cca", width=215, padx=12, pady=18)
        menu_lateral.pack(side="left", fill="y")
        menu_lateral.pack_propagate(False)

        tk.Label(
            menu_lateral,
            text="NAVEGACIÓN",
            bg="#3b4cca",
            fg="#c7d2fe",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(0, 14), padx=8)

        opciones = [
            ("monitoreo", "Monitoreo en Vivo"),
            ("graficas", "Gráficas en Vivo"),
            ("control", "Configuración"),
            ("historial", "Historial"),
            ("general", "Panel Completo"),
        ]

        for clave, texto in opciones:
            btn = tk.Button(
                menu_lateral,
                text=texto,
                font=("Segoe UI", 11, "bold"),
                bg="#3b4cca",
                fg="white",
                activebackground="#5a67d8",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=14,
                pady=12,
                cursor="hand2",
                command=lambda c=clave: self._mostrar_vista(c),
            )
            btn.pack(fill="x", pady=4)
            btn.bind(
                "<Enter>",
                lambda _e, b=btn, c=clave: b.config(bg="#5a67d8") if self.vista_actual != c else None,
            )
            btn.bind(
                "<Leave>",
                lambda _e, b=btn, c=clave: b.config(bg="#3b4cca") if self.vista_actual != c else None,
            )
            self.botones_menu[clave] = btn

        self.area_contenido = tk.Frame(cuerpo, bg="#f0f4f8", padx=12, pady=10)
        self.area_contenido.pack(side="right", fill="both", expand=True)

        self.panel_sensores = PanelSensores(self.area_contenido)
        self.panel_graficas = PanelGraficas(self.area_contenido)
        callbacks = {
            "actualizar_umbrales": self._actualizar_umbrales,
            "cambiar_intervalo": self._cambiar_intervalo,
            "cambiar_pantalla": self._cambiar_pantalla,
            "alternar_silencio": self._alternar_silencio,
            "alternar_pausa": self._alternar_pausa,
            "simular_pico": self._simular_pico,
        }
        self.panel_control = PanelControl(self.area_contenido, callbacks)
        self.panel_historial = PanelHistorial(self.area_contenido)

        self.var_estado_barra = tk.StringVar(value="MQTT | ESP32: esperando conexión")
        barra_estado = tk.Label(
            self,
            textvariable=self.var_estado_barra,
            bg="#e2e8f0",
            fg="#334155",
            font=("Segoe UI", 10),
            anchor="w",
            padx=14,
            pady=5,
        )
        barra_estado.pack(fill="x", side="bottom")

    def _mostrar_vista(self, vista):
        self.vista_actual = vista
        for clave, btn in self.botones_menu.items():
            btn.config(bg="#ff6b6b" if clave == vista else "#3b4cca", fg="white")

        self.panel_sensores.pack_forget()
        self.panel_graficas.pack_forget()
        self.panel_control.pack_forget()
        self.panel_historial.pack_forget()

        if vista == "monitoreo":
            self.panel_sensores.pack(fill="both", expand=True)
        elif vista == "graficas":
            self.panel_graficas.pack(fill="both", expand=True)
        elif vista == "control":
            self.panel_control.pack(fill="both", expand=True)
        elif vista == "historial":
            self.panel_historial.pack(fill="both", expand=True)
        elif vista == "general":
            self.panel_sensores.pack(fill="x")
            self.panel_graficas.pack(fill="both", expand=True)

    def _conectar_mqtt(self, mostrar_mensaje=True):
        self.modo = "mqtt"
        self.alerta_previa = False
        self.panel_control.establecer_modo_mqtt(True)
        self.mqtt.iniciar()
        self._actualizar_estado_superior(
            "Conectando al broker MQTT", conectado=self.mqtt.conectado
        )
        self._actualizar_barra_estado()
        if mostrar_mensaje:
            messagebox.showinfo(
                "Conexión MQTT",
                "La interfaz está intentando conectarse al broker.\n"
                "Inicia también la simulación de Wokwi para recibir datos de la ESP32.",
            )

    def _usar_simulador_local(self):
        self.modo = "local"
        self.alerta_previa = False
        self.ultimo_muestreo_local = 0.0
        self.panel_control.establecer_modo_mqtt(False)
        self.umbrales = dict(self.simulador.umbrales)
        self.intervalo_ms = self.simulador.intervalo_ms
        self.modo_pantalla = self.simulador.modo_pantalla
        self.silenciado = self.simulador.silenciado
        self.panel_sensores.actualizar_limites(self.umbrales)
        self.panel_control.actualizar_configuracion(
            self.umbrales, self.intervalo_ms, self.modo_pantalla, self.silenciado
        )
        self._actualizar_estado_superior("Simulador local", conectado=True)
        self._registrar_evento("SISTEMA", "Se activó el simulador local de escritorio", "LOCAL")
        self._actualizar_barra_estado()

    def _actualizar_estado_superior(self, texto, conectado):
        estado_broker = "Conectado" if conectado else "Sin conexión"
        if self.modo == "local":
            self.lbl_info_sys.config(text="ID: estacion01 | Modo: Local")
        else:
            estado_esp32 = self.estado_esp32.upper()
            self.lbl_info_sys.config(
                text=f"ID: estacion01 | Broker: {estado_broker} | ESP32: {estado_esp32}"
            )
            if conectado and self.estado_esp32 == "desconocido" and self.ultima_telemetria is None:
                self.banner_alerta.config(
                    text="BROKER MQTT CONECTADO | ESP32 AÚN NO DETECTADA",
                    bg="#64748b",
                )
        if not conectado and self.modo == "mqtt" and self.ultima_telemetria is None:
            self.banner_alerta.config(text=texto, bg="#64748b")

    def _procesar_eventos_mqtt(self):
        while True:
            try:
                evento = self.mqtt.eventos.get_nowait()
            except Exception:
                break

            tipo = evento[0]
            if tipo == "estado_cliente":
                texto = evento[1]
                conectado = self.mqtt.conectado
                self._actualizar_estado_superior(texto, conectado)
                if conectado:
                    self._registrar_evento("MQTT", "Conexión con el broker establecida", "CONECTADO")
                else:
                    self._registrar_evento("MQTT", texto, "DESCONECTADO")
            elif tipo == "error":
                self._registrar_evento("MQTT", evento[1], "ERROR")
                if self.modo == "mqtt":
                    self.banner_alerta.config(text=evento[1], bg="#64748b")
            elif tipo == "mensaje":
                _tipo, topico, contenido = evento
                self._procesar_mensaje_mqtt(topico, contenido)

    def _procesar_mensaje_mqtt(self, topico, contenido):
        try:
            if topico.endswith("/telemetria"):
                datos = json.loads(contenido)
                self.ultima_telemetria = datos
                if self.modo == "mqtt" and not self.pausado:
                    self._actualizar_datos(datos)
            elif topico.endswith("/config"):
                config = json.loads(contenido)
                if self.modo == "mqtt":
                    self.umbrales = {
                        "temp": float(config.get("umbral_temp", self.umbrales["temp"])),
                        "hum": float(config.get("umbral_hum", self.umbrales["hum"])),
                        "aire": int(config.get("umbral_aire", self.umbrales["aire"])),
                    }
                    self.intervalo_ms = int(config.get("intervalo_ms", self.intervalo_ms))
                    self.modo_pantalla = str(config.get("pantalla", self.modo_pantalla))
                    self.silenciado = bool(config.get("silencio", self.silenciado))
                    self.panel_sensores.actualizar_limites(self.umbrales)
                    self.panel_control.actualizar_configuracion(
                        self.umbrales, self.intervalo_ms, self.modo_pantalla, self.silenciado
                    )
                    self._actualizar_barra_estado()
            elif topico.endswith("/estado"):
                estado = contenido.strip().lower()
                self.estado_esp32 = estado
                if self.modo == "mqtt":
                    if estado == "online":
                        self.banner_alerta.config(text="ESP32 EN LÍNEA | RECIBIENDO TELEMETRÍA", bg="#0284c7")
                    else:
                        self.banner_alerta.config(text="ESP32 DESCONECTADA", bg="#64748b")
                    self._actualizar_estado_superior(
                        "Conexión MQTT disponible", conectado=self.mqtt.conectado
                    )
                    self._actualizar_barra_estado()
            elif topico.endswith("/alertas"):
                # Se conserva el tópico para depuración; la telemetría actualiza el panel
                # y registra la transición sin duplicar eventos en el historial.
                pass
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            self._registrar_evento("MQTT", f"Mensaje inválido en {topico}: {exc}", "ERROR")

    def _ciclo_actualizacion(self):
        self._procesar_eventos_mqtt()

        ahora = time.monotonic()
        if (
            self.modo == "local"
            and not self.pausado
            and ahora - self.ultimo_muestreo_local >= self.simulador.intervalo_ms / 1000.0
        ):
            self.ultimo_muestreo_local = ahora
            datos = self.simulador.generar_lectura()
            self.ultima_telemetria = datos
            self._actualizar_datos(datos)

        self.id_after = self.after(100, self._ciclo_actualizacion)

    def _actualizar_datos(self, datos):
        datos = dict(datos)
        datos.setdefault("categoria", self.simulador.obtener_categoria_aire(int(datos.get("aire", 0))))
        datos.setdefault("alerta", False)
        datos.setdefault("var_alerta", "")
        datos.setdefault("val_alerta", 0)
        datos.setdefault("umb_alerta", 0)
        datos.setdefault("led_verde", not datos["alerta"])
        datos.setdefault("led_rojo", datos["alerta"])
        datos.setdefault("buzzer_activo", datos["alerta"] and not self.silenciado)
        datos.setdefault("uptime_s", 0)

        # La interfaz conserva los mismos nombres de variables para ambos modos.
        self.panel_sensores.actualizar_vista(datos, self.umbrales)
        self.panel_graficas.agregar_muestra(datos)

        if self.modo == "mqtt":
            self.lbl_info_sys.config(
                text=f"ID: estacion01 | MQTT: {'OK' if self.mqtt.conectado else '...'} | "
                f"ESP32: {self.estado_esp32} | Tiempo activo: {int(datos['uptime_s'])}s"
            )
        else:
            self.lbl_info_sys.config(
                text=f"ID: estacion01 | Modo: Local | Tiempo activo: {int(datos['uptime_s'])}s"
            )

        if datos["alerta"]:
            nombres = {"temp": "Temperatura", "hum": "Humedad", "aire": "Calidad del aire"}
            variable = nombres.get(datos.get("var_alerta"), datos.get("var_alerta", "Variable"))
            self.banner_alerta.config(
                text=f"¡ALERTA ACTIVA! {variable} = {datos['val_alerta']} (Umbral: {datos['umb_alerta']})",
                bg="#ef4444",
            )
            if not self.alerta_previa:
                self._registrar_evento(
                    "ALARMA",
                    f"{variable} superó el umbral ({datos['val_alerta']} > {datos['umb_alerta']})",
                    "ALERTA",
                )
        else:
            self.banner_alerta.config(text="ESTADO DEL SISTEMA: OPERACIÓN NORMAL", bg="#10b981")
            if self.alerta_previa:
                self._registrar_evento("RECUPERACIÓN", "Variables dentro del rango seguro", "NORMAL")
        self.alerta_previa = bool(datos["alerta"])

    def _actualizar_umbrales(self, u_temp, u_hum, u_aire):
        nuevos = {"temp": u_temp, "hum": u_hum, "aire": u_aire}
        if self.modo == "mqtt":
            enviado = self.mqtt.publicar_comando("umbrales", nuevos)
            estado = "ENVIADO" if enviado else "SIN CONEXIÓN"
            detalle = "Solicitud de actualización de umbrales enviada a la ESP32"
            if not enviado:
                messagebox.showwarning("Sin conexión", "No hay conexión MQTT. Los umbrales no se enviaron a la ESP32.")
        else:
            self.simulador.umbrales = nuevos
            self.umbrales = dict(nuevos)
            estado = "APLICADO"
            detalle = "Umbrales actualizados en el simulador local"
        if self.modo == "local":
            self.panel_sensores.actualizar_limites(nuevos)
        elif not enviado:
            # Si no se pudo enviar, los campos vuelven a mostrar la configuración real.
            self.panel_control.actualizar_configuracion(
                self.umbrales, self.intervalo_ms, self.modo_pantalla, self.silenciado
            )
        self._registrar_evento("CONFIG", detalle, estado)
        self._actualizar_barra_estado()

    def _cambiar_intervalo(self, ms):
        if self.modo == "mqtt":
            enviado = self.mqtt.publicar_comando("intervalo", str(ms))
            estado = "ENVIADO" if enviado else "SIN CONEXIÓN"
            if not enviado:
                messagebox.showwarning("Sin conexión", "No hay conexión MQTT para cambiar el intervalo de la ESP32.")
                self.panel_control.actualizar_configuracion(
                    self.umbrales, self.intervalo_ms, self.modo_pantalla, self.silenciado
                )
        else:
            self.simulador.intervalo_ms = ms
            self.intervalo_ms = ms
            estado = "APLICADO"
        self._registrar_evento("CONFIG", f"Intervalo de muestreo: {ms} ms", estado)
        self._actualizar_barra_estado()

    def _cambiar_pantalla(self, modo):
        if self.modo == "mqtt":
            enviado = self.mqtt.publicar_comando("pantalla", modo)
            estado = "ENVIADO" if enviado else "SIN CONEXIÓN"
        else:
            self.simulador.modo_pantalla = modo
            estado = "APLICADO"
        if self.modo == "local":
            self.modo_pantalla = modo
        elif estado != "ENVIADO":
            self.panel_control.actualizar_configuracion(
                self.umbrales, self.intervalo_ms, self.modo_pantalla, self.silenciado
            )
        self._registrar_evento("OLED", f"Solicitud de vista OLED: {modo}", estado)
        self._actualizar_barra_estado()

    def _alternar_silencio(self, silenciado):
        if self.modo == "mqtt":
            enviado = self.mqtt.publicar_comando("silencio", "1" if silenciado else "0")
            estado = "ENVIADO" if enviado else "SIN CONEXIÓN"
            if not enviado:
                messagebox.showwarning("Sin conexión", "El cambio de silencio no se envió a la ESP32.")
        else:
            self.simulador.silenciado = silenciado
            estado = "APLICADO"
        if self.modo == "local":
            self.silenciado = silenciado
        elif estado != "ENVIADO":
            self.panel_control.actualizar_configuracion(
                self.umbrales, self.intervalo_ms, self.modo_pantalla, self.silenciado
            )
        accion = "SILENCIADO" if silenciado else "HABILITADO"
        self._registrar_evento("ACTUADOR", f"Buzzer {accion}", estado)
        self._actualizar_barra_estado()

    def _alternar_pausa(self, pausado):
        self.pausado = pausado
        estado = "PAUSADA" if pausado else "ACTIVA"
        self._registrar_evento("INTERFAZ", f"Actualización visual {estado.lower()}", estado)

    def _simular_pico(self):
        if self.modo != "local":
            messagebox.showinfo(
                "Prueba local",
                "La función Simular Alerta solo está disponible en el simulador local. "
                "En modo MQTT, las alarmas se generan con las lecturas de la ESP32.",
            )
            return
        self.simulador.forzar_pico = True
        self._registrar_evento("PRUEBA", "Se solicitó una alerta en el simulador local", "TEST")

    def _limpiar_historial_menu(self):
        self.panel_historial.limpiar()
        self._registrar_evento("SISTEMA", "Historial limpiado desde menú superior", "OK")

    def _actualizar_barra_estado(self):
        modo = "MQTT" if self.modo == "mqtt" else "LOCAL"
        self.var_estado_barra.set(
            f"Modo: {modo} | Intervalo: {self.intervalo_ms} ms | OLED: {self.modo_pantalla} | "
            f"Umbrales: T={self.umbrales['temp']}°C, H={self.umbrales['hum']}%, A={self.umbrales['aire']}%"
        )

    def _registrar_evento(self, tipo, detalle, estado):
        hora = datetime.now().strftime("%H:%M:%S")
        self.panel_historial.registrar(hora, tipo, detalle, estado)

    def _cerrar_aplicacion(self):
        if self.id_after is not None:
            try:
                self.after_cancel(self.id_after)
            except Exception:
                pass
        self.mqtt.cerrar()
        self.destroy()
