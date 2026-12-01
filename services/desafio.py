import random

from db import consultar_db, salvar_db
from services.progresso import CAMINHO_DB as CAMINHO_PROGRESSO
from services.progresso import CHAVE as CHAVE_PROGRESSO
from services.trilha import CAMINHO_DB as CAMINHO_TRILHA
from services.trilha import CHAVE as CHAVE_TRILHA
from services.trilha import listar_trilhas
from services.usuario import CAMINHO_DB as CAMINHO_USUARIO
from services.usuario import CHAVE as CHAVE_USUARIO
from services.usuario import listar_usuarios


CAMINHO_DB = "database/db_desafio.json"
CHAVE = "desafio"

TOTAL_ALTERNATIVAS = 4
MAX_PERGUNTAS_QUIZ = 5
PONTOS_POR_ACERTO = 10


def _ler_inteiro(mensagem, minimo=1, maximo=None):
    while True:
        try:
            valor = int(input(mensagem))
            if valor >= minimo and (maximo is None or valor <= maximo):
                return valor
        except ValueError:
            pass
        limite = f" e no máximo {maximo}" if maximo is not None else ""
        print(f"Informe um número inteiro entre {minimo}{limite}.")


def _ler_texto_obrigatorio(mensagem):
    while True:
        valor = input(mensagem).strip()
        if valor:
            return valor
        print("Este campo não pode ficar vazio.")


def _proximo_id(registros):
    return max((registro.get("id", 0) for registro in registros), default=0) + 1


def cadastrar_desafio():
    print("\nTrilhas disponíveis")
    trilhas = listar_trilhas()
    if not trilhas:
        print("Cadastre pelo menos uma trilha antes de criar um desafio.")
        return

    trilha_ids = {trilha["id"] for trilha in trilhas}
    while True:
        trilha_id = _ler_inteiro("ID da trilha do desafio: ", minimo=1)
        if trilha_id in trilha_ids:
            break
        print("Trilha não encontrada.")

    print("\nCadastro de pergunta de desafio")
    sinal = _ler_texto_obrigatorio("Descrição do sinal em Libras: ")

    alternativas = []
    for indice in range(1, TOTAL_ALTERNATIVAS + 1):
        texto = _ler_texto_obrigatorio(f"Alternativa {indice}: ")
        alternativas.append(texto)

    print("Alternativas cadastradas:")
    for indice, texto in enumerate(alternativas, start=1):
        print(f"  {indice}. {texto}")

    resposta = (
        _ler_inteiro(
            f"Número da alternativa correta (1 a {TOTAL_ALTERNATIVAS}): ",
            minimo=1,
            maximo=TOTAL_ALTERNATIVAS,
        )
        - 1
    )

    desafios = consultar_db(CAMINHO_DB, CHAVE)
    desafios.append(
        {
            "id": _proximo_id(desafios),
            "trilha_id": trilha_id,
            "sinal": sinal,
            "alternativas": alternativas,
            "resposta": resposta,
        }
    )
    salvar_db(CAMINHO_DB, CHAVE, desafios)
    print("Desafio cadastrado com sucesso.")


def listar_desafios():
    desafios = consultar_db(CAMINHO_DB, CHAVE)
    print("\nDesafios cadastrados")
    if not desafios:
        print("Nenhum desafio cadastrado.")
        return desafios

    for desafio in desafios:
        alternativas = desafio.get("alternativas", [])
        indice_correto = desafio.get("resposta", 0)
        texto_correto = (
            alternativas[indice_correto]
            if 0 <= indice_correto < len(alternativas)
            else "Inválida"
        )
        print(
            f"ID: {desafio['id']} | Trilha: {desafio['trilha_id']} | "
            f"Sinal: {desafio['sinal']}"
        )
        for numero, texto in enumerate(alternativas, start=1):
            print(f"  {numero}. {texto}")
        print(f"  Resposta correta: {indice_correto + 1}. {texto_correto}")
    return desafios


