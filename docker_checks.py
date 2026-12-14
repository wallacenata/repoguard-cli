from pathlib import Path
import re
from typing import Any

# Regras aplicadas após remover comentários (#) para evitar falsos positivos
# em instruções comentadas no Dockerfile.
PADROES_DOCKERFILE: dict[str, re.Pattern[str]] = {
    "Dockerfile: FROM :latest": re.compile(
        r"^\s*FROM\s+(?:--\S+\s+)*\S+:latest(?:\s|$)",
        re.IGNORECASE,
    ),
    "Dockerfile: USER root": re.compile(
        r"^\s*USER\s+root(?::\S+)?(?:\s|$)",
        re.IGNORECASE,
    ),
}


def eh_dockerfile(caminho: Path) -> bool:
    """Retorna True quando o arquivo se chama Dockerfile."""
    return caminho.name.lower() == "dockerfile"


def analisar_linha_dockerfile(linha: str) -> list[str]:
    """Verifica uma linha de Dockerfile (ignorando comentários) e retorna padrões encontrados."""
    conteudo = linha.split("#", 1)[0].strip()
    if not conteudo:
        return []

    return [
        nome_padrao
        for nome_padrao, regex in PADROES_DOCKERFILE.items()
        if regex.search(conteudo)
    ]


def analisar_dockerfile(caminho: Path) -> tuple[bool, list[dict[str, Any]]]:
    """Lê um Dockerfile e retorna (foi_lido, lista_de_alertas)."""
    alertas: list[dict[str, Any]] = []
    try:
        with caminho.open("r", encoding="utf-8") as arquivo:
            for numero_linha, linha in enumerate(arquivo, start=1):
                for nome_padrao in analisar_linha_dockerfile(linha):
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
