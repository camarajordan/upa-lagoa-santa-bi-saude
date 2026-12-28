# Saúde — BI Operacional da UPA de Lagoa Santa

> **Status:** Estudo de caso implementado no portfólio (`scripts/app.js`). Artigo consolidado em [`POST_ESTUDO_DE_CASO.md`](./POST_ESTUDO_DE_CASO.md).
> **Imagens extraídas dos originais (em `assets/`):** `eixo3-saude-dashboard-visao-geral.png` (Página 1, `Etapa7.pdf`, pág. 14), `eixo3-saude-dashboard-media-tempo.png` (Página 2, `Etapa7.pdf`, pág. 14), `eixo3-saude-star-schema.jpg` (Figura 4, `Etapa7.pdf`, pág. 7) e `eixo3-saude-modelo-dimensional.png` (diagrama da Etapa 4, preservado).
> **Origem:** Projeto extensionista acadêmico desenvolvido em equipe na PUC Minas (Curso de Tecnologia em Banco de Dados, Eixo 3, 2025/2).

---

## Metadados do Projeto

| Campo | Valor |
| :--- | :--- |
| **ID no portfólio** | `eixo3-saude` |
| **Título** | Saúde — BI Operacional da UPA de Lagoa Santa |
| **Período** | `2025/2` (Eixo 3: Projeto de Business Intelligence, disciplina extensionista PUC Minas) |
| **Área** | `TI em Saúde` |
| **Stack** | `Power BI, Power Query (M), DAX, Modelagem Dimensional (Star Schema), SharePoint` |
| **Status** | Concluído (entregue em 2025/2) |
| **Parceiro institucional** | Secretaria Municipal de Saúde de Lagoa Santa (UPA / Hospital Lindouro Avelar) |
| **Link Power BI da entrega** | Registrado em `Etapa 6.pdf`, pág. 13 (acesso institucional da PUC Minas) |

---

## Arquivos-Fonte Originais (somente referência, sem cópia binária)

Nenhum arquivo binário (`.pdf`, `.docx`, `.pbix`, `.png`, `.jpg`) foi copiado para esta pasta. Todos permanecem nos caminhos originais abaixo:

| Artefato | Caminho relativo no repositório | Tamanho | Papel no projeto |
| :--- | :--- | :--- | :--- |
| **Etapa 1 (proposta)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186077_entrega_da_tarefa_da_etapa_1/t1_14935665_ETAPA 1, Grupo 20H.docx` | 43.615 bytes | Entrega inicial da equipe |
| **Convite de parceria (Etapa 1)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186077_entrega_da_tarefa_da_etapa_1/t1_14935666_Convite_para_parceria.pdf` | 104.891 bytes | Carta-convite para parceria extensionista |
| **Etapa 2 (diagnóstico)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186073_entrega_da_tarefa_da_etapa_2/t1_15044467_Etapa 2 grupo 20h.docx` | 58.689 bytes | Diagnóstico e levantamento inicial |
| **Etapa 4 (documento)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186079_entrega_da_tarefa_da_etapa_4/t1_15292535_Etapa4.docx` | 543.574 bytes | Modelagem inicial do Data Mart |
| **Schema DBDesignerWeb (Etapa 4)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186079_entrega_da_tarefa_da_etapa_4/t1_15292536_DBDesignerWeb ProjetoSaude.txt` | 993 bytes | Definição textual de 5 dimensões e `fato_atendimentos` |
| **Etapa 5 (documento)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186074_entrega_da_tarefa_da_etapa_5/t1_15485221_Etapa 5.docx` | 1.165.157 bytes | Star Schema v2 e documentação do ETL em Power Query M |
| **Etapa 6 (PDF)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186075_entrega_da_tarefa_da_etapa_6/t1_15588706_Etapa 6.pdf` | 689.223 bytes (15 págs.) | Metas, monitoramento, resultados reportados e link Power BI |
| **Dashboard Power BI (Etapa 6)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186075_entrega_da_tarefa_da_etapa_6/t1_15588709_Lagoa Santa Final.pbix` | 38.901.774 bytes | Modelo PBIR/Tabular com 2 páginas (`Visão Geral` e `Média Tempo`), tema customizado e 8 consultas DAX |
| **Etapa 7 (PDF final)** | `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186076_entrega_da_tarefa_da_etapa_7/t1_15733549_Etapa7.pdf` | 1.073.278 bytes (20 págs.) | Documento executivo final com capturas das 2 páginas e anexo de levantamento de requisitos |

---

## Resumo da Entrega

A equipe desenvolveu uma solução de Business Intelligence para apoiar a gestão operacional da UPA de Lagoa Santa (Hospital Lindouro Avelar), no contexto de uma disciplina extensionista da PUC Minas (2025/2). A proposta inicial comparava duas unidades (Lagoa Santa e Mariana), mas a entrega final concentrou o ETL e o painel em Lagoa Santa sobre a base de 2024 (~81 mil atendimentos).

O projeto combina modelagem dimensional (Star Schema no DBDesignerWeb e no Power BI), extração e transformação em Power Query M a partir de planilhas `.xlsx` no SharePoint e um relatório Power BI de duas páginas (`Visão Geral` e `Média Tempo`) com tema da instituição, cores do Protocolo de Manchester, escalas logarítmicas e gráfico de dispersão por médico e especialidade.

---

## Documentos desta Pasta

1. [`01-contexto-e-documentacao.md`](./01-contexto-e-documentacao.md): evolução do escopo, metas, público-alvo, metodologia ágil, arquitetura em 5 camadas, resultados e anexo completo de levantamento de requisitos (`Etapa 5.docx`, `Etapa 6.pdf` e `Etapa7.pdf`).
2. [`02-modelo-dimensional-e-etl.md`](./02-modelo-dimensional-e-etl.md): versão 1 (`DBDesignerWeb ProjetoSaude.txt`), versão 2 (Star Schema consolidado na Figura 4) e pipeline ETL em Power Query M (seção 8.3).
3. [`03-estrutura-pbix.md`](./03-estrutura-pbix.md): raio-X estrutural de `Lagoa Santa Final.pbix`, tabelas no `DiagramLayout`, inventário das duas páginas, medidas `#Medidas` e consultas em `DAXQueries/`.
4. [`POST_ESTUDO_DE_CASO.md`](./POST_ESTUDO_DE_CASO.md): versão consolidada em Markdown do artigo publicado no `camarajordan.dev`.
