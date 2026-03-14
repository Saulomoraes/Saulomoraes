#!/usr/bin/env python3
"""Sistema para consulta de indicadores macroeconômicos via API SGS do Banco Central do Brasil."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

BASE_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"


@dataclass(frozen=True)
class Indicador:
    nome: str
    codigo: int
    descricao: str


INDICADORES_PADRAO = {
    "selic": Indicador("selic", 11, "Taxa Selic acumulada no mês (% a.m.)"),
    "ipca": Indicador("ipca", 433, "IPCA - variação mensal (%)"),
    "cambio_usd_brl": Indicador("cambio_usd_brl", 1, "Taxa de câmbio - livre - dólar (venda)"),
    "igp_m": Indicador("igp_m", 189, "IGP-M - variação mensal (%)"),
}


class BCBMacroService:
    """Cliente para coletar séries temporais do SGS do Banco Central."""

    def __init__(self, timeout: int = 20) -> None:
        self.timeout = timeout

    def buscar_serie(self, codigo: int, data_inicial: str | None = None, data_final: str | None = None) -> List[dict]:
        """Busca uma série por código no formato dd/mm/aaaa para datas de entrada."""
        params = {"formato": "json"}
        if data_inicial:
            self._validar_data(data_inicial)
            params["dataInicial"] = data_inicial
        if data_final:
            self._validar_data(data_final)
            params["dataFinal"] = data_final

        url = f"{BASE_URL.format(codigo=codigo)}?{urlencode(params)}"

        try:
            with urlopen(url, timeout=self.timeout) as resposta:
                dados = json.loads(resposta.read().decode("utf-8"))
        except (HTTPError, URLError) as erro:
            raise RuntimeError(f"Erro ao consultar série {codigo}: {erro}") from erro

        normalizados = []
        for item in dados:
            normalizados.append(
                {
                    "data": self._normalizar_data(item["data"]),
                    "valor": self._normalizar_valor(item["valor"]),
                }
            )
        return normalizados

    def buscar_indicadores(self, indicadores: Iterable[Indicador], data_inicial: str | None = None, data_final: str | None = None) -> dict:
        resultado = {}
        for indicador in indicadores:
            resultado[indicador.nome] = {
                "codigo": indicador.codigo,
                "descricao": indicador.descricao,
                "serie": self.buscar_serie(indicador.codigo, data_inicial, data_final),
            }
        return resultado

    @staticmethod
    def _validar_data(data: str) -> None:
        datetime.strptime(data, "%d/%m/%Y")

    @staticmethod
    def _normalizar_data(data: str) -> str:
        return datetime.strptime(data, "%d/%m/%Y").strftime("%Y-%m-%d")

    @staticmethod
    def _normalizar_valor(valor: str) -> float:
        return float(valor.replace(",", "."))


def salvar_json(resultado: dict, caminho_saida: Path) -> None:
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    with caminho_saida.open("w", encoding="utf-8") as arquivo:
        json.dump(resultado, arquivo, ensure_ascii=False, indent=2)


def salvar_csv(resultado: dict, caminho_saida: Path) -> None:
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    with caminho_saida.open("w", newline="", encoding="utf-8") as arquivo:
        writer = csv.writer(arquivo)
        writer.writerow(["indicador", "codigo", "descricao", "data", "valor"])
        for nome, metadados in resultado.items():
            for ponto in metadados["serie"]:
                writer.writerow(
                    [
                        nome,
                        metadados["codigo"],
                        metadados["descricao"],
                        ponto["data"],
                        ponto["valor"],
                    ]
                )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Coleta indicadores macroeconômicos do Banco Central (API SGS)")
    parser.add_argument(
        "--indicadores",
        nargs="+",
        default=list(INDICADORES_PADRAO.keys()),
        help=f"Lista de indicadores ({', '.join(INDICADORES_PADRAO.keys())})",
    )
    parser.add_argument("--data-inicial", help="Data inicial no formato dd/mm/aaaa")
    parser.add_argument("--data-final", help="Data final no formato dd/mm/aaaa")
    parser.add_argument("--saida-json", default="saida/indicadores.json", help="Arquivo de saída JSON")
    parser.add_argument("--saida-csv", default="saida/indicadores.csv", help="Arquivo de saída CSV")
    return parser.parse_args()


def _resolver_indicadores(chaves: Iterable[str]) -> List[Indicador]:
    selecionados = []
    desconhecidos = []
    for chave in chaves:
        indicador = INDICADORES_PADRAO.get(chave)
        if indicador is None:
            desconhecidos.append(chave)
        else:
            selecionados.append(indicador)

    if desconhecidos:
        raise ValueError(
            "Indicadores inválidos: "
            + ", ".join(desconhecidos)
            + f". Opções disponíveis: {', '.join(INDICADORES_PADRAO.keys())}"
        )
    return selecionados


def main() -> None:
    args = _parse_args()
    indicadores = _resolver_indicadores(args.indicadores)

    servico = BCBMacroService()
    resultado = servico.buscar_indicadores(
        indicadores=indicadores,
        data_inicial=args.data_inicial,
        data_final=args.data_final,
    )

    salvar_json(resultado, Path(args.saida_json))
    salvar_csv(resultado, Path(args.saida_csv))
    print(f"Consulta concluída. JSON: {args.saida_json} | CSV: {args.saida_csv}")


if __name__ == "__main__":
    main()
