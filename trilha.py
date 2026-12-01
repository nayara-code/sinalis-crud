from db import consultar_db, salvar_db


CAMINHO_DB = "database/db_trilha.json"
CHAVE = "trilha"

CATEGORIAS = (
    "Qualificação Profissional",
    "Apoio Bilingue",
    "Corporativo / Ouvintes",
)


def _formatar_opcoes(opcoes):
    return " | ".join(f"{indice}. {texto}" for indice, texto in enumerate(opcoes, start=1))


def _ler_inteiro(mensagem, minimo=1):
    while True:
        try:
            valor = int(input(mensagem))
            if valor >= minimo:
                return valor
        except ValueError:
            pass
        print(f"Informe um número inteiro maior ou igual a {minimo}.")


def _titulo_ja_cadastrado(trilhas, titulo, ignorar_id=None):
    titulo_normalizado = titulo.strip().lower()
    for trilha in trilhas:
        if ignorar_id is not None and trilha.get("id") == ignorar_id:
            continue
        if trilha.get("titulo", "").strip().lower() == titulo_normalizado:
            return True
    return False


def _ler_titulo(trilhas):
    while True:
        titulo = input("Título: ").strip()
        if not titulo:
            print("O título não pode ficar vazio.")
            continue
        if _titulo_ja_cadastrado(trilhas, titulo):
            print("Já existe uma trilha cadastrada com este título.")
            continue
        return titulo


def _proximo_id(registros):
    return max((registro.get("id", 0) for registro in registros), default=0) + 1


def cadastrar_trilha():
    trilhas = consultar_db(CAMINHO_DB, CHAVE)
    print("\nCadastro de trilha")
    titulo = _ler_titulo(trilhas)
    print(f"Categoria: {_formatar_opcoes(CATEGORIAS)}")
    while True:
        try:
            categoria_id = int(input("Escolha a categoria: "))
            if 1 <= categoria_id <= len(CATEGORIAS):
                break
        except ValueError:
            pass
        print("Categoria inválida. Tente novamente.")
    idiomas = input("Idiomas abordados: ").strip()
    total_aulas = _ler_inteiro("Total de aulas: ")
    trilhas.append(
        {
            "id": _proximo_id(trilhas),
            "titulo": titulo,
            "categoria": CATEGORIAS[categoria_id - 1],
            "idiomas": idiomas,
            "total_aulas": total_aulas,
        }
    )
    salvar_db(CAMINHO_DB, CHAVE, trilhas)
    print("Trilha cadastrada com sucesso.")


def listar_trilhas():
    trilhas = consultar_db(CAMINHO_DB, CHAVE)
    print("\nTrilhas cadastradas")
    if not trilhas:
        print("Nenhuma trilha cadastrada.")
    for trilha in trilhas:
        print(
            f"ID: {trilha['id']} | {trilha['titulo']} | {trilha['categoria']} | "
            f"Idiomas: {trilha['idiomas']} | Aulas: {trilha['total_aulas']}"
        )
    return trilhas


def atualizar_trilha():
    trilhas = consultar_db(CAMINHO_DB, CHAVE)
    try:
        trilha_id = int(input("ID da trilha que deseja atualizar: "))
    except ValueError:
        print("ID inválido.")
        return
    trilha = next((item for item in trilhas if item.get("id") == trilha_id), None)
    if trilha is None:
        print("Trilha não encontrada.")
        return

    print("Deixe em branco para manter o valor atual.")
    while True:
        novo_titulo = input(f"Título [{trilha['titulo']}]: ").strip()
        if not novo_titulo:
            break
        if _titulo_ja_cadastrado(trilhas, novo_titulo, ignorar_id=trilha_id):
            print("Já existe uma trilha cadastrada com este título.")
            continue
        trilha["titulo"] = novo_titulo
        break

    print(f"Categoria: {_formatar_opcoes(CATEGORIAS)}")
    opcao_categoria = input(f"Nova categoria [{trilha['categoria']}] (Enter mantém): ").strip()
    if opcao_categoria:
        try:
            categoria_id = int(opcao_categoria)
            if categoria_id < 1 or categoria_id > len(CATEGORIAS):
                raise ValueError
            trilha["categoria"] = CATEGORIAS[categoria_id - 1]
        except ValueError:
            print("Categoria inválida; a categoria atual foi mantida.")

    novos_idiomas = input(f"Idiomas [{trilha['idiomas']}]: ").strip()
    if novos_idiomas:
        trilha["idiomas"] = novos_idiomas

    aulas = input(f"Total de aulas [{trilha['total_aulas']}]: ").strip()
    if aulas:
        try:
            total_aulas = int(aulas)
            if total_aulas < 1:
                raise ValueError
            trilha["total_aulas"] = total_aulas
        except ValueError:
            print("Quantidade inválida; o valor atual foi mantido.")
    salvar_db(CAMINHO_DB, CHAVE, trilhas)
    print("Trilha atualizada com sucesso.")


def deletar_trilha():
    from services.progresso import (
        existe_progresso_da_trilha,
        remover_progressos_da_trilha,
    )

    trilhas = consultar_db(CAMINHO_DB, CHAVE)
    try:
        trilha_id = int(input("ID da trilha que deseja remover: "))
    except ValueError:
        print("ID inválido.")
        return
    atualizadas = [trilha for trilha in trilhas if trilha.get("id") != trilha_id]
    if len(atualizadas) == len(trilhas):
        print("Trilha não encontrada.")
        return

    possui_progresso = existe_progresso_da_trilha(trilha_id)
    if possui_progresso:
        print("Esta trilha possui registros de progresso vinculados.")
        while True:
            confirmacao = input("Remover também os progressos? (s/n): ").strip().lower()
            if confirmacao in ("s", "n"):
                break
            print("Responda com 's' para sim ou 'n' para não.")
        if confirmacao == "n":
            print("Remoção cancelada.")
            return
        remover_progressos_da_trilha(trilha_id)

    salvar_db(CAMINHO_DB, CHAVE, atualizadas)
    if possui_progresso:
        print("Trilha e progressos removidos com sucesso.")
    else:
        print("Trilha removida com sucesso.")
