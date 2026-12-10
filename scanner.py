import argparse
from pathlib import Path
import re
import sys
from typing import Any

from reporter import salvar_relatorio

PASTAS_IGNORADAS = {".git", "__pycache__", ".venv", "node_modules"}
TERMOS_PALAVRA = ("api_key", "secret", "password", "token")
PREFIXOS_CHAVE = ("ghp_", "akia", "sk_live_", "sk_test_")

# Delimitadores alfanuméricos evitam falsos positivos em palavras como "secretaria"
# ou "tokenization", mas preservam detecção em identificadores com "_" (ex.: SECRET_KEY).
PADROES_SUSPEITOS: dict[str, re.Pattern[str]] = {
    **{
        termo: re.compile(rf"(?<![a-z0-9]){re.escape(termo)}(?![a-z0-9])", re.IGNORECASE)
        for termo in TERMOS_PALAVRA
    },
    **{
        prefixo: re.compile(rf"(?<![a-z0-9]){re.escape(prefixo)}[a-z0-9]+", re.IGNORECASE)
        for prefixo in PREFIXOS_CHAVE
    },
}


def analisar_arquivo(caminho: Path) -> tuple[bool, list[dict[str, Any]]]:
    """Lê um arquivo de texto e retorna (foi_lido, lista_de_alertas)."""
    alertas: list[dict[str, Any]] = []
    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            for numero_linha, linha in enumerate(arquivo, start=1):
                for nome_padrao, regex in PADROES_SUSPEITOS.items():
                    if regex.search(linha):
                        alertas.append(
                            {
                                "arquivo": str(caminho),
                                "linha": numero_linha,
                                "padrao": nome_padrao,
                            }
                        )
    except (UnicodeDecodeError, PermissionError, OSError):
        return False, []

    return True, alertas


def parse_args() -> argparse.Namespace:
    """Interpreta os argumentos da linha de comando."""
    parser = argparse.ArgumentParser(
        description="RepoGuard CLI - Varredura de possíveis segredos em arquivos."
    )
    parser.add_argument(
        "pasta",
        nargs="?",
        default=".",
        help="Pasta a ser analisada (padrão: pasta atual).",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Caminho opcional para salvar o relatório (.json ou .md).",
    )
    return parser.parse_args()


def exibir_resultado(alertas: list[dict[str, Any]], arquivos_analisados: int) -> None:
    """Imprime no terminal os alertas encontrados e o resumo da varredura."""
    for alerta in alertas:
        print(
            f"[ALERTA] {alerta['arquivo']} (linha {alerta['linha']}): "
            f"padrão '{alerta['padrao']}'"
        )

    print("\n--- Resumo da Varredura ---")
    print(f"Arquivos analisados: {arquivos_analisados}")
    print(f"Alertas encontrados: {len(alertas)}")


def main() -> None:
    """Percorre a pasta informada (ou a atual) procurando padrões suspeitos."""
    args = parse_args()
    pasta_raiz = Path(args.pasta)

    if not pasta_raiz.exists() or not pasta_raiz.is_dir():
        print(f"Erro: '{pasta_raiz}' não é uma pasta válida.")
        sys.exit(1)

    arquivos_analisados = 0
    todos_alertas: list[dict[str, Any]] = []

    for caminho in pasta_raiz.rglob("*"):
        if not caminho.is_file():
            continue

        partes_relativas = caminho.relative_to(pasta_raiz).parts
        if any(parte in PASTAS_IGNORADAS for parte in partes_relativas):
            continue

        foi_lido, alertas = analisar_arquivo(caminho)
        if foi_lido:
            arquivos_analisados += 1
            todos_alertas.extend(alertas)

    exibir_resultado(todos_alertas, arquivos_analisados)

    if args.output:
        caminho_saida = Path(args.output)
        try:
            salvar_relatorio(caminho_saida, todos_alertas, arquivos_analisados, pasta_raiz)
        except (ValueError, OSError) as erro:
            print(f"Erro ao salvar relatório: {erro}")
            sys.exit(1)
        print(f"Relatório salvo em: {caminho_saida}")


if __name__ == "__main__":
    main()
