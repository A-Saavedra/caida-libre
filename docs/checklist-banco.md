# Checklist de banco: electrónica y firmware (caída libre)

Pasos para dejar probada la electrónica **antes** de tener el electroimán y la esfera. Al 6/12 solo está el soporte, así que el orden es: componentes → ESP32 solo → etapa del TIP120 con una carga de prueba → piezo → electroimán → primera caída. Cada paso trae lo que tiene que pasar; si algo no da, **no pases al siguiente**.

Circuito de referencia: figura del informe (`main.tex`) y [`figuras/circuito-tip120.png`](../figuras/circuito-tip120.png). Firmware: [`firmware/esp32_caida_libre/`](../firmware/esp32_caida_libre/). App: [`app/`](../app/).

## 0. Preparación (10 min)

- [ ] **Fuente apagada** mientras armas. La primera vez enciéndela con el **límite de corriente bajo** (0.3 A).
- [ ] **GND común:** la tierra de la fuente y la del ESP32 tienen que estar unidas en el protoboard.
- [ ] **Patas del TIP120:** mirándolo de frente (lado con letras, aleta atrás) son **B – C – E** de izquierda a derecha.
- [ ] **Diodos:** la franja es el **cátodo**. El del 1N4007 va hacia **+V**; el del Zener, hacia la línea del **GPIO 34**.

## 1. Medir los componentes con el multímetro

| Qué | Modo del multímetro | Valor esperado |
|---|---|---|
| Resistencias | Ω | 1 kΩ, 10 kΩ y 1 MΩ (±5 %) |
| 1N4007, ánodo → cátodo | diodo | 0.5–0.7 V; al revés: `OL` |
| Zener, ánodo → cátodo | diodo | ~0.7 V; al revés: `OL` (el multímetro no llega a 3.3 V) |
| Zener: rotulado | lupa | Tiene que decir **3V3** o **BZX55C3V3** (plan. § 2.2) |
| TIP120, B → E | diodo | 1.0–1.4 V (son dos uniones en serie); puede marcar `OL` en multímetros baratos |
| TIP120, B → C | diodo | 0.5–0.7 V |

- [ ] Componentes verificados

## 2. ESP32 solo (sin circuito externo)

1. Arduino IDE → placa **ESP32 Dev Module**, cargar `firmware/esp32_caida_libre/esp32_caida_libre.ino`.
2. Monitor serie a **115200** baudios.

- [ ] Al arrancar aparece `STATUS:HOLDING` y el LED azul (GPIO 2) se enciende.
- [ ] Al enviar `D`: `STATUS:DROPPING` y el LED se apaga.
- [ ] A los 2.5 s: `ERROR:TIMEOUT`, y vuelve a `STATUS:HOLDING`.

> [!WARNING]
> **Antes del paso 3, pon la resistencia de 1 MΩ del GPIO 34 a GND**
> El GPIO 34 no tiene resistencias internas. Si queda al aire, capta ruido y puede «detectar impactos» que no existen.

## 3. Simular el impacto (sin piezo)

Con la resistencia de 1 MΩ del GPIO 34 a GND ya puesta:

- [ ] Enviar `D` y, antes de 2.5 s, tocar el GPIO 34 con un cable que venga de **3.3 V** (nunca de 5 V). Tiene que aparecer `DATA,<µs>,<s>`, con tu tiempo de reacción (~0.2–0.5 s).
- [ ] Repetir sin tocar nada: tiene que salir `ERROR:TIMEOUT`, **no** un `DATA`.

## 4. App de Python sin hardware y con el ESP32

```bash
pip install pyserial numpy scipy matplotlib
sudo usermod -aG dialout $USER   # Fedora: permiso para /dev/ttyUSB0 (cerrar sesión y volver a entrar)
pip install -r app/requirements.txt   # alternativa a la línea de arriba
python app/caida_libre_app.py
```

- [ ] Sin el ESP32: la ventana abre y dice «Sin ESP32 detectado».
- [ ] Con el ESP32: dice «Conectado en /dev/ttyUSB0». Con el botón *Soltar esfera* y el toque del paso 3 aparece un punto en las gráficas.
- [ ] Tres «caídas» simuladas con alturas distintas (0.2, 0.4, 0.6) → aparece el ajuste corregido. Los valores no tienen sentido físico; solo sirve para probar el flujo y exportar un CSV y un PNG de prueba.

## 5. Etapa del TIP120 con una carga de prueba (sin electroimán)

En lugar del electroimán, entre **+V** y el **colector**: un LED con una resistencia de 330 Ω en serie (o una de 1 kΩ si no tienes LED). Fuente a **5 V**.

