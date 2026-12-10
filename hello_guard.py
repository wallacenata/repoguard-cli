palavras_sensiveis = ["password", "token", "api_key"]

texto = input("Digite uma palavra ou texto para verificar: ")
texto_minusculo = texto.lower()

encontrou = False
for palavra in palavras_sensiveis:
    if palavra in texto_minusculo:
        encontrou = True
        break

if encontrou:
    print("Alerta: o texto parece conter uma palavra sensível!")
else:
    print("Tudo certo: nenhuma palavra sensível foi encontrada.")
