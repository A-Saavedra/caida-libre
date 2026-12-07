# LISTA DE MATERIALES — CAÍDA LIBRE (ESP32 + PYTHON)
Circuito: figura del informe (`main.tex`) y [`figuras/circuito-tip120.png`](../figuras/circuito-tip120.png). Pruebas: [`checklist-banco.md`](checklist-banco.md).

---

## 1. Lo que ya consiguió Alex ✅

### Equipo y herramientas
| Material | Uso |
|---|---|
| ESP32 DevKit + cable USB de datos | Controla todo y mide el tiempo de caída |
| Protoboard + jumpers | Armado del circuito |
| Fuente de alimentación regulable | Alimenta el electroimán (se ajusta a su voltaje) |
| Cautín + estaño | Soldar el piezo y las conexiones fijas |
| Multímetro | Verificar componentes y medir la resistencia de la bobina |

### Componentes electrónicos
| Componente | Cant. | Uso |
|---|---|---|
| Transistor **TIP120** | 1 | Enciende y apaga el electroimán desde el ESP32 |
| MOSFET IRFZ44N | 1 | Respaldo del TIP120 |
| Diodo **1N4007** | 1 | Protege el circuito del pico de voltaje al apagar la bobina |
| Diodo **Zener 3.3 V** | 1 | Protege la entrada del ESP32 del pico del piezo |
| Resistencias 1 kΩ, 10 kΩ, 1 MΩ | varias | Base del TIP120, pull-down y descarga del piezo |
| **Disco piezoeléctrico de 20 mm** (con cables) | 1 | Sensor que detecta el golpe de la esfera |
| Conectores DC macho/hembra con bornera | 1 par | Conexión de la fuente |
| **Alambre de cobre esmaltado 25 AWG** (~35 m) | 1 rollo | Bobina, si el electroimán se hace en casa |

---

## 2. Electroimán, esfera, soporte y base (Alvaro, Brayan y Eduardo)

### Resumen
| # | Ítem | Si se alquila (recomendado) | Si se hace en casa: qué comprar |
|---|---|---|---|
| 1 | **Soporte** | Soporte universal de laboratorio (varilla de ≥ 70 cm + nuez + pinza) | Listón o tubo de ≥ 70 cm, base pesada, abrazadera o prensa, cinta métrica |
| 2 | **Electroimán** | Electroimán de laboratorio de 2 cables | Perno 3/8"–1/2" × 2"–2.5" **grado 2** + tuerca + 2 arandelas anchas (el alambre lo pone Alex) |
| 3 | **Esfera** | Esfera de acero del kit | 2 bolillas de rodamiento de 16–22 mm (Av. Ayacucho) |
| 4 | **Base con piezo** | Placa receptora con sensor | Placa de acrílico o MDF de 10 × 10 cm + 4 patas de goma (el piezo lo pone Alex) |

> [!WARNING]
> **Si alquilan, revisen en el lugar**
> - Que se pueda usar **hasta el 14-dic incluido (muestra de avances el 9 y defensa el 14)**: la defensa es con el prototipo funcionando (Instituto San Agustín).
> - **Electroimán:** anoten su **voltaje y corriente** (de la etiqueta). Tiene que ser una bobina simple de **2 cables**, sin placa electrónica.
> - **Esfera:** que se pegue con fuerza al electroimán y que **se suelte enseguida** al cortar la corriente.
> - **Base con sensor:** si trae algún circuito además del piezo, avisar a Alex antes (el ESP32 solo acepta 3.3 V).

### 2.1 Soporte — versión casera
1. Usar un **listón de madera, un tubo de PVC o una varilla** de 70–100 cm.
2. Fijarlo **vertical** a una base pesada: tabla de ~30 × 30 cm con escuadras o tornillos, o un trípode de cámara o de parlante.
3. Hacer un **brazo horizontal** (escuadra metálica o listón corto) que sostenga el electroimán **unos 10 cm separado de la varilla**. Tiene que **subir y bajar** con una abrazadera o una prensa pequeña.
4. Pegar una **cinta métrica** a lo largo de la varilla.
5. Comprobar la verticalidad con una **plomada** (hilo + tuerca): la esfera tiene que caer justo sobre el centro del piezo.

### 2.2 Electroimán — versión casera
1. Comprar un **perno hexagonal de 3/8" a 1/2"**, de 2" a 2.5" de largo, **grado 2** (hierro común), con tuerca y 2 arandelas anchas. **No sirven** los pernos inoxidables ni los negros de alta dureza: el inoxidable no se imanta y el de alta dureza no suelta bien la esfera.
2. Poner las 2 arandelas en el perno **separadas unos 3 cm** y cubrir ese tramo con **cinta aislante**.
3. Enrollar el alambre esmaltado entre las arandelas, **apretado y ordenado**, capa sobre capa: **550–650 vueltas** (~35 m). Dejar unos 20 cm libres en cada punta.
4. **Lijar el esmalte** de ~1.5 cm en ambas puntas (sin lijar no hace contacto).
5. Dejar la **cabeza del perno plana y lisa** hacia abajo (lijarla si hace falta): ahí se pega la esfera.
6. Alex mide la resistencia con el multímetro: tiene que dar entre **3.2 y 4.5 Ω**.

### 2.3 Esfera — dónde comprarla
1. Ir a las tiendas de rodamientos de la **Av. Ayacucho** (entre Heroínas y Aroma).
2. Pedir **bolillas sueltas de rodamiento** de **16–22 mm** (5/8"–7/8"). Comprar **2**, una de repuesto.
3. **Antes de pagar, acercarles un imán**: tienen que pegarse con fuerza (acero, no inoxidable).

### 2.4 Base con piezo — versión casera
1. Conseguir una **placa rígida delgada** de unos **10 × 10 cm**: acrílico o MDF de 3 mm.
2. **Pegar el piezo debajo de la placa**, por el lado de latón, en el centro, con silicona caliente o cinta doble faz. La esfera golpea la placa y el piezo recibe la vibración: así el disco no se rompe.
3. Poner **4 patas de goma o espuma** en las esquinas, para que la vibración del soporte no provoque disparos falsos.
4. Asegurar los cables del piezo con silicona: las soldaduras son frágiles.
5. Opcional: un borde o una cajita alrededor para que la esfera no ruede lejos.

### Útiles generales (los trae cualquiera)
Silicona caliente, cinta aislante, cinta doble faz, abrazaderas o prensas pequeñas, hilo + tuerca (plomada), lija.
