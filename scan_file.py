import sys

if len(sys.argv) < 2:
    print("Uso: python scan_file.py <caminho_do_arquivo>")
    sys.exit(1)

caminho_arquivo = sys.argv[1]
termos_suspeitos = ["password", "token", "api_key", "secret_key"]
encontrados = 0

try:
    with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
        for numero_linha, linha in enumerate(arquivo, start=1):
            linha_minuscula = linha.lower()
            for termo in termos_suspeitos:
                if termo in linha_minuscula:
                    print(f"Linha {numero_linha}: termo suspeito encontrado -> {termo}")
                    encontrados += 1
except FileNotFoundError:
    print(f"Erro: arquivo '{caminho_arquivo}' não encontrado.")
    sys.exit(1)

if encontrados == 0:
    print("Nenhum termo suspeito encontrado.")
else:
    print(f"Total de ocorrências encontradas: {encontrados}")
