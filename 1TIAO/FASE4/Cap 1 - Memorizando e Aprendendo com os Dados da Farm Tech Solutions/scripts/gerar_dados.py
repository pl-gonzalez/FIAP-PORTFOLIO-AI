
from pathlib import Path

import numpy as np
import pandas as pd


# 1. Configuracoes

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

DATA_DIR.mkdir(exist_ok=True)

ARQUIVO_SAIDA = DATA_DIR / "historico_leituras.csv"

rng = np.random.default_rng(42)


# 2. Periodo de simulacao

datas = pd.date_range(
    start="2026-08-01 00:00:00",
    periods=552,
    freq="4h"
)

registros = []


# 3. Simulacao das leituras

for data_hora in datas:

    # Variacao de temperatura ao longo do dia
    temperatura = (
        27
        + 6 * np.sin(2 * np.pi * (data_hora.hour - 8) / 24)
        + rng.normal(0, 2)
    )

    temperatura = round(
        float(np.clip(temperatura, 15, 40)), 2
    )

    # Umidade inversamente relacionada a temperatura
    umidade = (
        65
        - (temperatura - 25) * 1.5
        + rng.normal(0, 10)
    )

    umidade = round(
        float(np.clip(umidade, 20, 95)), 2
    )

    # Simulacao do pH
    ph = round(
        float(np.clip(rng.normal(6.3, 0.6), 4.5, 8.0)), 2
    )

    # Nutrientes: 0 = ausente, 1 = baixo,
    # 2 = medio, 3 = alto

    nitrogenio = int(rng.integers(0, 4))
    fosforo = int(rng.integers(0, 4))
    potassio = int(rng.integers(0, 4))

    # Mesmo valor utilizado no firmware
    prob_chuva = 30

    # 4. Logica de irrigacao da Fase 2

    necessita_irrigacao = (
        umidade < 50
        or (umidade < 70 and temperatura > 35)
    )

    estado_bomba = int(
        necessita_irrigacao and prob_chuva < 60
    )

    duracao_bomba = 2 if estado_bomba == 1 else 0

    # 5. Armazenamento do registro

    registros.append({
        "data_hora": data_hora,
        "temperatura": temperatura,
        "umidade": umidade,
        "ph": ph,
        "nitrogenio": nitrogenio,
        "fosforo": fosforo,
        "potassio": potassio,
        "prob_chuva": prob_chuva,
        "estado_bomba": estado_bomba,
        "duracao_bomba_segundos": duracao_bomba
    })


# 6. Exportacao CSV

df = pd.DataFrame(registros)

df.to_csv(
    ARQUIVO_SAIDA,
    index=False,
    date_format="%Y-%m-%d %H:%M:%S",
    float_format="%.2f"
)


# 7. Resumo da geracao

print("\nHistorico gerado com sucesso!")
print("-" * 45)

print(f"Total de registros: {len(df)}")
print(f"Data inicial: {df['data_hora'].min()}")
print(f"Data final: {df['data_hora'].max()}")
print(f"Dias simulados: {df['data_hora'].dt.date.nunique()}")

print(f"Temperatura media: {df['temperatura'].mean():.2f} C")
print(f"Umidade media: {df['umidade'].mean():.2f}%")
print(f"pH medio: {df['ph'].mean():.2f}")

print(f"Acionamentos da bomba: {df['estado_bomba'].sum()}")
print(f"Tempo de irrigacao: {df['duracao_bomba_segundos'].sum()} segundos")

print(f"\nArquivo gerado: {ARQUIVO_SAIDA}")
