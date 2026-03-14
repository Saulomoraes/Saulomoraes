# Sistema de dados macroeconômicos (Banco Central)

Este projeto implementa um sistema simples em Python para coletar indicadores macroeconômicos da API SGS do Banco Central do Brasil.

## Indicadores disponíveis por padrão

- `selic` (código 11)
- `ipca` (código 433)
- `cambio_usd_brl` (código 1)
- `igp_m` (código 189)

## Requisitos

- Python 3.10+
- Sem dependências externas (usa apenas biblioteca padrão)

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Executar com indicadores padrão:

```bash
python bcb_macro_system.py
```

Executar com recorte de datas e indicadores específicos:

```bash
python bcb_macro_system.py \
  --indicadores ipca selic \
  --data-inicial 01/01/2020 \
  --data-final 31/12/2024 \
  --saida-json saida/ipca_selic.json \
  --saida-csv saida/ipca_selic.csv
```

## Saídas

- JSON com metadados e série normalizada (`YYYY-MM-DD`, valor numérico)
- CSV tabular com todos os pontos

## Testes

```bash
python -m unittest discover -s tests
```
