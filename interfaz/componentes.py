import tkinter as tk
from tkinter import ttk, messagebox


class PanelSensores(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f0f4f8")
        self._construir_widgets()

    def _crear_tarjeta(self, parent, row, col, titulo, color_acento):
        marco_ext = tk.Frame(parent, bg=color_acento, padx=2, pady=2)
        marco_ext.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)

        tarjeta = tk.Frame(marco_ext, bg="#ffffff", padx=16, pady=14)
        tarjeta.pack(fill="both", expand=True)

        tk.Label(
            tarjeta, text=titulo, bg="#ffffff", fg="#475569", font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        return tarjeta

    def _construir_widgets(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        self.var_temp = tk.StringVar(value="-- °C")
        self.var_hum = tk.StringVar(value="-- %")
        self.var_pres = tk.StringVar(value="-- hPa")
        self.var_aire = tk.StringVar(value="-- %")

        self.var_lim_temp = tk.StringVar(value="Límite: 35.0 °C")
        self.var_lim_hum = tk.StringVar(value="Límite: 80.0 %")
        self.var_lim_aire = tk.StringVar(value="Límite: 60 % (Buena)")

        t1 = self._crear_tarjeta(self, 0, 0, "TEMPERATURA (DHT22)", "#ff6b6b")
        self.lbl_temp = tk.Label(t1, textvariable=self.var_temp, bg="#ffffff", fg="#1e293b", font=("Segoe UI", 22, "bold"))
        self.lbl_temp.pack(anchor="w", pady=(6, 2))
        tk.Label(t1, textvariable=self.var_lim_temp, bg="#ffffff", fg="#64748b", font=("Segoe UI", 10)).pack(anchor="w")

        t2 = self._crear_tarjeta(self, 0, 1, "HUMEDAD RELATIVA", "#38bdf8")
        self.lbl_hum = tk.Label(t2, textvariable=self.var_hum, bg="#ffffff", fg="#1e293b", font=("Segoe UI", 22, "bold"))
        self.lbl_hum.pack(anchor="w", pady=(6, 4))
        self.barra_hum = ttk.Progressbar(t2, orient="horizontal", length=200, mode="determinate", maximum=100)
        self.barra_hum.pack(fill="x", pady=(0, 4))
        tk.Label(t2, textvariable=self.var_lim_hum, bg="#ffffff", fg="#64748b", font=("Segoe UI", 10)).pack(anchor="w")

        t3 = self._crear_tarjeta(self, 1, 0, "PRESIÓN BAROMÉTRICA (BMP180)", "#a78bfa")
        tk.Label(t3, textvariable=self.var_pres, bg="#ffffff", fg="#1e293b", font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(6, 2))
        tk.Label(t3, text="Referencia estándar: 1013.2 hPa", bg="#ffffff", fg="#64748b", font=("Segoe UI", 10)).pack(anchor="w")

        t4 = self._crear_tarjeta(self, 1, 1, "CALIDAD DEL AIRE (POTENCIÓMETRO)", "#34d399")
        self.lbl_aire = tk.Label(t4, textvariable=self.var_aire, bg="#ffffff", fg="#1e293b", font=("Segoe UI", 22, "bold"))
        self.lbl_aire.pack(anchor="w", pady=(6, 4))
        self.barra_aire = ttk.Progressbar(t4, orient="horizontal", length=200, mode="determinate", maximum=100)
        self.barra_aire.pack(fill="x", pady=(0, 4))
        tk.Label(t4, textvariable=self.var_lim_aire, bg="#ffffff", fg="#64748b", font=("Segoe UI", 10)).pack(anchor="w")

        tarjeta_act = tk.Frame(self, bg="#ffffff", padx=16, pady=12)
        tarjeta_act.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=8)

        tk.Label(
            tarjeta_act, text="ESTADO DE ACTUADORES FÍSICOS:", bg="#ffffff", fg="#475569", font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=(0, 15))

        self.lbl_led_verde = tk.Label(
            tarjeta_act, text="  LED VERDE: ENCENDIDO  ", bg="#10b981", fg="white", font=("Segoe UI", 10, "bold"), pady=6
        )
        self.lbl_led_verde.pack(side="left", padx=6)

        self.lbl_led_rojo = tk.Label(
            tarjeta_act, text="  LED ROJO: APAGADO  ", bg="#e2e8f0", fg="#64748b", font=("Segoe UI", 10, "bold"), pady=6
        )
        self.lbl_led_rojo.pack(side="left", padx=6)

        self.lbl_buzzer = tk.Label(
            tarjeta_act, text="  BUZZER: EN SILENCIO  ", bg="#e2e8f0", fg="#64748b", font=("Segoe UI", 10, "bold"), pady=6
        )
        self.lbl_buzzer.pack(side="left", padx=6)

    def actualizar_limites(self, umbrales):
        self.var_lim_temp.set(f"Límite configurado: {umbrales['temp']:.1f} °C")
        self.var_lim_hum.set(f"Límite configurado: {umbrales['hum']:.1f} %")
        self.var_lim_aire.set(f"Límite configurado: {umbrales['aire']} %")

    def actualizar_vista(self, datos, umbrales):
        self.var_temp.set(f"{datos['temp']:.1f} °C")
        self.var_hum.set(f"{datos['hum']:.1f} %")
        self.var_pres.set(f"{datos['pres']:.1f} hPa")
        self.var_aire.set(f"{datos['aire']} %  ({datos['categoria']})")

        self.var_lim_temp.set(f"Límite configurado: {umbrales['temp']:.1f} °C")
        self.var_lim_hum.set(f"Límite configurado: {umbrales['hum']:.1f} %")
        self.var_lim_aire.set(f"Límite configurado: {umbrales['aire']} %")

        self.barra_hum["value"] = datos["hum"]
        self.barra_aire["value"] = datos["aire"]

        self.lbl_temp.config(fg="#ef4444" if datos["temp"] > umbrales["temp"] else "#1e293b")
        self.lbl_hum.config(fg="#ef4444" if datos["hum"] > umbrales["hum"] else "#1e293b")
        self.lbl_aire.config(fg="#ef4444" if datos["aire"] > umbrales["aire"] else "#1e293b")

        if datos["led_verde"]:
            self.lbl_led_verde.config(text="  LED VERDE: ENCENDIDO  ", bg="#10b981", fg="white")
            self.lbl_led_rojo.config(text="  LED ROJO: APAGADO  ", bg="#e2e8f0", fg="#64748b")
        else:
            self.lbl_led_verde.config(text="  LED VERDE: APAGADO  ", bg="#e2e8f0", fg="#64748b")
            self.lbl_led_rojo.config(text="  LED ROJO: ALERTA  ", bg="#ef4444", fg="white")

        if datos["buzzer_activo"]:
            self.lbl_buzzer.config(text="  BUZZER: SONANDO  ", bg="#f59e0b", fg="white")
        else:
            self.lbl_buzzer.config(text="  BUZZER: EN SILENCIO  ", bg="#e2e8f0", fg="#64748b")


class PanelGraficas(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f0f4f8")
        self.max_puntos = 25
        self.hist_temp = []
        self.hist_hum = []
        self.hist_aire = []
        self._construir_widgets()

    def _construir_widgets(self):
        tarjeta = tk.Frame(self, bg="#ffffff", padx=16, pady=14)
        tarjeta.pack(fill="both", expand=True, padx=8, pady=8)

        cabecera = tk.Frame(tarjeta, bg="#ffffff")
        cabecera.pack(fill="x", pady=(0, 8))

        tk.Label(
            cabecera,
            text="TENDENCIA EN TIEMPO REAL DE SENSORES",
            bg="#ffffff",
            fg="#1e293b",
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        leyenda = tk.Frame(cabecera, bg="#ffffff")
        leyenda.pack(side="right")

        tk.Label(leyenda, text="● Temperatura (°C)", bg="#ffffff", fg="#ef4444", font=("Segoe UI", 10, "bold")).pack(side="left", padx=8)
        tk.Label(leyenda, text="● Humedad (%)", bg="#ffffff", fg="#0284c7", font=("Segoe UI", 10, "bold")).pack(side="left", padx=8)
        tk.Label(leyenda, text="● Calidad Aire (%)", bg="#ffffff", fg="#10b981", font=("Segoe UI", 10, "bold")).pack(side="left", padx=8)

        self.canvas = tk.Canvas(tarjeta, bg="#f8fafc", highlightthickness=1, highlightbackground="#cbd5e1", height=260)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._redibujar())

    def agregar_muestra(self, datos):
        self.hist_temp.append(datos["temp"])
        self.hist_hum.append(datos["hum"])
        self.hist_aire.append(datos["aire"])

        if len(self.hist_temp) > self.max_puntos:
            self.hist_temp.pop(0)
            self.hist_hum.pop(0)
            self.hist_aire.pop(0)

        self._redibujar()

    def _redibujar(self):
        self.canvas.delete("all")
        ancho = self.canvas.winfo_width()
        alto = self.canvas.winfo_height()

        if ancho < 100 or alto < 100:
            return

        margen_izq = 45
        margen_der = 20
        margen_sup = 20
        margen_inf = 30

        area_w = ancho - margen_izq - margen_der
        area_h = alto - margen_sup - margen_inf

        for valor in (0, 25, 50, 75, 100):
            y = margen_sup + area_h - (valor / 100.0) * area_h
            self.canvas.create_line(margen_izq, y, ancho - margen_der, y, fill="#e2e8f0", dash=(4, 4))
            self.canvas.create_text(margen_izq - 10, y, text=str(valor), fill="#64748b", font=("Segoe UI", 9), anchor="e")

        self.canvas.create_line(margen_izq, margen_sup, margen_izq, alto - margen_inf, fill="#94a3b8", width=2)
        self.canvas.create_line(margen_izq, alto - margen_inf, ancho - margen_der, alto - margen_inf, fill="#94a3b8", width=2)

        self._dibujar_serie(self.hist_temp, "#ef4444", margen_izq, margen_sup, area_w, area_h)
        self._dibujar_serie(self.hist_hum, "#0284c7", margen_izq, margen_sup, area_w, area_h)
        self._dibujar_serie(self.hist_aire, "#10b981", margen_izq, margen_sup, area_w, area_h)

    def _dibujar_serie(self, serie, color, x0, y0, area_w, area_h):
        if not serie:
            return

        paso_x = area_w / max(1, self.max_puntos - 1)
        puntos = []

        for i, val in enumerate(serie):
            val_acotado = max(0.0, min(100.0, float(val)))
            px = x0 + i * paso_x
            py = y0 + area_h - (val_acotado / 100.0) * area_h
            puntos.append((px, py))

        if len(puntos) >= 2:
            coordenadas = [coord for punto in puntos for coord in punto]
            self.canvas.create_line(*coordenadas, fill=color, width=3, smooth=True)

        for idx, (px, py) in enumerate(puntos):
            radio = 5 if idx == len(puntos) - 1 else 3
            self.canvas.create_oval(px - radio, py - radio, px + radio, py + radio, fill=color, outline="#ffffff", width=1.5)


class PanelControl(tk.Frame):
    def __init__(self, parent, callbacks):
        super().__init__(parent, bg="#f0f4f8")
        self.callbacks = callbacks
        self.silenciado = False
        self.pausado = False
        self._construir_widgets()

    def _construir_widgets(self):
        tarjeta = tk.Frame(self, bg="#ffffff", padx=20, pady=18)
        tarjeta.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(
            tarjeta, text="AJUSTE DE UMBRALES Y CONTROLES", bg="#ffffff", fg="#1e293b", font=("Segoe UI", 12, "bold")
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 14))

        tk.Label(tarjeta, text="Umbral Temperatura (°C):", bg="#ffffff", fg="#334155", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w", pady=6)
        self.entry_temp = ttk.Entry(tarjeta, width=10, font=("Segoe UI", 11))
        self.entry_temp.insert(0, "35.0")
        self.entry_temp.grid(row=1, column=1, padx=10, pady=6)

        tk.Label(tarjeta, text="Umbral Humedad (%):", bg="#ffffff", fg="#334155", font=("Segoe UI", 11)).grid(row=2, column=0, sticky="w", pady=6)
        self.entry_hum = ttk.Entry(tarjeta, width=10, font=("Segoe UI", 11))
        self.entry_hum.insert(0, "80.0")
        self.entry_hum.grid(row=2, column=1, padx=10, pady=6)

        tk.Label(tarjeta, text="Umbral Aire (%):", bg="#ffffff", fg="#334155", font=("Segoe UI", 11)).grid(row=3, column=0, sticky="w", pady=6)
        self.entry_aire = ttk.Entry(tarjeta, width=10, font=("Segoe UI", 11))
        self.entry_aire.insert(0, "60")
        self.entry_aire.grid(row=3, column=1, padx=10, pady=6)

        for campo in (self.entry_temp, self.entry_hum, self.entry_aire):
            campo.bind("<Return>", lambda _event: self._validar_y_aplicar())

        self.btn_aplicar = tk.Button(
            tarjeta,
            text="Aplicar Nuevos Umbrales",
            bg="#3b4cca",
            fg="white",
            activebackground="#2a3899",
            activeforeground="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
            command=self._validar_y_aplicar,
        )
        self.btn_aplicar.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 4))

        tk.Label(tarjeta, text="Velocidad de Muestreo:", bg="#ffffff", fg="#334155", font=("Segoe UI", 11)).grid(row=1, column=2, sticky="w", padx=(25, 8))
        self.combo_intervalo = ttk.Combobox(
            tarjeta, values=["2000 ms", "3000 ms", "5000 ms", "10000 ms"], state="readonly", width=14, font=("Segoe UI", 11)
        )
        self.combo_intervalo.current(0)
        self.combo_intervalo.grid(row=1, column=3, padx=4)
        self.combo_intervalo.bind("<<ComboboxSelected>>", self._evento_intervalo)

        tk.Label(tarjeta, text="Vista Pantalla OLED:", bg="#ffffff", fg="#334155", font=("Segoe UI", 11)).grid(row=2, column=2, sticky="w", padx=(25, 8))
        self.combo_pantalla = ttk.Combobox(
            tarjeta,
            values=["auto", "0 - Temp/Hum", "1 - Presión", "2 - Calidad Aire", "3 - Estado Red"],
            state="readonly",
            width=14,
            font=("Segoe UI", 11),
        )
        self.combo_pantalla.current(0)
        self.combo_pantalla.grid(row=2, column=3, padx=4)
        self.combo_pantalla.bind("<<ComboboxSelected>>", self._evento_pantalla)

        self.btn_silencio = tk.Button(
            tarjeta,
            text="Silenciar Buzzer",
            bg="#64748b",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=7,
            cursor="hand2",
            command=self._alternar_silencio,
        )
        self.btn_silencio.grid(row=3, column=2, columnspan=2, sticky="ew", padx=(25, 4), pady=6)

        frame_acciones = tk.Frame(tarjeta, bg="#ffffff")
        frame_acciones.grid(row=4, column=2, columnspan=2, sticky="ew", padx=(25, 4), pady=(12, 4))

        self.btn_pausa = tk.Button(
            frame_acciones,
            text="Pausar panel",
            bg="#0284c7",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self._alternar_pausa,
        )
        self.btn_pausa.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.btn_simular_pico = tk.Button(
            frame_acciones,
            text="Simular Alerta",
            bg="#f59e0b",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=8,
            cursor="hand2",
            command=self.callbacks["simular_pico"],
        )
        self.btn_simular_pico.pack(side="left", expand=True, fill="x", padx=(5, 0))

    def establecer_modo_mqtt(self, activo):
        """Evita ejecutar una alerta artificial cuando se monitorea la ESP32 real."""
        self.btn_simular_pico.config(state="disabled" if activo else "normal")
        self.btn_simular_pico.config(
            text="Alerta solo local" if activo else "Simular Alerta"
        )

    def actualizar_configuracion(self, umbrales, intervalo_ms, modo_pantalla, silenciado):
        """Refleja en los controles la configuración informada por la ESP32."""
        for entrada, valor in (
            (self.entry_temp, umbrales["temp"]),
            (self.entry_hum, umbrales["hum"]),
            (self.entry_aire, umbrales["aire"]),
        ):
            entrada.delete(0, tk.END)
            entrada.insert(0, str(valor))

        opciones_intervalo = ["2000 ms", "3000 ms", "5000 ms", "10000 ms"]
        texto_intervalo = f"{int(intervalo_ms)} ms"
        if texto_intervalo in opciones_intervalo:
            self.combo_intervalo.set(texto_intervalo)

        paginas = {
            "auto": "auto",
            "0": "0 - Temp/Hum",
            "1": "1 - Presión",
            "2": "2 - Calidad Aire",
            "3": "3 - Estado Red",
        }
        self.combo_pantalla.set(paginas.get(str(modo_pantalla), "auto"))
        self.silenciado = bool(silenciado)
        self.btn_silencio.config(
            text="Activar Buzzer" if self.silenciado else "Silenciar Buzzer",
            bg="#10b981" if self.silenciado else "#64748b",
        )

    def _validar_y_aplicar(self):
        try:
            u_temp = float(self.entry_temp.get())
            u_hum = float(self.entry_hum.get())
            u_aire = int(float(self.entry_aire.get()))

            if not (0 <= u_temp <= 80):
                raise ValueError("La temperatura umbral debe estar entre 0 °C y 80 °C.")
            if not (10 <= u_hum <= 100):
                raise ValueError("La humedad umbral debe estar entre 10 % y 100 %.")
            if not (5 <= u_aire <= 100):
                raise ValueError("El umbral de aire debe estar entre 5 % y 100 %.")

            self.callbacks["actualizar_umbrales"](u_temp, u_hum, u_aire)
        except ValueError as err:
            messagebox.showerror("Error de Validación", f"Dato inválido:\n{err}")

    def _evento_intervalo(self, _event):
        seleccion = self.combo_intervalo.get()
        ms = int(seleccion.split()[0])
        self.callbacks["cambiar_intervalo"](ms)

    def _evento_pantalla(self, _event):
        seleccion = self.combo_pantalla.get()
        modo = "auto" if seleccion == "auto" else seleccion[0]
        self.callbacks["cambiar_pantalla"](modo)

    def _alternar_silencio(self):
        self.silenciado = not self.silenciado
        self.btn_silencio.config(
            text="Activar Buzzer" if self.silenciado else "Silenciar Buzzer",
            bg="#10b981" if self.silenciado else "#64748b",
        )
        self.callbacks["alternar_silencio"](self.silenciado)

    def _alternar_pausa(self):
        self.pausado = not self.pausado
        self.btn_pausa.config(
            text="Reanudar panel" if self.pausado else "Pausar panel",
            bg="#10b981" if self.pausado else "#0284c7",
        )
        self.callbacks["alternar_pausa"](self.pausado)


