import json
from pathlib import Path
import sys

# Garante que a raiz do projeto esteja no sys.path ao rodar `pytest` diretamente
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reporter import salvar_relatorio
from scanner import analisar_arquivo, mask_secret


def test_detecta_segredo_ficticio(tmp_path: Path) -> None:
    arquivo = tmp_path / "config.env"
    arquivo.write_text('CHAVE_GITHUB="ghp_exemploFicticio123"\n', encoding="utf-8")

    foi_lido, alertas = analisar_arquivo(arquivo)

    assert foi_lido is True
    assert len(alertas) == 1
    assert alertas[0]["linha"] == 1
    assert alertas[0]["padrao"] == "ghp_"


def test_nao_gera_falso_positivo_em_palavras_inocentes(tmp_path: Path) -> None:
    arquivo = tmp_path / "texto.py"
    arquivo.write_text(
        'DEPARTAMENTO = "secretaria geral"\n'
        'PROCESSO = "tokenization de texto"\n'
        'MODO = "autenticacao passwordless"\n'
        'TECLADO = "api_keyboard_layout"\n',
        encoding="utf-8",
    )

    foi_lido, alertas = analisar_arquivo(arquivo)

    assert foi_lido is True
    assert alertas == []


def test_gera_relatorio_json(tmp_path: Path) -> None:
    pasta_analisada = tmp_path / "projeto"
    caminho_saida = tmp_path / "relatorio.json"
    alertas = [
        {"arquivo": "config.env", "linha": 2, "padrao": "secret"},
    ]

    salvar_relatorio(caminho_saida, alertas, arquivos_analisados=1, pasta_raiz=pasta_analisada)

    assert caminho_saida.exists()
    dados = json.loads(caminho_saida.read_text(encoding="utf-8"))
    assert dados["arquivos_analisados"] == 1
    assert dados["total_alertas"] == 1
    assert dados["alertas"] == alertas


def test_gera_relatorio_markdown(tmp_path: Path) -> None:
    pasta_analisada = tmp_path / "projeto"
    caminho_saida = tmp_path / "relatorio.md"
    alertas = [
        {"arquivo": "config.env", "linha": 2, "padrao": "api_key"},
    ]

    salvar_relatorio(caminho_saida, alertas, arquivos_analisados=1, pasta_raiz=pasta_analisada)

    assert caminho_saida.exists()
    conteudo = caminho_saida.read_text(encoding="utf-8")
    assert "# Relatório de Varredura - RepoGuard CLI" in conteudo
    assert "- **Arquivos analisados:** 1" in conteudo
    assert "- **Alertas encontrados:** 1" in conteudo
    assert "| `config.env` | 2 | `api_key` |" in conteudo


def test_dockerfile_inseguro_gera_alertas(tmp_path: Path) -> None:
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.write_text(
        "FROM python:latest\n"
        "WORKDIR /app\n"
        "USER root\n",
        encoding="utf-8",
    )

    foi_lido, alertas = analisar_arquivo(dockerfile)

    assert foi_lido is True
    assert len(alertas) == 2
    assert alertas[0] == {
        "arquivo": str(dockerfile),
        "linha": 1,
        "padrao": "Dockerfile: FROM :latest",
    }
    assert alertas[1] == {
        "arquivo": str(dockerfile),
        "linha": 3,
        "padrao": "Dockerfile: USER root",
    }


def test_dockerfile_seguro_nao_gera_alertas(tmp_path: Path) -> None:
    dockerfile = tmp_path / "Dockerfile"
    dockerfile.write_text(
        "# FROM ubuntu:latest\n"
        "FROM python:3.12-slim\n"
        "WORKDIR /app\n"
        "# USER root\n"
        "USER appuser\n",
        encoding="utf-8",
    )

    foi_lido, alertas = analisar_arquivo(dockerfile)

    assert foi_lido is True
    assert alertas == []


def test_mask_secret() -> None:
    assert mask_secret("abcd12345wxyz") == "abcd****wxyz"
    assert mask_secret("curto") == "****"
    assert mask_secret("12345678") == "****"


def test_relatorio_mascara_segredo_ficticio(tmp_path: Path) -> None:
    segredo_ficticio = "ghp_SegredoSuperFicticio9999"
    arquivo = tmp_path / "config.env"
    arquivo.write_text(f'CHAVE_GITHUB="{segredo_ficticio}"\n', encoding="utf-8")

    foi_lido, alertas = analisar_arquivo(arquivo)
    assert foi_lido is True
    assert len(alertas) == 1

    relatorio_json = tmp_path / "relatorio.json"
    relatorio_md = tmp_path / "relatorio.md"
    salvar_relatorio(relatorio_json, alertas, arquivos_analisados=1, pasta_raiz=tmp_path)
    salvar_relatorio(relatorio_md, alertas, arquivos_analisados=1, pasta_raiz=tmp_path)

    conteudo_json = relatorio_json.read_text(encoding="utf-8")
    conteudo_md = relatorio_md.read_text(encoding="utf-8")

    assert segredo_ficticio not in conteudo_json
    assert segredo_ficticio not in conteudo_md
    assert "ghp_****9999" in conteudo_json
    assert "ghp_****9999" in conteudo_md
