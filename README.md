# RepoGuard CLI

[![Testes Automatizados](https://github.com/wallacenata/repoguard-cli/actions/workflows/tests.yml/badge.svg)](https://github.com/wallacenata/repoguard-cli/actions/workflows/tests.yml)

Ferramenta de linha de comando em Python voltada para **DevSecOps** para varredura rápida de repositórios em busca de possíveis segredos expostos e más configurações básicas de segurança em `Dockerfile`.

## Funcionalidades

- **Detecção de segredos com regex:** identifica padrões suspeitos (`api_key`, `secret`, `password`, `token` e prefixos `ghp_`, `akia`, `sk_live_`, `sk_test_`) usando delimitadores alfanuméricos para evitar falsos positivos em palavras comuns (como `"secretaria"` ou `"tokenization"`).
- **Mascaramento de segredos:** oculta parcialmente valores sensíveis encontrados (ex.: `abcd****wxyz` ou `****` para valores curtos) antes da exibição no terminal e da gravação em relatórios.
- **Checagem de segurança em `Dockerfile`:** ignora linhas comentadas (`#`) e alerta sobre imagens sem versão fixa (`FROM ...:latest`) e containers executando como administrador (`USER root`).
- **Relatórios em JSON e Markdown:** exporta o resumo e os achados da varredura para `.json` ou `.md`.
- **Zero dependências externas em produção:** utiliza apenas a biblioteca padrão do Python (`3.9+`).

## Requisitos

- Python 3.9+
- `pytest` (apenas para executar a suíte de testes automatizados)

## Como usar o scanner

Analisar a pasta atual:

```bash
python scanner.py
```

Analisar uma pasta específica (por exemplo, a pasta `samples/` com arquivos fictícios de teste):

```bash
python scanner.py samples
```

Exportar o relatório em Markdown:

```bash
python scanner.py samples --output relatorio.md
```

Exportar o relatório em JSON:

```bash
python scanner.py samples --output relatorio.json
```

Ver todas as opções disponíveis:

```bash
python scanner.py --help
```

## Como rodar os testes

Instale o `pytest` (caso ainda não tenha no ambiente) e execute a suíte de testes:

```bash
python -m pip install pytest
python -m pytest -v
```

## Estrutura do projeto

- `scanner.py`: script principal da CLI que percorre os arquivos, aplica as regras e mascara segredos detectados.
- `docker_checks.py`: módulo com as verificações de segurança para arquivos `Dockerfile`.
- `reporter.py`: módulo responsável por exportar os relatórios em `.json` ou `.md`.
- `samples/`: arquivos fictícios para testar detecção de segredos, prevenção de falsos positivos e alertas em `Dockerfile`.
- `tests/`: testes automatizados com `pytest`.
- `.github/workflows/tests.yml`: pipeline de CI no GitHub Actions executando `pytest` em `push` e `pull_request` na branch `main`.
