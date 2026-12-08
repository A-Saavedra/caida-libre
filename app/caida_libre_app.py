import sys
import time
import csv
from datetime import datetime
from pathlib import Path
import numpy as np
import serial
import serial.tools.list_ports
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, TextBox
from scipy.optimize import curve_fit

# Valor teórico de gravedad en Cochabamba (~2570 m s.n.m., latitud -17.39°)
G_TEORICO_CBBA = 9.776

# Carpeta de exportación: datos/ en la raíz del repo, se ejecute desde donde se ejecute
CARPETA_DATOS = Path(__file__).resolve().parent.parent / "datos"


def detectar_puerto_esp32():
    puertos = list(serial.tools.list_ports.comports())
    for p in puertos:
        desc = (p.description or "").lower()
        if any(k in desc for k in ["cp210", "ch340", "usb", "uart", "esp32"]):
            return p.device
    return puertos[0].device if puertos else None


def modelo_ideal(t, g):
    return 0.5 * g * (t ** 2)


def modelo_con_histeresis(t, g, t0):
    return 0.5 * g * np.maximum(0.0, t - t0) ** 2


class ExperimentoCaidaLibre:
    def __init__(self):
        self.ser = None
        self.altura_actual = 0.20  # metros
        self.datos = []  # lista de tuplas: (altura_m, tiempo_s, dt_us)

        self.configurar_interfaz()
        self.conectar_serial()

    def conectar_serial(self):
        puerto = detectar_puerto_esp32()
        if not puerto:
            self.txt_estado.set_text("Estado: Sin ESP32 detectado (Modo Manual)")
            return
        try:
            self.ser = serial.Serial(puerto, 115200, timeout=0.05)
            time.sleep(1.5)
            self.ser.reset_input_buffer()
            self.txt_estado.set_text(f"Estado: Conectado en {puerto} | Imán ACTIVO")
        except Exception as e:
            self.txt_estado.set_text(f"Error Serial: {e}")

    def configurar_interfaz(self):
        plt.style.use("dark_background")
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(12, 5.8))
        plt.subplots_adjust(bottom=0.24, top=0.84, wspace=0.25)

        self.fig.suptitle(
            "Laboratorio de Caída Libre — Adquisición ESP32 + Python (UMSS)",
            fontsize=13, fontweight="bold", color="#38bdf8"
        )
        self.txt_estado = self.fig.text(0.05, 0.91, "Iniciando...", fontsize=10, color="#a3e635")
        self.txt_resultados = self.fig.text(
            0.50, 0.91, "Esperando mediciones (mínimo 3 alturas distintas)...",
            fontsize=10, fontweight="bold", color="#facc15"
        )

        # Gráfica 1: Tiempo vs Altura
        self.ax1.set_title("Tiempo de caída vs. Altura $t(h)$")
        self.ax1.set_xlabel("Altura $h$ [m]")
        self.ax1.set_ylabel("Tiempo $t$ [s]")
        self.ax1.grid(True, alpha=0.25)

        # Gráfica 2: Altura vs Tiempo + Ajuste Cuadrático
        self.ax2.set_title("Ajuste Cinemático $h(t) = \\frac{1}{2}g(t - t_0)^2$")
        self.ax2.set_xlabel("Tiempo $t$ [s]")
        self.ax2.set_ylabel("Altura $h$ [m]")
        self.ax2.grid(True, alpha=0.25)

        # Controles inferiores
        ax_box = plt.axes([0.16, 0.06, 0.10, 0.06])
        self.box_altura = TextBox(ax_box, "Altura h [m]: ", initial="0.20")
        self.box_altura.on_submit(self.actualizar_altura)

        ax_btn_drop = plt.axes([0.29, 0.06, 0.14, 0.06])
        self.btn_drop = Button(ax_btn_drop, "Soltar Esfera (D)", color="#0284c7", hovercolor="#0369a1")
        self.btn_drop.on_clicked(self.enviar_disparo)

        ax_btn_hold = plt.axes([0.45, 0.06, 0.14, 0.06])
        self.btn_hold = Button(ax_btn_hold, "Activar Imán (H)", color="#15803d", hovercolor="#166534")
        self.btn_hold.on_clicked(self.enviar_hold)

        ax_btn_clear = plt.axes([0.61, 0.06, 0.12, 0.06])
        self.btn_clear = Button(ax_btn_clear, "Limpiar", color="#b91c1c", hovercolor="#991b1b")
        self.btn_clear.on_clicked(self.limpiar_datos)

        ax_btn_save = plt.axes([0.75, 0.06, 0.16, 0.06])
        self.btn_save = Button(ax_btn_save, "Exportar CSV + PNG", color="#6d28d9", hovercolor="#5b21b6")
        self.btn_save.on_clicked(self.exportar_resultados)

        # Timer para lectura no bloqueante del puerto serial
        self.timer = self.fig.canvas.new_timer(interval=30)
        self.timer.add_callback(self.leer_serial)
        self.timer.start()

    def actualizar_altura(self, texto):
        try:
            val = float(texto.replace(",", "."))
            if val > 0:
                self.altura_actual = val
                self.txt_estado.set_text(f"Altura fijada en h = {self.altura_actual:.3f} m")
        except ValueError:
            self.txt_estado.set_text("Error: Ingrese un número válido en metros (ej. 0.40)")

    def enviar_disparo(self, _event):
        self.actualizar_altura(self.box_altura.text)
        if self.ser and self.ser.is_open:
            self.ser.write(b"D")
            self.txt_estado.set_text(f"Disparando desde h = {self.altura_actual:.3f} m...")
        else:
            self.txt_estado.set_text("ESP32 no conectado.")

    def enviar_hold(self, _event):
        if self.ser and self.ser.is_open:
            self.ser.write(b"H")
            self.txt_estado.set_text("Electroimán energizado (listo para colocar esfera).")

    def leer_serial(self):
        if not self.ser or not self.ser.is_open:
            return
        while self.ser.in_waiting > 0:
            try:
                linea = self.ser.readline().decode("utf-8", errors="ignore").strip()
                if linea.startswith("DATA,"):
                    partes = linea.split(",")
                    dt_us = int(partes[1])
                    dt_s = float(partes[2])
                    self.datos.append((self.altura_actual, dt_s, dt_us))
                    self.txt_estado.set_text(
                        f"Capturado: h = {self.altura_actual:.3f} m -> t = {dt_s:.5f} s ({dt_us} us)"
                    )
                    self.actualizar_graficas()
                elif linea.startswith("ERROR:TIMEOUT"):
                    self.txt_estado.set_text("Timeout: No se detectó impacto en el sensor piezoeléctrico.")
            except Exception:
                pass

    def actualizar_graficas(self):
        self.ax1.clear()
        self.ax2.clear()
        self.ax1.grid(True, alpha=0.25)
        self.ax2.grid(True, alpha=0.25)

        if not self.datos:
            self.fig.canvas.draw_idle()
            return

        h_arr = np.array([d[0] for d in self.datos])
        t_arr = np.array([d[1] for d in self.datos])

        # Gráfica 1: t vs h
        self.ax1.scatter(h_arr, t_arr, color="#facc15", s=55, zorder=3, label="Datos ESP32")
        self.ax1.set_title("Tiempo de caída vs. Altura $t(h)$")
        self.ax1.set_xlabel("Altura $h$ [m]")
        self.ax1.set_ylabel("Tiempo $t$ [s]")
        self.ax1.legend()

        # Gráfica 2: h vs t + Regresiones
        self.ax2.scatter(t_arr, h_arr, color="#facc15", s=55, zorder=3, label="Puntos experimentales")
        self.ax2.set_title("Ajuste Cuadrático $h(t)$")
        self.ax2.set_xlabel("Tiempo $t$ [s]")
        self.ax2.set_ylabel("Altura $h$ [m]")

        if len(self.datos) >= 2:
            t_grid = np.linspace(0, max(t_arr) * 1.08, 200)
            popt_id, _ = curve_fit(modelo_ideal, t_arr, h_arr, p0=[9.8])
            g_ideal = popt_id[0]
            self.ax2.plot(
                t_grid, modelo_ideal(t_grid, g_ideal), "--",
                color="#38bdf8", linewidth=1.8, label=f"Ideal: g = {g_ideal:.3f} m/s²"
            )

            if len(np.unique(h_arr)) >= 3:
                popt_hys, _ = curve_fit(
                    modelo_con_histeresis, t_arr, h_arr, p0=[9.8, 0.004], bounds=([5.0, 0.0], [15.0, 0.05])
                )
                g_hys, t0_hys = popt_hys
                err_rel = abs(g_hys - G_TEORICO_CBBA) / G_TEORICO_CBBA * 100
                self.ax2.plot(
                    t_grid, modelo_con_histeresis(t_grid, g_hys, t0_hys), "-",
                    color="#ef4444", linewidth=2.2,
                    label=f"Con histéresis: g = {g_hys:.3f} m/s² (t₀={t0_hys*1000:.1f} ms)"
                )
                self.txt_resultados.set_text(
                    f"g_exp = {g_hys:.3f} m/s² | g_CBBA = {G_TEORICO_CBBA} m/s² | Error = {err_rel:.2f}% | Retardo bobina = {t0_hys*1000:.2f} ms"
                )
            else:
                err_rel = abs(g_ideal - G_TEORICO_CBBA) / G_TEORICO_CBBA * 100
                self.txt_resultados.set_text(
                    f"g_exp (ideal) = {g_ideal:.3f} m/s² | Error vs CBBA = {err_rel:.2f}% (agrega ≥3 alturas para t₀)"
                )

        self.ax2.legend()
        self.fig.canvas.draw_idle()

    def limpiar_datos(self, _event):
        self.datos.clear()
        self.txt_resultados.set_text("Datos limpiados. Listo para nueva serie.")
        self.actualizar_graficas()

    def exportar_resultados(self, _event):
        if not self.datos:
            self.txt_estado.set_text("No hay datos para exportar.")
            return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        CARPETA_DATOS.mkdir(exist_ok=True)
        csv_name = CARPETA_DATOS / f"datos_caida_libre_{ts}.csv"
        png_name = CARPETA_DATOS / f"grafica_caida_libre_{ts}.png"

        with open(csv_name, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Ensayo", "Altura_m", "Tiempo_s", "Tiempo_us", "g_puntual_ms2"])
            for idx, (h, t, us) in enumerate(self.datos, start=1):
                g_puntual = (2 * h) / (t ** 2)
                writer.writerow([idx, f"{h:.4f}", f"{t:.6f}", us, f"{g_puntual:.4f}"])

        self.fig.savefig(png_name, dpi=300)
        self.txt_estado.set_text(f"Exportado en datos/: {csv_name.name} y {png_name.name}")


if __name__ == "__main__":
    app = ExperimentoCaidaLibre()
    plt.show()
