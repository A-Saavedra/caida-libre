# Guía de montaje y pruebas

Cómo replicar el experimento: materiales, construcción del electroimán, la base y el soporte, armado del circuito y pruebas paso a paso, de los componentes sueltos a la primera caída.

Circuito de referencia: figura del informe y [`Informe-Latex/figuras/circuito-tip120.png`](../Informe-Latex/figuras/circuito-tip120.png).

---

## 1. Materiales

### Electrónica

| Componente | Cant. | Uso |
|---|---|---|
| ESP32 DevKit + cable USB **de datos** | 1 | Controla el electroimán y mide el tiempo de caída |
| Transistor Darlington **TIP120** | 1 | Enciende y apaga el electroimán desde el GPIO 25 |
| Diodo **1N4007** | 1 | Protección contra el pico de voltaje al apagar la bobina (*flyback*) |
| Diodo **Zener 3.3 V** (p. ej. BZX55C3V3) | 1 | Protege la entrada GPIO 34 del pulso del piezo |
| Resistencias de 1 kΩ (×2), 10 kΩ y 1 MΩ | 4 | Base del TIP120, *pull-down* de la base, serie y descarga del piezo |
| Disco piezoeléctrico de 20 mm, con cables | 1 | Sensor de impacto |
| Fuente de alimentación regulable (5–12 V, ≥ 1.5 A) | 1 | Alimenta el electroimán |
| Protoboard, cables y conectores DC con bornera | — | Armado del circuito |

### Parte mecánica

| Ítem | Opción comercial | Opción casera |
|---|---|---|
| **Soporte** | Soporte universal de laboratorio (varilla ≥ 70 cm + nuez + pinza) | Listón o tubo de ≥ 70 cm, base pesada, abrazadera (§ 2.1) |
| **Electroimán** | Electroimán de laboratorio de 2 cables (bobina simple, sin placa electrónica) | Perno de hierro + alambre esmaltado (§ 2.2) |
| **Esfera** | Esfera de acero de kit de laboratorio | 2 bolillas de rodamiento de 16–22 mm (§ 2.3) |
| **Base con piezo** | Placa receptora con sensor | Placa de acrílico o MDF + piezo + patas de goma (§ 2.4) |

### Herramientas

Cautín y estaño, multímetro, cinta métrica, plomada (hilo + tuerca), silicona caliente, cinta aislante, cinta doble faz, lija.

---

## 2. Construcción

### 2.1 Soporte (versión casera)

1. Usar un listón de madera, un tubo de PVC o una varilla de 70–100 cm.
2. Fijarlo **vertical** a una base pesada (tabla de ~30 × 30 cm con escuadras, o un trípode).
3. Hacer un **brazo horizontal** que sostenga el electroimán a unos 10 cm de la varilla y que pueda **subir y bajar** con una abrazadera o una prensa pequeña.
4. Pegar una **cinta métrica** a lo largo de la varilla.
5. Comprobar la verticalidad con la plomada: la esfera tiene que caer sobre el centro de la base.

### 2.2 Electroimán (versión casera)

1. Perno hexagonal de **3/8" a 1/2"**, de 2" a 2.5" de largo, **grado 2** (hierro común), con tuerca y 2 arandelas anchas. **No sirven** los pernos inoxidables (no se imantan) ni los de alta dureza (no sueltan bien la esfera).
2. Poner las 2 arandelas en el perno, **separadas unos 3 cm**, y cubrir ese tramo con cinta aislante.
3. Enrollar **alambre de cobre esmaltado 25 AWG** entre las arandelas, apretado y ordenado, capa sobre capa: **550–650 vueltas** (~35 m). Dejar ~20 cm libres en cada punta.
4. **Lijar el esmalte** de ~1.5 cm en ambas puntas.
5. Dejar la **cabeza del perno plana y lisa** hacia abajo: ahí se pega la esfera.
6. Medir la resistencia de la bobina con el multímetro: **3.2 a 4.5 Ω**.

### 2.3 Esfera

- Bolillas sueltas de rodamiento de **16–22 mm** (5/8"–7/8"), en tiendas de rodamientos. Conviene tener 2.
- **Antes de comprarlas, acercarles un imán:** tienen que pegarse con fuerza (acero, no inoxidable).
- Con un electroimán casero, la de **16 mm** es mejor: pesa menos, se sostiene con menos corriente y se suelta antes.

### 2.4 Base con piezo

1. Placa rígida delgada de **10 × 10 cm** (acrílico o MDF de 3 mm).
2. **Pegar el piezo debajo de la placa**, por el lado de latón, en el centro, con silicona caliente o cinta doble faz. La esfera golpea la placa, no el disco, y así este no se rompe.
3. Poner **4 patas de goma o espuma** en las esquinas, para que la vibración del soporte no provoque disparos falsos.
4. Asegurar con silicona los cables del piezo: las soldaduras son frágiles.

---

## 3. Pruebas del circuito, paso a paso

Si un paso no da el resultado esperado, **no pases al siguiente**.

### 3.0 Preparación

- **Fuente apagada** mientras armas. La primera vez, enciéndela con el **límite de corriente bajo** (0.3 A).
- **GND común:** la tierra de la fuente y la del ESP32 tienen que estar unidas.
- **Patas del TIP120:** mirándolo de frente (lado con letras, aleta atrás), de izquierda a derecha: **B – C – E**.
- **Diodos:** la franja es el **cátodo**. La del 1N4007 va hacia **+V**; la del Zener, hacia la línea del **GPIO 34**.

### 3.1 Componentes con el multímetro

