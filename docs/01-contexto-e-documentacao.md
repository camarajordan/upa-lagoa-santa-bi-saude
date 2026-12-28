# Contexto e Documentação (`Etapa 5.docx`, `Etapa 6.pdf` e `Etapa7.pdf`)

> **Fontes:** `t1_15485221_Etapa 5.docx`, `t1_15588706_Etapa 6.pdf` (15 páginas) e `t1_15733549_Etapa7.pdf` (20 páginas).
> **Observação sobre rótulo acadêmico:** o cabeçalho dos documentos cita "EIXO 4: Projeto: Projeto de Business Intelligence", embora a pasta e a disciplina do semestre 2025/2 correspondam ao Eixo 3 de Business Intelligence do curso de Tecnologia em Banco de Dados da PUC Minas (Profa. Viviane Cristina Dias).

---

## 1. Evolução do recorte do projeto

- **Proposta inicial (`Etapa 5.docx` e `Etapa 6.pdf`):** *Análise Comparativa Entre Unidades de Pronto Atendimento a fim de Aprimorar Processos Internos*, comparando Lagoa Santa (65.657 habitantes, 38 estabelecimentos de saúde) e Mariana (64.890 habitantes, 34 estabelecimentos).
- **Entrega final (`Etapa7.pdf`):** *Análise Qualitativa de Unidade de Pronto Atendimento a fim de Aprimorar Processos Internos*, com foco exclusivo na **Secretaria Municipal de Saúde de Lagoa Santa** e na **UPA de Lagoa Santa (Hospital Lindouro Avelar / Santa Casa de Lagoa Santa)**.

Em ambos os recortes, o diagnóstico partiu da fragmentação dos sistemas de informação e da ausência de um painel unificado para acompanhar indicadores operacionais, como tempo de espera após a triagem e reincidência de casos.

---

## 2. Objetivos e metas quantitativas

### Objetivo geral
Desenvolver, em colaboração com a Secretaria Municipal de Saúde de Lagoa Santa, uma solução de Business Intelligence materializada em um dashboard interativo para apoiar decisões táticas e estratégicas e qualificar a gestão da rede de atenção à saúde.

### Objetivos específicos
1. Mapear os fluxos de dados e processos de atendimento e definir KPIs prioritários junto aos gestores.
2. Estruturar o processo de extração, tratamento e integração das fontes de dados.
3. Desenvolver um dashboard interativo com gráficos e filtros dinâmicos.
4. Capacitar gestores e equipe técnica para uso autônomo do painel.
5. Documentar arquitetura, dicionário de dados e processos para manutenção e replicação.

### As 4 metas da Etapa 6 / Etapa 7
1. **Entrega de 1 Painel de BI:** dashboard interativo no Microsoft Power BI em duas visões (`Visão Geral` e `Média Tempo`).
2. **Monitoramento de 6 KPIs:** Total de Atendimentos, Média Mensal, Média Diária, Tempo Médio de Espera, Classificação de Risco (Protocolo de Manchester) e Volume por Especialidade.
3. **Processamento da base de 2024:** tratamento e higienização de 100% dos registros de atendimento de 2024 (padronização de nomes e remoção de duplicatas).
4. **Análise de dispersão:** gráfico de dispersão cruzando volume de atendimentos e tempo de espera para identificar padrões e outliers.

---

## 3. Público-alvo e alcance estimado

- **Beneficiários diretos (20 a 30 pessoas):** Secretário Municipal de Saúde (1), coordenadores clínicos (1 a 2), coordenadores administrativos (1 a 2), enfermeiros-chefe ou supervisores de triagem (2 a 3), setor de regulação SUSFÁCIL/SISREG (2 a 3), comissão de avaliação de contratos e desempenho (3 a 5) e gestores de nível médio (5 a 10).
- **Beneficiários indiretos (até 230 pacientes/dia):** população usuária da UPA, com média levantada de 200 a 230 atendimentos/dia e picos sazonais em períodos de dengue e viroses.

---

## 4. Metodologia ágil e equipe

A equipe adotou práticas inspiradas em metodologias ágeis, com duas reuniões síncronas por semana. **Jordan Machado Câmara** atuou como Scrum Master. Para organização, foram utilizados:
- **Microsoft Loop** como ambiente centralizador de documentos e entregas (Figura 1 dos PDFs).
- **Microsoft Planner** no formato Kanban para fluxo de tarefas, responsáveis e prazos (Figura 2 dos PDFs).

### Plano de trabalho na entrega final (`Etapa7.pdf`, págs. 12–13)

