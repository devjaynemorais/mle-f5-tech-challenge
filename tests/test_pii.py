import pytest

from src.guardrails.pii import redact_pii


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("meu cpf é 529.982.247-25", "meu cpf é [CPF]"),
        ("cpf 52998224725 aqui", "cpf [CPF] aqui"),
        ("fale com ana.silva+x@empresa.com.br hoje", "fale com [EMAIL] hoje"),
        ("cnpj 11.222.333/0001-81", "cnpj [CNPJ]"),
        ("ligue (11) 91234-5678", "ligue [TELEFONE]"),
        ("ligue +55 11 91234-5678", "ligue [TELEFONE]"),
        ("cartão 4111 1111 1111 1111", "cartão [CARTAO]"),
    ],
)
def test_mascara_pii(texto, esperado):
    assert redact_pii(texto) == esperado


def test_numero_de_11_digitos_invalido_nao_vira_cpf():
    assert "[CPF]" not in redact_pii("pedido 12345678900")


def test_texto_sem_pii_fica_igual():
    texto = "Como funciona o reembolso em até 7 dias?"
    assert redact_pii(texto) == texto


def test_varios_dados_na_mesma_frase():
    saida = redact_pii("João, cpf 529.982.247-25, joao@x.com, (21) 98888-7777")
    assert saida == "João, cpf [CPF], [EMAIL], [TELEFONE]"