| Qué | Modo | Valor esperado |
|---|---|---|
| Resistencias | Ω | 1 kΩ, 10 kΩ y 1 MΩ (±5 %) |
| 1N4007, ánodo → cátodo | diodo | 0.5–0.7 V; al revés: `OL` |
| Zener, ánodo → cátodo | diodo | ~0.7 V; al revés: `OL` |
| TIP120, B → E | diodo | 1.0–1.4 V (dos uniones en serie); algunos multímetros marcan `OL` |
| TIP120, B → C | diodo | 0.5–0.7 V |

### 3.2 ESP32 solo

1. Arduino IDE → placa **ESP32 Dev Module** → cargar `firmware/esp32_caida_libre/esp32_caida_libre.ino`.
2. Monitor serie a **115200** baudios.

- [ ] Al arrancar aparece `STATUS:HOLDING` y se enciende el LED azul (GPIO 2).
- [ ] Al enviar `D`: `STATUS:DROPPING` y el LED se apaga.
- [ ] A los 2.5 s: `ERROR:TIMEOUT`, y vuelve a `STATUS:HOLDING`.

> [!WARNING]
> Antes de seguir, pon la resistencia de 1 MΩ del GPIO 34 a GND. El GPIO 34 no tiene resistencias internas: al aire capta ruido y «detecta impactos» que no existen.

### 3.3 Simular el impacto (sin piezo)

- [ ] Enviar `D` y, antes de 2.5 s, tocar el GPIO 34 con un cable que venga de **3.3 V** (nunca de 5 V): aparece `DATA,<µs>,<s>`.
- [ ] Repetir sin tocar nada: tiene que salir `ERROR:TIMEOUT`.

### 3.4 Aplicación en Python

```bash
pip install -r app/requirements.txt
sudo usermod -aG dialout $USER   # Linux: permiso para /dev/ttyUSB0 (cerrar sesión y volver a entrar)
python app/caida_libre_app.py
```

- [ ] Sin el ESP32: la ventana abre y dice «Sin ESP32 detectado».
- [ ] Con el ESP32: dice «Conectado en /dev/ttyUSB0». Con *Soltar esfera* y el toque del paso 3.3 aparece un punto en las gráficas.
- [ ] Con tres «caídas» simuladas a alturas distintas aparece el ajuste corregido, y *Exportar* guarda un CSV y un PNG en `datos/`. (Los valores no tienen sentido físico; solo prueban el flujo. Borra esos archivos después.)

### 3.5 Etapa del TIP120 con una carga de prueba

En lugar del electroimán, entre **+V** y el **colector**: un LED con 330 Ω en serie. Fuente a **5 V**.

- [ ] Con `H` la carga enciende; con `D` se apaga.
- [ ] Con `H`, medir: GPIO 25 → GND ≈ 3.3 V; base → GND ≈ 1.2–1.4 V; colector → emisor ≈ 0.7–1 V (saturado).
- [ ] Con `D`: colector → emisor ≈ +V (cortado).

### 3.6 Piezo

Armar la etapa (b): 1 MΩ en paralelo con el piezo, 1 kΩ en serie y Zener a GND.

- [ ] Enviar `D` y dar un golpecito con un lápiz sobre la placa: sale `DATA`.
- [ ] Enviar `D` sin tocar nada: sale `ERROR:TIMEOUT`.

### 3.7 Electroimán

- [ ] Volver a revisar la **orientación del 1N4007** (franja hacia +V). Al revés, cortocircuita la fuente.
- [ ] Fuente: **5–6 V con límite de 1.5 A** para el casero (corriente esperada ≈ (5 − 1) V / 3.7 Ω ≈ 1.1 A); el voltaje nominal para uno comercial.
- [ ] Con `H` sostiene la esfera; con `D` la suelta **al instante**. Si se queda pegada, pon una capa de cinta en la cara del perno o baja el voltaje.
- [ ] A los 30 s con el imán encendido, tocar el TIP120 y la bobina. Si queman, ponle disipador al TIP120.

> [!NOTE]
> El firmware deja el electroimán **encendido** desde el arranque y lo vuelve a encender 0.8 s después de cada medición. Con la bobina casera son ~4–5 W en la bobina: apaga la fuente entre series de mediciones.

### 3.8 Disparos falsos al soltar

Al cortar la bobina hay un pico eléctrico y una vibración que pueden llegar al piezo.

- [ ] Con el electroimán conectado y **sin esfera**, enviar `D` varias veces: siempre `ERROR:TIMEOUT`.
- [ ] Si sale `DATA` con menos de ~50 ms, es un disparo falso:
  - separa los cables del piezo de los de la bobina y trénzalos;
  - apoya la base sobre goma, lejos del soporte del imán;
  - si sigue: en la rutina de interrupción, ignorar impactos antes de **30 ms** desde la liberación (la caída más corta, desde 0.10 m, dura ~143 ms).

### 3.9 Primera caída

Valores esperados con $g = 9.776\ \text{m/s}^2$, **más** un retardo $t_0$ de unos milisegundos:

| $h$ [m] | 0.10 | 0.20 | 0.40 | 0.60 |
|---|---|---|---|---|
| $t$ esperado [s] | 0.143 | 0.202 | 0.286 | 0.350 |

- [ ] Desde 0.20 m: 3 caídas entre ~0.205 y 0.220 s, con dispersión de pocos ms.
- [ ] Tiempos más **cortos** que lo esperado → disparo falso (§ 3.8). Mucho más **largos** (> 20 ms extra) → el imán suelta tarde (bajar el voltaje o poner cinta).

---

## 4. Medición

1. Medir $h$ desde la parte inferior de la esfera (sujeta al electroimán) hasta la superficie de la base, con precisión de ±1 mm.
2. Para cada altura (0.10, 0.20, …, 0.60 m): escribir la altura en la app y soltar la esfera **5 veces**.
3. Al terminar, *Exportar*: el CSV y la gráfica quedan en `datos/`.