class PanelHistorial(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f0f4f8")
        self._construir_widgets()

    def _construir_widgets(self):
        tarjeta = tk.Frame(self, bg="#ffffff", padx=16, pady=14)
        tarjeta.pack(fill="both", expand=True, padx=8, pady=8)

        tk.Label(
            tarjeta,
            text="REGISTRO DE EVENTOS Y ALERTAS (DOBLE CLIC PARA DETALLE)",
            bg="#ffffff",
            fg="#1e293b",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        columnas = ("hora", "tipo", "detalle", "estado")
        self.tabla = ttk.Treeview(tarjeta, columns=columnas, show="headings", height=10)

        self.tabla.heading("hora", text="Hora")
        self.tabla.heading("tipo", text="Categoría")
        self.tabla.heading("detalle", text="Descripción del Evento")
        self.tabla.heading("estado", text="Estado")

        self.tabla.column("hora", width=95, anchor="center")
        self.tabla.column("tipo", width=125, anchor="center")
        self.tabla.column("detalle", width=360, anchor="w")
        self.tabla.column("estado", width=110, anchor="center")

        scroll = ttk.Scrollbar(tarjeta, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)

        self.tabla.grid(row=1, column=0, sticky="nsew")
        scroll.grid(row=1, column=1, sticky="ns")

        self.tabla.bind("<Double-1>", self._mostrar_detalle)

        btn_limpiar = tk.Button(
            tarjeta,
            text="Limpiar Historial",
            bg="#ef4444",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.limpiar,
        )
        btn_limpiar.grid(row=2, column=0, sticky="e", pady=(10, 0))

        tarjeta.columnconfigure(0, weight=1)
        tarjeta.rowconfigure(1, weight=1)

    def registrar(self, hora, tipo, detalle, estado):
        self.tabla.insert("", 0, values=(hora, tipo, detalle, estado))

    def limpiar(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

    def _mostrar_detalle(self, _event):
        seleccion = self.tabla.selection()
        if seleccion:
            valores = self.tabla.item(seleccion[0], "values")
            messagebox.showinfo(
                "Detalle del Evento",
                f"Hora: {valores[0]}\nCategoría: {valores[1]}\nDetalle: {valores[2]}\nEstado: {valores[3]}",
            )
