
#include <Arduino.h>
#include "DHTesp.h"
#include <time.h>

#include "npk/npk.h"
#include "pH/ph.h"
#include "bomba/bomba.h"
#include "dht/dht.h"
#include "api_clima/api.h"

DHTesp dhtSensor;
struct Dados dados;

unsigned long lastUpdate = 0;
const unsigned long interval = 5000;

const int TEMPO_IRRIGACAO_MS = 2000;

// Data inicial simulada: 12/11/2026
const time_t DATA_INICIAL = 1794441600;


// Leitura dos nutrientes
// 0 = Não selecionado
// 1 = Baixo
// 2 = Médio
// 3 = Alto

int lerNutriente(int pinBaixo, int pinMedio, int pinAlto) {

    if (digitalRead(pinAlto) == LOW) {
        return 3;
    }

    if (digitalRead(pinMedio) == LOW) {
        return 2;
    }

    if (digitalRead(pinBaixo) == LOW) {
        return 1;
    }

    return 0;
}


// Acionamento da bomba sem mensagens no Serial

void irrigar() {

    digitalWrite(BOMBA_AGUA, HIGH);

    delay(TEMPO_IRRIGACAO_MS);

    digitalWrite(BOMBA_AGUA, LOW);
}


// Configuração inicial

void setup() {

    Serial.begin(115200);

    dhtSensor.setup(DHT_PIN, DHTesp::DHT22);

    init_npk();
    init_bomba();
    init_ph();

    digitalWrite(BOMBA_AGUA, LOW);

    const char *API_DATA = "2026-11-12;14.5;24.0;30";

    formata_dados(API_DATA, &dados);

    delay(3000);

    // Cabeçalho do CSV

    Serial.println(
        "data_hora,temperatura,umidade,ph,"
        "nitrogenio,fosforo,potassio,"
        "prob_chuva,estado_bomba,duracao_bomba_segundos"
    );
}


// Loop principal

void loop() {

    unsigned long now = millis();

    if (now - lastUpdate < interval) {
        return;
    }

    lastUpdate = now;


    // 1. Data e hora simuladas

    time_t timestamp = DATA_INICIAL + now / 1000;

    struct tm *dataHora = gmtime(&timestamp);

    char dataFormatada[20];

    strftime(
        dataFormatada,
        sizeof(dataFormatada),
        "%Y-%m-%d %H:%M:%S",
        dataHora
    );


    // 2. Leitura dos sensores

    TempAndHumidity leitura = temp_umidade();

    float temperatura = leitura.temperature;
    float umidade = leitura.humidity;
    float ph = medir_ph_solo();


    // 3. Leitura dos nutrientes

    int nitrogenio = lerNutriente(
        N_BAIXO_PIN,
        N_MEDIO_PIN,
        N_ALTO_PIN
    );

    int fosforo = lerNutriente(
        P_BAIXO_PIN,
        P_MEDIO_PIN,
        P_ALTO_PIN
    );

    int potassio = lerNutriente(
        K_BAIXO_PIN,
        K_MEDIO_PIN,
        K_ALTO_PIN
    );


    // 4. Controle de irrigação

    int estadoBomba = 0;
    int duracaoBomba = 0;

    bool necessitaIrrigacao =
        umidade < 50.0f ||
        (umidade < 70.0f && temperatura > 35.0f);

    if (necessitaIrrigacao && dados.probChuva < 60) {

        estadoBomba = 1;

        irrigar();

        duracaoBomba = TEMPO_IRRIGACAO_MS / 1000;
    }


    // 5. Exportação CSV

    Serial.printf(
        "%s,%.2f,%.2f,%.2f,%d,%d,%d,%d,%d,%d\r\n",
        dataFormatada,
        temperatura,
        umidade,
        ph,
        nitrogenio,
        fosforo,
        potassio,
        dados.probChuva,
        estadoBomba,
        duracaoBomba
);
}
