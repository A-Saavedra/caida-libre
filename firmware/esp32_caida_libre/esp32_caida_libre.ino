#include <Arduino.h>

// Definición de pines (según nuestro esquemático CircuiTikZ)
constexpr uint8_t PIN_IMAN   = 25;  // Base del TIP120 via 1 kOhm (HIGH = imán encendido)
constexpr uint8_t PIN_PIEZO  = 34;  // Entrada con Zener 3.3V (solo entrada)
constexpr uint8_t PIN_BTN    = 27;  // Pulsador físico opcional (INPUT_PULLUP)
constexpr uint8_t PIN_LED    = 2;   // LED integrado en ESP32

// Variables compartidas con la interrupción (ISR)
volatile bool caida_activa = false;
volatile bool impacto_detectado = false;
volatile int64_t t_inicio_us = 0;
volatile int64_t t_impacto_us = 0;

// Rutina de interrupción por hardware al detectar el golpe en el PZT
void IRAM_ATTR isr_piezo() {
  if (caida_activa && !impacto_detectado) {
    t_impacto_us = esp_timer_get_time();
    impacto_detectado = true;
    caida_activa = false;
  }
}

void activarElectroiman() {
  caida_activa = false;
  impacto_detectado = false;
  digitalWrite(PIN_IMAN, HIGH);
  digitalWrite(PIN_LED, HIGH);
  Serial.println("STATUS:HOLDING");
}

void iniciarCaida() {
  if (caida_activa) return;
  impacto_detectado = false;
  // Pequeña pausa limpia antes de registrar t0 y cortar corriente
  t_inicio_us = esp_timer_get_time();
  caida_activa = true;
  digitalWrite(PIN_IMAN, LOW);
  digitalWrite(PIN_LED, LOW);
  Serial.println("STATUS:DROPPING");
}

void setup() {
  Serial.begin(115200);
  
  pinMode(PIN_IMAN, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_PIEZO, INPUT);
  pinMode(PIN_BTN, INPUT_PULLUP);

  // Interrupción por flanco de subida cuando el piezo supera ~1.8V (limitado a 3.3V por Zener)
  attachInterrupt(digitalPinToInterrupt(PIN_PIEZO), isr_piezo, RISING);

  // Inicia con el electroimán energizado listo para sostener la esfera
  activarElectroiman();
}

void loop() {
  // 1. Lectura de comandos desde Python
  if (Serial.available() > 0) {
    char cmd = toupper(Serial.read());
    if (cmd == 'H') {          // Hold: energizar electroimán
      activarElectroiman();
    } else if (cmd == 'D') {   // Drop: soltar esfera y medir tiempo
      iniciarCaida();
    }
  }

  // 2. Disparo opcional mediante pulsador físico en la maqueta
  static uint32_t last_btn_ms = 0;
  if (digitalRead(PIN_BTN) == LOW && (millis() - last_btn_ms > 400)) {
    last_btn_ms = millis();
    if (!caida_activa) {
      iniciarCaida();
    }
  }

  // 3. Procesamiento tras detectar el impacto
  if (impacto_detectado) {
    noInterrupts();
    int64_t dt_us = t_impacto_us - t_inicio_us;
    impacto_detectado = false;
    interrupts();

    double dt_s = dt_us / 1e6;
    // Enviamos trama estructurada: DATA,<microsegundos>,<segundos>
    Serial.print("DATA,");
    Serial.print((long)dt_us);
    Serial.print(",");
    Serial.println(dt_s, 6);

    // Esperar 800 ms y volver a energizar automáticamente para el siguiente tiro
    delay(800);
    activarElectroiman();
  }

  // 4. Timeout de seguridad (si la esfera no golpea en 2.5 segundos)
  if (caida_activa && (esp_timer_get_time() - t_inicio_us > 2500000)) {
    caida_activa = false;
    Serial.println("ERROR:TIMEOUT");
    activarElectroiman();
  }
}
