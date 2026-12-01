from db import consultar_db, salvar_db


CAMINHO_DB = "database/db_usuario.json"
CHAVE = "user"

PERFIS = ("Pessoa Surda", "Ouvinte", "Professor", "Gestor Corporativo")
NIVEIS = ("Iniciante", "Intermediário", "Avançado")
DESCRICOES_NIVELAMENTO = (
    "Estou começando",
    "Já conheço o básico",
    "Tenho experiência avançada",
)


def _formatar_opcoes(opcoes):
    return " | ".join(f"{indice}. {texto}" for indice, texto in enumerate(opcoes, start=1))


def _ler_opcao(mensagem, opcoes):
    while True:
        try:
            valor = int(input(mensagem))
            if valor in opcoes:
                return valor
        except ValueError:
            pass
        print("Opção inválida. Tente novamente.")


def _ler_texto_obrigatorio(mensagem):
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Este campo não pode ficar vazio.")


def _email_valido(email):
    return "@" in email and "." in email and " " not in email


def _email_ja_cadastrado(usuarios, email, ignorar_id=None):
    email_normalizado = email.strip().lower()
    for usuario in usuarios:
        if ignorar_id is not None and usuario.get("id") == ignorar_id:
            continue
        if usuario.get("email", "").strip().lower() == email_normalizado:
            return True
    return False


def _ler_email(usuarios):
    while True:
        email = input("E-mail: ").strip()
        if not email:
            print("O e-mail não pode ficar vazio.")
            continue
        if not _email_valido(email):
            print("E-mail inválido. Informe um e-mail com '@' e '.'.")
            continue
        if _email_ja_cadastrado(usuarios, email):
            print("Este e-mail já está cadastrado.")
            continue
        return email


def _proximo_id(registros):
    return max((registro.get("id", 0) for registro in registros), default=0) + 1


def cadastrar_usuario():
    usuarios = consultar_db(CAMINHO_DB, CHAVE)
    print("\nCadastro de usuário")
    nome = _ler_texto_obrigatorio("Nome: ")
    email = _ler_email(usuarios)

    print(f"Perfil: {_formatar_opcoes(PERFIS)}")
    perfil_id = _ler_opcao("Escolha o perfil: ", range(1, len(PERFIS) + 1))
    perfil = PERFIS[perfil_id - 1]
    empresa_escola = input("Empresa ou escola: ").strip()

    print("Nivelamento rápido: escolha o nível que melhor representa sua experiência.")
    print(_formatar_opcoes(DESCRICOES_NIVELAMENTO))
    nivel_id = _ler_opcao("Resultado do nivelamento: ", range(1, len(NIVEIS) + 1))
    nivel = NIVEIS[nivel_id - 1]

    usuarios.append(
        {
            "id": _proximo_id(usuarios),
            "nome": nome,
            "email": email,
            "perfil": perfil,
            "empresa_escola": empresa_escola,
            "nivel": nivel,
        }
    )
    salvar_db(CAMINHO_DB, CHAVE, usuarios)
    print("Usuário cadastrado com sucesso.")


def listar_usuarios():
    usuarios = consultar_db(CAMINHO_DB, CHAVE)
    print("\nUsuários cadastrados")
    if not usuarios:
        print("Nenhum usuário cadastrado.")
    for usuario in usuarios:
        print(
            f"ID: {usuario['id']} | {usuario['nome']} | {usuario['email']} | "
            f"{usuario['perfil']} | {usuario['empresa_escola']} | Nível: {usuario['nivel']}"
        )
    return usuarios


def atualizar_usuario():
    usuarios = consultar_db(CAMINHO_DB, CHAVE)
    try:
        usuario_id = int(input("ID do usuário que deseja atualizar: "))
    except ValueError:
        print("ID inválido.")
        return

    usuario = next((item for item in usuarios if item.get("id") == usuario_id), None)
    if usuario is None:
        print("Usuário não encontrado.")
        return

    print("Deixe em branco para manter o valor atual.")
    novo_nome = input(f"Nome [{usuario['nome']}]: ").strip()
    if novo_nome:
        usuario["nome"] = novo_nome

    while True:
        novo_email = input(f"E-mail [{usuario['email']}]: ").strip()
        if not novo_email:
            break
        if not _email_valido(novo_email):
            print("E-mail inválido. Informe um e-mail com '@' e '.'.")
            continue
        if _email_ja_cadastrado(usuarios, novo_email, ignorar_id=usuario_id):
            print("Este e-mail já está cadastrado.")
            continue
        usuario["email"] = novo_email
        break

    nova_empresa = input(f"Empresa/escola [{usuario['empresa_escola']}]: ").strip()
    if nova_empresa:
        usuario["empresa_escola"] = nova_empresa

    print(f"Perfil: {_formatar_opcoes(PERFIS)}")
    opcao_perfil = input(f"Novo perfil [{usuario['perfil']}] (Enter mantém): ").strip()
    if opcao_perfil:
        try:
            perfil_id = int(opcao_perfil)
            if perfil_id < 1 or perfil_id > len(PERFIS):
                raise ValueError
            usuario["perfil"] = PERFIS[perfil_id - 1]
        except ValueError:
            print("Perfil inválido; o perfil atual foi mantido.")

    print(f"Nível: {_formatar_opcoes(NIVEIS)}")
    opcao_nivel = input(f"Novo nível [{usuario['nivel']}] (Enter mantém): ").strip()
    if opcao_nivel:
        try:
            nivel_id = int(opcao_nivel)
            if nivel_id < 1 or nivel_id > len(NIVEIS):
                raise ValueError
            usuario["nivel"] = NIVEIS[nivel_id - 1]
        except ValueError:
            print("Nível inválido; o nível atual foi mantido.")

    salvar_db(CAMINHO_DB, CHAVE, usuarios)
    print("Usuário atualizado com sucesso.")


def deletar_usuario():
    from services.progresso import (
        existe_progresso_do_usuario,
        remover_progressos_do_usuario,
    )

    usuarios = consultar_db(CAMINHO_DB, CHAVE)
    try:
        usuario_id = int(input("ID do usuário que deseja remover: "))
    except ValueError:
        print("ID inválido.")
        return

    atualizados = [usuario for usuario in usuarios if usuario.get("id") != usuario_id]
    if len(atualizados) == len(usuarios):
        print("Usuário não encontrado.")
        return

    possui_progresso = existe_progresso_do_usuario(usuario_id)
    if possui_progresso:
        print("Este usuário possui registros de progresso vinculados.")
        while True:
            confirmacao = input("Remover também os progressos? (s/n): ").strip().lower()
            if confirmacao in ("s", "n"):
                break
            print("Responda com 's' para sim ou 'n' para não.")
        if confirmacao == "n":
            print("Remoção cancelada.")
            return
        remover_progressos_do_usuario(usuario_id)

    salvar_db(CAMINHO_DB, CHAVE, atualizados)
    if possui_progresso:
        print("Usuário e progressos removidos com sucesso.")
    else:
        print("Usuário removido com sucesso.")