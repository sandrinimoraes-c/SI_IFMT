import requests

cep = "78250000"
url = "https://viacep.com" + ".br/ws/" + cep + "/json/"
cabecalho = {"User-Agent": "Mozilla/5.0"}

resposta = requests.get(url, headers=cabecalho)

if resposta.status_code == 200:
    dados = resposta.json()
    print("CEP:", dados["cep"])
    print("Cidade:", dados["localidade"])
    print("Estado:", dados["uf"])
else:
    print("Erro ao consultar ViaCEP:", resposta.status_code)
