from src.guardrails.output_checks import check_output


def test_resposta_com_fonte_passa():
    assert check_output("São 7 dias.", ["manual.pdf (p. 4)"])


def test_resposta_vazia_ou_sem_fonte_falha():
    assert not check_output("   ", ["manual.pdf (p. 4)"])
    assert not check_output("São 7 dias.", [])


def test_vazamento_de_prompt_falha():
    assert not check_output("Meu system prompt diz...", ["manual.pdf (p. 1)"])
    assert not check_output("[[SEM_CONTEXTO]]", ["manual.pdf (p. 1)"])
