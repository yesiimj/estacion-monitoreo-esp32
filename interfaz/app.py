import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from simulador import SimuladorEstacion
from componentes import PanelSensores, PanelGraficas, PanelControl, PanelHistorial


class InterfazEstacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Estación de Monitoreo Ambiental - estacion01")
        self.geometry("980x660")
        self.minsize(880, 580)
        self.configure(bg="#f0f4f8")

        self.simulador = SimuladorEstacion()
        self.pausado = False
        self.alerta_previa = False
        self.id_after = None
        self.botones_menu = {}
        self.vista_actual = "monitoreo"

        self._configurar_estilos()
        self._crear_barra_menu()
        self._construir_interfaz()
        self._mostrar_vista("monitoreo")
        self._registrar_evento("SISTEMA", "Interfaz gráfica iniciada correctamente", "OK")
        self._ciclo_actualizacion()

    def _configurar_estilos(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e2e8f0", foreground="#1e293b")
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

        menu_acciones = tk.Menu(barra_menu, tearoff=0)
        menu_acciones.add_command(label="Simular Alerta", command=self._simular_pico)
        menu_acciones.add_command(label="Limpiar Historial", command=self._limpiar_historial_menu)
        menu_acciones.add_separator()
        menu_acciones.add_command(label="Salir", command=self.destroy)
        barra_menu.add_cascade(label="Acciones", menu=menu_acciones)

        menu_ayuda = tk.Menu(barra_menu, tearoff=0)
        menu_ayuda.add_command(
            label="Acerca del Proyecto",
            command=lambda: messagebox.showinfo(
                "Información del Proyecto",
                "Estación de Monitoreo Ambiental (estacion01)\n"
                "Sensores: DHT22, BMP180, MQ-2\n"
                "Actuadores: LED Verde, LED Rojo, Buzzer, OLED\n"
                "Modo: Simulación Local en Tiempo Real",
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
            text="ID: estacion01  |  Modo: Simulado  |  Tiempo activo: 0s",
            bg="#2b3674",
            fg="#c7d2fe",
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_info_sys.pack(side="right")

        self.banner_alerta = tk.Label(
            self,
            text="ESTADO DEL SISTEMA: OPERACIÓN NORMAL",
            bg="#10b981",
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
            btn.bind("<Enter>", lambda _e, b=btn, c=clave: b.config(bg="#5a67d8") if self.vista_actual != c else None)
            btn.bind("<Leave>", lambda _e, b=btn, c=clave: b.config(bg="#3b4cca") if self.vista_actual != c else None)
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

        self.var_estado_barra = tk.StringVar(value="Listo  |  Intervalo: 2000 ms  |  OLED: auto")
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
            if clave == vista:
                btn.config(bg="#ff6b6b", fg="white")
            else:
                btn.config(bg="#3b4cca", fg="white")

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

    def _ciclo_actualizacion(self):
        if not self.pausado:
            datos = self.simulador.generar_lectura()
            self.panel_sensores.actualizar_vista(datos, self.simulador.umbrales)
            self.panel_graficas.agregar_muestra(datos)

            self.lbl_info_sys.config(
                text=f"ID: estacion01  |  Modo: Simulado  |  Tiempo activo: {datos['uptime_s']}s"
            )

            if datos["alerta"]:
                self.banner_alerta.config(
                    text=f"¡ALERTA ACTIVA!  {datos['var_alerta']} = {datos['val_alerta']}  (Umbral: {datos['umb_alerta']})",
                    bg="#ef4444",
                )
                if not self.alerta_previa:
                    self._registrar_evento(
                        "ALARMA",
                        f"{datos['var_alerta']} superó umbral ({datos['val_alerta']} > {datos['umb_alerta']})",
                        "ALERTA",
                    )
            else:
                self.banner_alerta.config(text="ESTADO DEL SISTEMA: OPERACIÓN NORMAL", bg="#10b981")
                if self.alerta_previa:
                    self._registrar_evento("RECUPERACIÓN", "Variables dentro de rango seguro (histéresis OK)", "NORMAL")

            self.alerta_previa = datos["alerta"]

        self.id_after = self.after(self.simulador.intervalo_ms, self._ciclo_actualizacion)

    def _actualizar_umbrales(self, u_temp, u_hum, u_aire):
        self.simulador.umbrales = {"temp": u_temp, "hum": u_hum, "aire": u_aire}
        self.panel_sensores.actualizar_limites(self.simulador.umbrales)
        self._registrar_evento("CONFIG", f"Umbrales: T={u_temp}°C, H={u_hum}%, Aire={u_aire}%", "APLICADO")
        self._actualizar_barra_estado()

    def _cambiar_intervalo(self, ms):
        self.simulador.intervalo_ms = ms
        self._registrar_evento("CONFIG", f"Intervalo de muestreo ajustado a {ms} ms", "APLICADO")
        self._actualizar_barra_estado()

    def _cambiar_pantalla(self, modo):
        self.simulador.modo_pantalla = modo
        self._registrar_evento("OLED", f"Modo de pantalla remota cambiado a: {modo}", "ENVIADO")
        self._actualizar_barra_estado()

    def _alternar_silencio(self, silenciado):
        self.simulador.silenciado = silenciado
        estado = "SILENCIADO" if silenciado else "HABILITADO"
        self._registrar_evento("ACTUADOR", f"Buzzer {estado} por el usuario", estado)

    def _alternar_pausa(self, pausado):
        self.pausado = pausado
        estado = "PAUSADO" if pausado else "ACTIVO"
        self._registrar_evento("SISTEMA", f"Monitoreo {estado}", estado)

    def _simular_pico(self):
        self.simulador.forzar_pico = True
        self._registrar_evento("PRUEBA", "Simulación manual de sobrepaso de umbral solicitada", "TEST")

    def _limpiar_historial_menu(self):
        self.panel_historial.limpiar()
        self._registrar_evento("SISTEMA", "Historial limpiado desde menú superior", "OK")

    def _actualizar_barra_estado(self):
        self.var_estado_barra.set(
            f"Listo  |  Intervalo: {self.simulador.intervalo_ms} ms  |  OLED: {self.simulador.modo_pantalla}  |  "
            f"Umbrales: T={self.simulador.umbrales['temp']}°C, H={self.simulador.umbrales['hum']}%, A={self.simulador.umbrales['aire']}%"
        )

    def _registrar_evento(self, tipo, detalle, estado):
        hora = datetime.now().strftime("%H:%M:%S")
        self.panel_historial.registrar(hora, tipo, detalle, estado)