- [ ] Con `H`: la carga enciende. Con `D`: se apaga.
- [ ] Mide con el multímetro, con el imán «encendido» (`H`):
  - GPIO 25 → GND: **~3.3 V**
  - base → GND: **~1.2–1.4 V**
  - colector → emisor: **~0.7–1 V** (saturado; con el electroimán subirá a 1–2 V)
- [ ] Con `D`: colector → emisor ≈ +V (transistor cortado).

## 6. Piezo en el circuito

Soldar los cables al piezo y armar la etapa (b): 1 MΩ en paralelo con el piezo, 1 kΩ en serie y Zener a GND.

- [ ] Enviar `D` y dar un **golpecito con el dedo o con un lápiz** sobre el piezo (o sobre la placa si ya está pegado). Tiene que salir `DATA`.
- [ ] Enviar `D` sin tocar nada → `ERROR:TIMEOUT`.

## 7. Electroimán (cuando esté)

- [ ] **Casero:** resistencia de la bobina entre **3.2 y 4.5 Ω** (*Lista de materiales* § 2.2). **Comercial:** anotar el voltaje nominal de la etiqueta.
- [ ] Revisar **otra vez la orientación del 1N4007** (franja hacia +V). Si está al revés, cortocircuita la fuente al encender.
- [ ] Fuente: **5–6 V, límite de 1.5 A** para el casero; el voltaje nominal para el comercial.
  - Corriente esperada en el casero: $I \approx (5 - 1)\,\text{V} / 3.7\,\Omega \approx 1.1\,\text{A}$.
- [ ] Con `H`: sostiene la esfera. Con `D`: la suelta **al instante**. Si se queda pegada, pon una capa de cinta en la cara del perno o baja el voltaje (plan. § 4, «Holgura»).
- [ ] A los 30 s con el imán encendido, toca el TIP120 y la bobina. Si queman, ponle disipador al TIP120 y no dejes el imán encendido entre series.

> [!WARNING]
> **Calentamiento: el firmware deja el imán siempre encendido**
> `setup()` llama a `activarElectroiman()`, y cada medición vuelve a energizarlo a los 0.8 s. Con la bobina casera son ~4–5 W disipados en la bobina mientras está conectada. **Apaga la fuente entre series** o desconecta la bobina. Si molesta, se puede cambiar el firmware para que arranque con el imán apagado (decídelo tú; el firmware del repo no está modificado).

## 8. Disparo falso al soltar (ruido de la bobina)

Al cortar la bobina hay un pico eléctrico y una vibración mecánica que pueden llegar al piezo.

- [ ] Con el electroimán conectado y **sin esfera**, enviar `D` varias veces: tiene que salir siempre `ERROR:TIMEOUT`.
- [ ] Si sale `DATA` con menos de ~50 ms, es un disparo falso:
  - separa los cables del piezo de los de la bobina y trénzalos
  - apoya la base del piezo sobre goma, lejos del soporte del imán
  - si sigue: en la ISR, ignorar impactos antes de **30 ms** desde la liberación. La caída más corta (0.10 m) dura ~143 ms, así que no se pierde ninguna medición real. Es un cambio de una línea; pídemelo si hace falta.

## 9. Primera caída real

Valores esperados con $g = 9.776\ \text{m/s}^2$ (plan. § 5), **más** el retardo $t_0$ de unos ms:

| $h$ [m] | 0.10 | 0.20 | 0.40 | 0.60 |
|---|---|---|---|---|
| $t$ esperado [s] | 0.143 | 0.202 | 0.286 | 0.350 |

- [ ] Desde 0.20 m: 3 caídas entre ~0.205 y 0.220 s, con dispersión de pocos ms.
- [ ] Desde 0.40 m: ~0.29 s.
- [ ] Si los tiempos son más **cortos** que lo esperado: disparo falso (paso 8). Si son mucho más **largos** (>20 ms extra): el imán suelta tarde (bajar el voltaje o poner cinta).

**Con esto ya hay algo que mostrar el miércoles 9:** el electroimán suelta la esfera, el ESP32 mide Δt y la app lo grafica.

## Plan mínimo para la muestra (si el electroimán no está listo)

Si el martes en la noche el electroimán todavía no funciona, se muestra lo que sí está probado:

1. El circuito en el protoboard, con el **LED como carga** en lugar de la bobina (paso 5): `H` lo enciende y `D` lo apaga.
2. **Golpe en el piezo → `DATA` en la app** (paso 6), con la gráfica actualizándose.
3. El **borrador del informe** impreso (`Caida_Libre.pdf`).
4. El plan para el electroimán: perno, alambre y número de vueltas (*Lista de materiales* § 2.2).