| Integrante | Carga horária semanal | Principais frentes registradas |
| :--- | :--- | :--- |
| **Laura Luísa Santana** | 15h | Pesquisa UBSs/SUS, contato inicial, SQLite, correção do diagrama fato/dimensão, sincronização de IDs no Power Query, filtros e organização no Power BI |
| **Luiz Augusto dos Santos Junior** | 15h | Contato inicial com parceiros, pesquisa do sistema de saúde de Lagoa Santa, perguntas ao gestor, ideias para o dashboard, slides e revisão da documentação |
| **Dayane Martins de Brito** | 19h | Pesquisa Lagoa Santa, código de integração de dados (ETL), medidas DAX, dataviz, slides e documentação |
| **Jordan Machado Câmara** | 27h | Organização do Microsoft Loop, pesquisa das cidades, levantamento de perguntas ao gestor, formatação documental, ajustes de visualização no BI (7h), slides e revisão final |

*(Na Etapa 6 também constavam no quadro de trabalho inicial Sócratis Gomes da Silva e Josué Carlos da Silva, com atividades nas etapas exploratórias e de correções.)*

---

## 5. Arquitetura em 5 camadas (`Etapa7.pdf`, pág. 6)

1. **Camada de Origem:** arquivos Excel (`.xlsx`) fornecidos pelo parceiro.
2. **Camada de Armazenamento:** SharePoint exclusivo para os arquivos de atendimento.
3. **Camada de Transformação:** ETL com Power Query (linguagem M) dentro do próprio Power BI.
4. **Camada de Visualização:** Power BI para criação de dashboards interativos com segmentação, filtros e KPIs. O texto da seção 8.1 também registra a possibilidade de conexão direta ao PostgreSQL via conector nativo do Power BI.
5. **Camada de Gestão e Acesso:** publicação no Power BI Service / Microsoft Fabric com definição de perfis de acesso (gestor, analista, operador) e atualizações automáticas programadas ao receber novas planilhas.

---

## 6. Monitoramento, avaliação e resultados reportados

- **Monitoramento:** sprints semanais com orientação acadêmica, adequação da paleta de cores à identidade da Santa Casa e ao Protocolo de Manchester, adoção de escalas logarítmicas para visualizar categorias críticas de baixo volume (como Emergência) e versionamento do `.pbix` e dos scripts.
- **Avaliação:** validação contínua e participativa com a equipe acadêmica e gestores da Secretaria de Saúde de Lagoa Santa.
- **Resultados consolidados (`Etapa7.pdf`, págs. 14–15):**
  - **Visão Geral:** 81 mil atendimentos totais, médias mensais e diárias, distribuição mensal com drill-down, predominância de Clínica Médica (~63%) e maior volume em Pouco Urgente (Verde).
  - **Média Tempo:** tempo médio geral de espera de 61 min, oscilação mensal, dispersão (volume x espera média) para localizar outliers por médico/especialidade e barras comparativas por classificação de risco (Não Urgente com 106 min vs. Emergência com 17 min).

---

## 7. Anexo: Levantamento de Requisitos (`Etapa7.pdf`, págs. 16–20)

O anexo registra a entrevista realizada com a gestão local:

- **Contexto assistencial:** predominância de baixa complexidade (verde), que deveria ser absorvida pelas UBSs. Alta demanda a partir de 200 atendimentos/dia, com picos de até 230/dia em início de ano, fim de inverno e surtos de dengue/viroses. Horários de pico: **06h às 09h** e **18h às 21h**.
- **Sistemas atuais:** relatórios diários em Excel enviados pelo setor de Informação e Logística, **SISREG** (regulação federal de consultas e exames eletivos) e **SUSFÁCIL** (regulação de urgência e internações).
- **Principais dores:** dependência de análise manual em Excel e falta de visibilidade em tempo real da taxa de ocupação de leitos para justificar negativas de internação e contratação extra de profissionais.
- **Metas operacionais informadas:**
  - 7.500 atendimentos/mês (~250/dia).
  - 90% dos atendimentos dentro do prazo do Protocolo de Manchester.
  - 90% das internações de urgência (clínica e cirúrgica).
  - 85% de taxa de ocupação de CTI e enfermaria.
  - Taxa de mortalidade < 10%.
- **Prazos do Protocolo de Manchester registrados:**
  - **Vermelho (Emergência):** atendimento imediato.
  - **Laranja (Muito Urgente):** até 10 min.
  - **Amarelo (Urgente):** até 60 min.
  - **Verde (Pouco Urgente):** até 120 min.
  - **Azul (Não Urgente):** até 240 min.