def atualizar_desafio():
    desafios = consultar_db(CAMINHO_DB, CHAVE)
    try:
        desafio_id = int(input("ID do desafio que deseja atualizar: "))
    except ValueError:
        print("ID inválido.")
        return

    desafio = next((item for item in desafios if item.get("id") == desafio_id), None)
    if desafio is None:
        print("Desafio não encontrado.")
        return

    print("Deixe em branco para manter o valor atual.")
    nova_trilha = input(f"ID da trilha [{desafio['trilha_id']}]: ").strip()
    if nova_trilha:
        trilhas = consultar_db(CAMINHO_TRILHA, CHAVE_TRILHA)
        trilha_ids = {trilha["id"] for trilha in trilhas}
        try:
            trilha_id = int(nova_trilha)
            if trilha_id not in trilha_ids:
                raise ValueError
            desafio["trilha_id"] = trilha_id
        except ValueError:
            print("Trilha inválida; a trilha atual foi mantida.")

    novo_sinal = input(f"Sinal [{desafio['sinal']}]: ").strip()
    if novo_sinal:
        desafio["sinal"] = novo_sinal

    alternativas = list(desafio.get("alternativas", []))
    for indice, texto_atual in enumerate(alternativas):
        novo_texto = input(f"Alternativa {indice + 1} [{texto_atual}]: ").strip()
        if novo_texto:
            alternativas[indice] = novo_texto
    desafio["alternativas"] = alternativas

    print("Alternativas atuais:")
    for numero, texto in enumerate(alternativas, start=1):
        print(f"  {numero}. {texto}")
    nova_resposta = input(
        f"Número da alternativa correta [{desafio['resposta'] + 1}] (Enter mantém): "
    ).strip()
    if nova_resposta:
        try:
            numero_resposta = int(nova_resposta)
            if numero_resposta < 1 or numero_resposta > len(alternativas):
                raise ValueError
            desafio["resposta"] = numero_resposta - 1
        except ValueError:
            print("Alternativa inválida; a resposta atual foi mantida.")

    salvar_db(CAMINHO_DB, CHAVE, desafios)
    print("Desafio atualizado com sucesso.")


def deletar_desafio():
    desafios = consultar_db(CAMINHO_DB, CHAVE)
    try:
        desafio_id = int(input("ID do desafio que deseja remover: "))
    except ValueError:
        print("ID inválido.")
        return

    atualizados = [item for item in desafios if item.get("id") != desafio_id]
    if len(atualizados) == len(desafios):
        print("Desafio não encontrado.")
        return

    salvar_db(CAMINHO_DB, CHAVE, atualizados)
    print("Desafio removido com sucesso.")


def _registrar_resultado_quiz(usuario, trilha_id, pontos, streak):
    """Salva a pontuação e o streak no progresso do usuário para a trilha."""
    progressos = consultar_db(CAMINHO_PROGRESSO, CHAVE_PROGRESSO)
    registro = next(
        (
            item
            for item in progressos
            if item.get("usuario_id") == usuario["id"]
            and item.get("trilha_id") == trilha_id
        ),
        None,
    )

    if registro is not None:
        registro["pontuacao_quiz"] = registro.get("pontuacao_quiz", 0) + pontos
        registro["streak_dias"] = streak
    else:
        progressos.append(
            {
                "id": _proximo_id(progressos),
                "usuario_id": usuario["id"],
                "trilha_id": trilha_id,
                "setor": usuario.get("empresa_escola") or "Geral",
                "pontuacao_quiz": pontos,
                "streak_dias": streak,
                "percentual_concluido": 0,
                "certificado_emitido": False,
            }
        )

    salvar_db(CAMINHO_PROGRESSO, CHAVE_PROGRESSO, progressos)


