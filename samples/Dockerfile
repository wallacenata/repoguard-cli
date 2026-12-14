# Exemplo de Dockerfile com más configurações para teste do RepoGuard CLI
FROM python:latest

WORKDIR /app
COPY . .

# Container rodando explicitamente como root (risco de segurança)
USER root

CMD ["python", "scanner.py"]
