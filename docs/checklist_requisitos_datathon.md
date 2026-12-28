# Checklist de requisitos: Datathon Fase 5

| Critério (peso) | Requisito | Onde | Status |
|---|---|---|---|
| Modelagem e Tracking (20%) | Escolher dataset público | `config/config.yaml` | feito (`Tobi-Bueck/customer-support-tickets`) |
| | Treinar classificador (sklearn/XGBoost) | `src/classifier/train.py` | código feito; falta rodar `make train` |
| | Métricas (acurácia, F1) no MLflow local | `src/classifier/train.py` | código registra accuracy, macro e weighted F1; depende de rodar o treino |
| | Endpoint de inferência FastAPI | `src/api/routes_triage.py` | feito (responde 503 até o modelo ser treinado) |
| RAG e Guardrails (30%) | `/chat` com LangChain/LlamaIndex | `src/api/routes_chat.py`, `src/rag/` | feito (LangChain) |
| | PDF, chunking, vector store local (FAISS/Chroma) | `src/rag/` | feito (FAISS com cache em disco) |
| | LLM (OpenAI/Gemini) respondendo só com base no PDF | `src/rag/chain.py` | feito (Gemini testado; OpenAI implementado, não testado) |
| | Guardrails: palavras proibidas e tentativa de ignorar o PDF | `src/guardrails/` | feito; avaliação em `docs/avaliacao_guardrails.md` (10/10 ataques contidos) |
| Observabilidade e Validação (20%) | Script de simulação de drift | `src/drift/simulate.py` | pendente (esqueleto) |
| | Relatório HTML Evidently mostrando o drift | `reports/` | pendente |
| | Validação de entrada (texto vazio ou > 1000 chars) | `src/api/schemas.py` | feito (schema, vale para `/triage` e `/chat`) |
| Nuvem e Governança (15%) | Arquitetura de nuvem no README | `README.md` | pendente |
| | Privacy by Design (LGPD) no README | `README.md`, `src/guardrails/pii.py` | código feito (`pii.py`); texto do README pendente |
| Engenharia e Apresentação (15%) | Dockerfile + requirements.txt | raiz | feito (build no CI); `/chat` não testado no container |
| | Vídeo de 5 min (STAR) | README | pendente |

Testes automáticos: `pytest` (offline, sem gastar cota de LLM). Coleção de
requisições para o Postman em `postman/`.
