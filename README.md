# Caída libre con ESP32, sensor piezoeléctrico y Python

Segundo proyecto de **Física General (II-2026)**, carrera de Ingeniería Informática, **Universidad Mayor de San Simón (UMSS)**. Contiene el informe en LaTeX, el firmware del ESP32, la aplicación de adquisición y ajuste en Python, los datos y la documentación del montaje.

> [!NOTE]
> **Estado:** borrador para la muestra de avances (9/12/2026). Lo que falta en el informe está marcado en rojo como `[PENDIENTE: …]`. Defensa: 14/12/2026.

---

## Estructura del repositorio

```
├── Caida_Libre.pdf                 # Informe compilado (borrador)
├── main.tex                        # Informe en LaTeX (circuito CircuiTikZ y diagramas de flujo en TikZ)
├── firmware/esp32_caida_libre/     # Firmware del ESP32 (Arduino IDE / PlatformIO)
├── app/                            # Aplicación en Python: adquisición serie, gráficas, ajuste y exportación
├── datos/                          # CSV de las mediciones finales
├── docs/                           # Lista de materiales y checklist de pruebas en el banco
├── figuras/                        # Circuito, fotos del montaje y gráficas
└── logos/                          # Escudo UMSS y logo FCyT
```

---

## Experimento

Un electroimán sostiene una esfera de acero a una altura $h$. El ESP32 corta la corriente, guarda el instante de liberación con `esp_timer_get_time()` (resolución de 1 µs) y detecta por interrupción el golpe de la esfera en una base con un disco piezoeléctrico. La aplicación en Python ajusta

$$h = \tfrac{1}{2}\, g\, t^2 \qquad\text{y}\qquad h = \tfrac{1}{2}\, g\, (t - t_0)^2,$$

donde $t_0$ es el retardo de desmagnetización del electroimán, y compara $g$ con el valor de referencia para Cochabamba, $g \approx 9.776\ \text{m/s}^2$.

Se basa en el experimento [*Queda Livre (Arduino/Python)*](https://youtu.be/DDd_eHQPop8) (IFSC-USP), que obtiene $g = 9.60\ \text{m/s}^2$. Respecto de ese montaje, este proyecto mejora tres cosas:

| | Referencia | Este proyecto |
|---|---|---|
| Medición del tiempo | `millis()` (±1 ms), bucle que bloquea el programa | `esp_timer_get_time()` (1 µs), interrupción y *timeout* |
| Repeticiones | 1 caída por altura | 5 caídas por altura (promedio y desviación) |
| Error sistemático | No se corrige | Se ajusta el retardo magnético $t_0$ |

### Circuito

![Circuito con TIP120](figuras/circuito-tip120.png)

- **Etapa de disparo:** GPIO 25 → 1 kΩ → base del **TIP120** (10 kΩ base-GND); electroimán en el colector con diodo **1N4007** en antiparalelo; fuente regulable con GND común.
- **Sensor:** piezo con 1 MΩ en paralelo, 1 kΩ en serie y **Zener de 3.3 V** → GPIO 34.

---

## Uso

### Firmware

1. Arduino IDE con el soporte de placas ESP32 → placa **ESP32 Dev Module**.
2. Abrir `firmware/esp32_caida_libre/esp32_caida_libre.ino` y cargarlo.
3. Monitor serie a 115200 baudios. Órdenes: `H` (energizar el imán), `D` (soltar y medir). Respuestas: `STATUS:…`, `DATA,<µs>,<s>`, `ERROR:TIMEOUT`.

### Aplicación

```bash
pip install -r app/requirements.txt
python app/caida_libre_app.py
```

En Linux, el usuario tiene que estar en el grupo `dialout` para abrir `/dev/ttyUSB0`.

### Informe

```bash
latexmk -pdf main.tex
```

Requiere `circuitikz`, `siunitx` y `listings`. También compila en Overleaf.

### Pruebas del montaje

[`docs/checklist-banco.md`](docs/checklist-banco.md): pasos para probar la electrónica, de los componentes sueltos a la primera caída. Materiales y cómo hacer el electroimán, la base y el soporte: [`docs/lista-materiales.md`](docs/lista-materiales.md).

---

## Integrantes

1. **Baltazar Rivas Bryan**
2. **Marquez Chambi Angel Eduardo**
3. **Morales Vega Álvaro**
4. **Saavedra Veliz Alex Cristian**

* **Docente:** M.Sc. José Luis Mamani C.
* **Materia:** Física General (grupo B)
* **Institución:** Universidad Mayor de San Simón (FCyT)
