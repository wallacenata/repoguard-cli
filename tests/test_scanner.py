import json
from pathlib import Path
import sys

# Garante que a raiz do projeto esteja no sys.path ao rodar `pytest` diretamente
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from reporter import salvar_relatorio
from scanner import analisar_arquivo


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
