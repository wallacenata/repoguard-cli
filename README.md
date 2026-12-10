# RepoGuard CLI

Ferramenta de linha de comando em Python para varrer pastas e arquivos de texto em busca de padrões suspeitos de segredos e credenciais expostas (como `api_key`, `secret`, `password`, `token` e prefixos `ghp_`, `akia`, `sk_live_`, `sk_test_`).

Usa expressões regulares (`re`) para evitar falsos positivos em palavras comuns (como `"secretaria"` ou `"tokenization"`) e permite exportar os resultados em **JSON** ou **Markdown**.

## Requisitos

- Python 3.9+ (utiliza apenas a biblioteca padrão, sem dependências externas)

## Como usar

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

## Estrutura do projeto

- `scanner.py`: script principal da CLI que percorre os arquivos e identifica os padrões suspeitos.
- `reporter.py`: módulo responsável por salvar os resultados em `.json` ou `.md`.
- `samples/`: arquivos fictícios usados para testar a detecção e a prevenção de falsos positivos.
