import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _resolver_caminho(caminho_arquivo):
    """Resolve caminhos relativos a partir da pasta do projeto."""
    if os.path.isabs(caminho_arquivo):
        return caminho_arquivo
    return os.path.join(BASE_DIR, caminho_arquivo)


def consultar_db(caminho_arquivo, chave):
    """Retorna a lista associada à chave ou uma lista vazia."""
    caminho_completo = _resolver_caminho(caminho_arquivo)
    if not os.path.exists(caminho_completo):
        return []

    try:
        with open(caminho_completo, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()
        if not conteudo.strip():
            return []
        dados = json.loads(conteudo)
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(dados, dict):
        return []
    registros = dados.get(chave, [])
    return registros if isinstance(registros, list) else []


def salvar_db(caminho_arquivo, chave, lista_dados):
    """Salva a lista em JSON, preservando outras chaves existentes."""
    caminho_completo = _resolver_caminho(caminho_arquivo)
    try:
        with open(caminho_completo, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()
        dados = json.loads(conteudo) if conteudo.strip() else {}
        if not isinstance(dados, dict):
            dados = {}
    except (OSError, json.JSONDecodeError):
        dados = {}

    dados[chave] = lista_dados
    try:
        diretorio = os.path.dirname(caminho_completo)
        os.makedirs(diretorio or ".", exist_ok=True)
        with open(caminho_completo, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, indent=4, ensure_ascii=False)
    except OSError as erro:
        print(f"Erro ao salvar o arquivo '{caminho_arquivo}': {erro}")