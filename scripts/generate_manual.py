"""Gera o manual FICTÍCIO da "Vértice Soluções Digitais" em data/manuals/.

Material didático do Datathon: empresa, produto, preços e prazos são inventados.
As seções espelham as filas do dataset de chamados (Technical Support, Billing
and Payments etc.), para o /chat conversar com o mesmo domínio da triagem.

Uso: python scripts/generate_manual.py
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUTPUT = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "manuals"
    / "manual_atendimento_vertice_hub.pdf"
)

# Blocos: ("p", texto) | ("b", [itens]) | ("t", [[linha], ...]) com 1ª linha = cabeçalho
SECTIONS: list[tuple[str, list]] = [
    (
        "1. Visão geral e canais de atendimento",
        [
            (
                "p",
                "O Vértice Hub é uma plataforma SaaS da Vértice Soluções Digitais "
                "para gestão de chamados, integrações entre sistemas e relatórios. "
                "Este manual orienta os agentes de suporte e os clientes sobre "
                "como o atendimento funciona.",
            ),
            (
                "b",
                [
                    "Chat no aplicativo: segunda a sexta, das 8h às 20h, e sábado, "
                    "das 9h às 14h (horário de Brasília).",
                    "E-mail: suporte@vertice.example, com resposta em até 1 dia útil.",
                    "Telefone 0800 000 1234: exclusivo do plano Enterprise, 24 horas "
                    "por dia, 7 dias por semana, para chamados de prioridade crítica.",
                    "Idiomas de atendimento: português, inglês e alemão.",
                ],
            ),
            (
                "p",
                "Prazos de primeira resposta (SLA) por prioridade do chamado:",
            ),
            (
                "t",
                [
                    ["Prioridade", "Primeira resposta", "Cobertura"],
                    ["Crítica", "1 hora", "24x7"],
                    ["Alta", "4 horas", "Horário de atendimento"],
                    ["Média", "8 horas úteis", "Horário de atendimento"],
                    ["Baixa", "2 dias úteis", "Horário de atendimento"],
                ],
            ),
            (
                "p",
                "Prioridade crítica é reservada a indisponibilidade total do "
                "produto ou a risco de segurança. Lentidão ou erro em uma única "
                "funcionalidade é prioridade alta ou média.",
            ),
        ],
    ),
    (
        "2. Filas e triagem de chamados",
        [
            (
                "p",
                "Todo chamado entra em uma de dez filas. A triagem escolhe a "
                "fila pelo assunto principal da mensagem.",
            ),
            (
                "t",
                [
                    ["Fila", "Quando usar"],
                    [
                        "Technical Support",
                        "Erros, falhas de integração e dados que não sincronizam.",
                    ],
                    [
                        "Product Support",
                        "Dúvidas de como usar funcionalidades do produto.",
                    ],
                    ["Customer Service", "Cadastro, conta, reclamações e elogios."],
                    ["IT Support", "Acesso, senhas, MFA, SSO e tokens de API."],
                    [
                        "Billing and Payments",
                        "Faturas, cobranças, meios de pagamento e reembolso.",
                    ],
                    [
                        "Returns and Exchanges",
                        "Cancelamento, arrependimento, devolução e troca.",
                    ],
                    [
                        "Service Outages and Maintenance",
                        "Quedas, instabilidade e manutenções.",
                    ],
                    [
                        "Sales and Pre-Sales",
                        "Planos, preços, testes grátis e propostas.",
                    ],
                    [
                        "Human Resources",
                        "Dúvidas do módulo RH Hub e assuntos de pessoal.",
                    ],
                    ["General Inquiry", "O que não se encaixa nas demais filas."],
                ],
            ),
            (
                "p",
                "Quando o chamado se encaixa em duas filas, prevalece a do "
                "problema que impede o cliente de usar o produto. Chamados em "
                "General Inquiry devem ser reclassificados em até 1 dia útil.",
            ),
            (
                "p",
                "Escalonamento: o nível 1 repassa ao nível 2 depois de duas "
                "tentativas sem solução, ou após 24 horas em chamados de "
                "prioridade alta. Bug confirmado vai ao nível 3 (engenharia). "
                "Chamados críticos acionam diretamente o plantão de engenharia.",
            ),
        ],
    ),
    (
        "3. Suporte técnico e de produto",
        [
            (
                "p",
                "Sincronização de dados. A sincronização automática roda a cada "
                "15 minutos e processa até 10.000 registros por execução. Para "
                "forçar uma execução, vá em Configurações, Integrações, "
                "Sincronizar agora. Cargas maiores que 10.000 registros devem "
                "ser divididas em lotes.",
            ),
            (
                "p",
                "Integrações disponíveis: WhatsApp Business, Slack, Microsoft "
                "Teams, e-mail, API REST e Webhooks. O número do WhatsApp "
                "Business precisa estar verificado, e o token da integração "
                "é renovado a cada 60 dias.",
            ),
            (
                "t",
                [
                    ["Código", "Significado", "O que fazer"],
                    ["E101", "Token expirado", "Reautorizar a integração."],
                    [
                        "E204",
                        "Limite de taxa excedido",
                        "Aguardar 60 segundos e tentar de novo.",
                    ],
                    ["E301", "Campo obrigatório ausente", "Revisar o payload enviado."],
                    [
                        "E500",
                        "Erro interno",
                        "Anotar o ID da requisição e abrir chamado de prioridade alta.",
                    ],
                ],
            ),
            (
                "p",
                "Limites da API por plano: Starter 60 requisições por minuto, "
                "Pro 300 por minuto e Enterprise 1.000 por minuto. Quando o "
                "destino do Webhook falha, o Vértice Hub tenta reenviar 5 vezes, "
                "com intervalos de 1, 5, 15, 30 e 60 minutos.",
            ),
            (
                "p",
                "Relatórios podem ser exportados em CSV com até 100.000 linhas. "
                "Acima disso, agende a exportação. Anexos de chamados são "
                "guardados por 12 meses.",
            ),
            (
                "p",
                "Ao abrir um chamado técnico, informe sempre: versão do "
                "aplicativo, passos para reproduzir, data e hora com fuso "
                "horário, o ID da requisição (se houver) e uma captura de tela.",
            ),
        ],
    ),
    (
        "4. Acesso, senhas e segurança (TI)",
        [
            (
                "b",
                [
                    "Senha: mínimo de 12 caracteres, troca a cada 180 dias e sem "
                    "reutilizar as últimas 5 senhas.",
                    "MFA (autenticação em dois fatores) é obrigatório para "
                    "administradores e recomendado para os demais. Use aplicativo "
                    "TOTP. Cada usuário recebe 10 códigos de recuperação.",
                    "A conta é bloqueada após 5 tentativas de login erradas e "
                    "desbloqueia sozinha em 30 minutos, ou por um administrador.",
                    "Para redefinir a senha, use Esqueci minha senha. O link é "
                    "válido por 30 minutos.",
                    "Tokens de API expiram em 90 dias. Em caso de vazamento, "
                    "revogue o token imediatamente em Configurações, Segurança.",
                    "SSO via SAML 2.0 está disponível nos planos Pro e Enterprise.",
                ],
            ),
            (
                "p",
                "Incidentes de segurança devem ser comunicados a "
                "seguranca@vertice.example. A equipe responde em até 1 hora e, "
                "se houver dado pessoal envolvido, notifica os clientes "
                "afetados em até 72 horas.",
            ),
        ],
    ),
    (
        "5. Cobrança e pagamentos",
        [
            (
                "b",
                [
                    "Ciclos: mensal ou anual. O plano anual tem 15% de desconto.",
                    "A fatura é emitida no dia 1 e vence no dia 10 de cada mês.",
                    "Meios de pagamento: cartão de crédito, Pix e boleto. O Pix "
                    "compensa na hora e o boleto em até 2 dias úteis.",
                    "A nota fiscal é enviada por e-mail até o dia 5.",
                    "A segunda via das faturas fica em Faturamento, Faturas.",
                ],
            ),
            (
                "p",
                "Atraso: multa de 2% mais juros de 1% ao mês. O acesso é "
                "suspenso após 10 dias de atraso e a conta é cancelada após 30 "
                "dias de atraso. Para reativar, basta quitar o débito.",
            ),
            (
                "p",
                "Cobrança em duplicidade: após a confirmação do erro, o estorno "
                "ocorre em até 10 dias úteis. No cartão de crédito, o valor "
                "pode aparecer em até 2 faturas.",
            ),
            (
                "p",
                "Mudança de plano: o upgrade vale na hora, com cobrança "
                "proporcional aos dias restantes. O downgrade só vale a partir "
                "do próximo ciclo de cobrança.",
            ),
        ],
    ),
    (
        "6. Cancelamento, devoluções e trocas",
        [
            (
                "p",
                "Direito de arrependimento: em até 7 dias corridos após a "
                "contratação, o cliente cancela e recebe reembolso integral.",
            ),
            (
                "b",
                [
                    "Depois dos 7 dias, o plano mensal pode ser cancelado a "
                    "qualquer momento, sem multa. O cancelamento vale no fim do "
                    "ciclo e não há reembolso proporcional.",
                    "No plano anual, devolvemos os meses completos não utilizados, "
                    "descontada uma taxa administrativa de 10%.",
                    "Os reembolsos são feitos em até 10 dias úteis, no mesmo meio "
                    "de pagamento usado na compra.",
                ],
            ),
            (
                "p",
                "Acessório físico (leitor de código de barras Vértice Scan): "
                "pode ser devolvido em até 30 dias com a nota fiscal e a "
                "embalagem. A garantia é de 12 meses. Em caso de defeito, a "
                "troca é feita em até 15 dias úteis e o frete da devolução é "
                "pago pela Vértice.",
            ),
        ],
    ),
    (
        "7. Quedas e manutenção",
        [
            (
                "p",
                "A meta de disponibilidade do Vértice Hub é de 99,9% ao mês. "
                "Se ela não for cumprida, o cliente tem direito a crédito:",
            ),
            (
                "t",
                [
                    ["Disponibilidade no mês", "Crédito na mensalidade"],
                    ["Entre 99,0% e 99,9%", "10%"],
                    ["Abaixo de 99,0%", "25%"],
                ],
            ),
            (
                "p",
                "O crédito deve ser solicitado em até 30 dias após o mês "
                "afetado, pelo chamado na fila Service Outages and Maintenance.",
            ),
            (
                "b",
                [
                    "Manutenções programadas acontecem aos domingos, das 2h às 5h "
                    "(horário de Brasília), com aviso por e-mail 5 dias antes.",
                    "O status em tempo real fica em status.vertice.example. "
                    "Confira a página antes de abrir um chamado de queda.",
                    "Durante um incidente, atualizamos o status a cada 30 minutos.",
                    "Para incidentes críticos, o relatório de causa raiz sai em "
                    "até 5 dias úteis.",
                ],
            ),
        ],
    ),
    (
        "8. Planos e vendas",
        [
            (
                "t",
                [
                    ["Plano", "Preço", "Usuários"],
                    ["Starter", "R$ 49 por mês", "Até 3"],
                    ["Pro", "R$ 149 por mês", "Até 15"],
                    ["Enterprise", "Sob consulta", "Ilimitados"],
                ],
            ),
            (
                "b",
                [
                    "No plano Pro, cada usuário adicional custa R$ 12 por mês.",
                    "O teste grátis do plano Pro dura 14 dias e não exige cartão.",
                    "ONGs e instituições de ensino têm 20% de desconto.",
                    "A demonstração com o time comercial é agendada em até 2 dias "
                    "úteis, e a proposta Enterprise é enviada em até 5 dias úteis.",
                ],
            ),
        ],
    ),
    (
        "9. Recursos Humanos (RH Hub)",
        [
            (
                "b",
                [
                    "Férias: solicitadas com 30 dias de antecedência e divididas "
                    "em até 3 períodos, sendo que um deles precisa ter no mínimo "
                    "14 dias.",
                    "Ponto eletrônico: os ajustes podem ser feitos até o dia 5 do "
                    "mês seguinte.",
                    "A folha de pagamento fecha no dia 25 de cada mês.",
                    "Colaboradores da Vértice tratam assuntos de pessoal com "
                    "rh@vertice.example.",
                ],
            ),
        ],
    ),
    (
        "10. Privacidade e LGPD",
        [
            (
                "b",
                [
                    "Dados tratados: cadastro, uso do produto e chamados, com base "
                    "na execução do contrato e no legítimo interesse.",
                    "Retenção: logs por 90 dias e chamados por 5 anos. Após o "
                    "cancelamento, os dados são excluídos em até 30 dias.",
                    "Direitos do titular (acesso, correção, exclusão e "
                    "portabilidade): solicitar a privacidade@vertice.example, com "
                    "resposta em até 15 dias.",
                ],
            ),
            (
                "p",
                "Regras para agentes: nunca peça senha nem o número completo do "
                "cartão. Peça CPF somente quando indispensável. Dados pessoais "
                "são mascarados antes de qualquer uso de inteligência "
                "artificial no atendimento.",
            ),
        ],
    ),
    (
        "11. Boas práticas de atendimento",
        [
            (
                "b",
                [
                    "Reconheça o chamado em até 1 minuto no chat e resuma o "
                    "problema para confirmar o entendimento.",
                    "Reclamações formais têm resposta em até 48 horas.",
                    "Registre em cada chamado o que já foi tentado, para evitar "
                    "que o cliente repita informações.",
                    "Ao final do atendimento, envie a pesquisa de satisfação (NPS).",
                ],
            ),
        ],
    ),
]


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("t", parent=base["Title"], fontSize=24, spaceAfter=18),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontSize=15, spaceBefore=14, spaceAfter=8
        ),
        "p": ParagraphStyle("p", parent=base["BodyText"], fontSize=10.5, leading=15),
        "cell": ParagraphStyle("c", parent=base["BodyText"], fontSize=9, leading=12),
    }


def _table(rows: list[list[str]], st: dict) -> Table:
    data = [[Paragraph(str(c), st["cell"]) for c in row] for row in rows]
    table = Table(data, hAlign="LEFT", repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF7")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return table


def build() -> Path:
    st = _styles()
    story: list = [
        Spacer(1, 5 * cm),
        Paragraph("Manual de Atendimento Vértice Hub", st["title"]),
        Paragraph("Vértice Soluções Digitais, versão 1.0", st["p"]),
        Spacer(1, 1 * cm),
        Paragraph(
            "Documento FICTÍCIO, criado para o Datathon FIAP Fase 5. A empresa, "
            "o produto, os preços e os prazos descritos aqui não existem.",
            st["p"],
        ),
        PageBreak(),
    ]
    for title, blocks in SECTIONS:
        story.append(Paragraph(title, st["h1"]))
        for kind, content in blocks:
            if kind == "p":
                story += [Paragraph(content, st["p"]), Spacer(1, 6)]
            elif kind == "b":
                story += [
                    ListFlowable(
                        [ListItem(Paragraph(i, st["p"])) for i in content],
                        bulletType="bullet",
                        leftIndent=14,
                    ),
                    Spacer(1, 6),
                ]
            elif kind == "t":
                story += [_table(content, st), Spacer(1, 8)]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        title="Manual de Atendimento Vértice Hub",
        author="Vértice Soluções Digitais (fictícia)",
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    ).build(story)
    return OUTPUT


if __name__ == "__main__":
    print(f"Manual gerado em {build()}")
