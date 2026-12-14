import json
from pathlib import Path
from typing import Any


def salvar_json(
    caminho_saida: Path,
    alertas: list[dict[str, Any]],
    arquivos_analisados: int,
    pasta_raiz: Path,
) -> None:
    """Salva o resumo da varredura e os alertas em formato JSON."""
    dados = {
        "pasta_analisada": str(pasta_raiz),
        "arquivos_analisados": arquivos_analisados,
        "total_alertas": len(alertas),
        "alertas": alertas,
    }
    with caminho_saida.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=2, ensure_ascii=False)


def salvar_markdown(
    caminho_saida: Path,
    alertas: list[dict[str, Any]],
    arquivos_analisados: int,
    pasta_raiz: Path,
) -> None:
    """Salva o resumo da varredura e os alertas em formato Markdown."""
    linhas = [
        "# Relatório de Varredura - RepoGuard CLI",
        "",
        f"- **Pasta analisada:** `{pasta_raiz}`",
        f"- **Arquivos analisados:** {arquivos_analisados}",
        f"- **Alertas encontrados:** {len(alertas)}",
        "",
        "## Alertas",
        "",
    ]

    if not alertas:
        linhas.append("Nenhum alerta encontrado.")
    else:
        tem_valor_mascarado = any("valor_mascarado" in alerta for alerta in alertas)
        if tem_valor_mascarado:
            linhas.extend(
                [
                    "| Arquivo | Linha | Padrão | Valor mascarado |",
                    "| --- | ---: | --- | --- |",
                ]
            )
        else:
            linhas.extend(
                [
                    "| Arquivo | Linha | Padrão |",
                    "| --- | ---: | --- |",
                ]
            )

        for alerta in alertas:
            arquivo = str(alerta["arquivo"]).replace("|", "\\|")
            padrao = str(alerta["padrao"]).replace("|", "\\|")
            if tem_valor_mascarado:
                valor = str(alerta.get("valor_mascarado", "-")).replace("|", "\\|")
                valor_celula = f"`{valor}`" if valor != "-" else "-"
                linhas.append(
                    f"| `{arquivo}` | {alerta['linha']} | `{padrao}` | {valor_celula} |"
                )
            else:
                linhas.append(f"| `{arquivo}` | {alerta['linha']} | `{padrao}` |")

    caminho_saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")


FORMATOS_SUPORTADOS = {
    ".json": salvar_json,
    ".md": salvar_markdown,
}


def salvar_relatorio(
    caminho_saida: Path,
    alertas: list[dict[str, Any]],
    arquivos_analisados: int,
    pasta_raiz: Path,
) -> None:
    """Exporta o relatório no formato correspondente à extensão (.json ou .md)."""
    extensao = caminho_saida.suffix.lower()
    escritor = FORMATOS_SUPORTADOS.get(extensao)
    if escritor is None:
        extensoes = ", ".join(sorted(FORMATOS_SUPORTADOS))
        raise ValueError(
            f"Formato não suportado: '{extensao or '(sem extensão)'}'. Use: {extensoes}."
        )

    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    escritor(caminho_saida, alertas, arquivos_analisados, pasta_raiz)