def jogar_quiz():
    print("\nUsuários disponíveis")
    usuarios = listar_usuarios()
    print("\nTrilhas disponíveis")
    trilhas = listar_trilhas()
    if not usuarios or not trilhas:
        print("Cadastre pelo menos um usuário e uma trilha antes de jogar o quiz.")
        return

    usuarios_por_id = {usuario["id"]: usuario for usuario in usuarios}
    trilhas_por_id = {trilha["id"]: trilha for trilha in trilhas}

    while True:
        usuario_id = _ler_inteiro("ID do usuário: ", minimo=1)
        if usuario_id in usuarios_por_id:
            break
        print("Usuário não encontrado.")

    while True:
        trilha_id = _ler_inteiro("ID da trilha: ", minimo=1)
        if trilha_id in trilhas_por_id:
            break
        print("Trilha não encontrada.")

    desafios = consultar_db(CAMINHO_DB, CHAVE)
    perguntas_trilha = [
        item for item in desafios if item.get("trilha_id") == trilha_id
    ]
    if not perguntas_trilha:
        print("Não há perguntas cadastradas para esta trilha.")
        return

    quantidade = min(MAX_PERGUNTAS_QUIZ, len(perguntas_trilha))
    sorteadas = random.sample(perguntas_trilha, quantidade)

    usuario = usuarios_por_id[usuario_id]
    trilha = trilhas_por_id[trilha_id]
    print(f"\n=== Quiz em Libras: {trilha['titulo']} ===")
    print(f"Jogador: {usuario['nome']} | Perguntas: {quantidade}")

    pontos = 0
    streak = 0
    acertos = 0

    for numero, pergunta in enumerate(sorteadas, start=1):
        print(f"\nPergunta {numero}/{quantidade}")
        print(f"Sinal: {pergunta['sinal']}")
        alternativas = pergunta.get("alternativas", [])
        for indice, texto in enumerate(alternativas, start=1):
            print(f"  {indice}. {texto}")

        escolha = _ler_inteiro(
            f"Sua resposta (1 a {len(alternativas)}): ",
            minimo=1,
            maximo=len(alternativas),
        )
        indice_correto = pergunta["resposta"]
        if escolha - 1 == indice_correto:
            pontos += PONTOS_POR_ACERTO
            streak += 1
            acertos += 1
            print(f"Acertou! +{PONTOS_POR_ACERTO} pontos | Streak: {streak}")
        else:
            streak = 0
            texto_correto = alternativas[indice_correto]
            print(
                f"Errou! Resposta correta: {indice_correto + 1}. {texto_correto} "
                "| Streak zerado."
            )

    print("\n=== Resultado do Quiz ===")
    print(f"Acertos: {acertos}/{quantidade}")
    print(f"Pontuação obtida: {pontos} pontos")
    print(f"Streak final: {streak}")

    _registrar_resultado_quiz(usuario, trilha_id, pontos, streak)
    print("Resultado salvo no progresso do usuário.")


def ranking():
    usuarios = consultar_db(CAMINHO_USUARIO, CHAVE_USUARIO)
    progressos = consultar_db(CAMINHO_PROGRESSO, CHAVE_PROGRESSO)

    print("\n=== Ranking de Pontuação nos Quizzes ===")
    if not usuarios:
        print("Nenhum usuário cadastrado.")
        return []

    pontuacoes = {}
    for progresso in progressos:
        usuario_id = progresso.get("usuario_id")
        pontuacoes[usuario_id] = pontuacoes.get(usuario_id, 0) + progresso.get(
            "pontuacao_quiz", 0
        )

    classificacao = []
    for usuario in usuarios:
        total_pontos = pontuacoes.get(usuario["id"], 0)
        classificacao.append((usuario["nome"], usuario["perfil"], total_pontos))

    ordenados = sorted(classificacao, key=lambda item: item[2], reverse=True)
    for posicao, (nome, perfil, pontos) in enumerate(ordenados, start=1):
        print(f"{posicao}º lugar: {nome} ({perfil}) — {pontos} pontos")
    return ordenados
