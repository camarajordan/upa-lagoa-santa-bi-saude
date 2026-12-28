# Saúde — BI Operacional da UPA de Lagoa Santa

> **Versão consolidada** (espelha o artigo publicado no `camarajordan.dev`, fiel à entrega de 2025/2).
> **Contexto:** Projeto extensionista acadêmico desenvolvido em equipe na PUC Minas (Tecnologia em Banco de Dados, Eixo 3, 2025/2).

---

## 1) Por que levar Business Intelligence para a rotina da UPA?

No semestre 2025/2, a disciplina extensionista da PUC Minas nos conectou à Secretaria Municipal de Saúde de Lagoa Santa. O diagnóstico inicial mostrou que os dados operacionais já existiam, mas dependiam de planilhas diárias em Excel enviadas pelo setor de Informação e Logística, o que dificultava acompanhar filas, picos de demanda e a priorização do Protocolo de Manchester.

A proposta inicial nasceu comparando duas unidades (Lagoa Santa e Mariana), mas a entrega final concentrou o ETL e o painel na UPA de Lagoa Santa (Hospital Lindouro Avelar) sobre a base de 2024 (~81 mil atendimentos). Taxa de ocupação de leitos em tempo real e controle de negativas de internação ficaram fora desta versão.

> **Imagem (largura total):** `assets/eixo3-saude-dashboard-visao-geral.png` (Página 1 — Visão Geral, extraída de `Etapa7.pdf`, pág. 14)

---

## 2) Do levantamento de requisitos ao Star Schema de atendimentos

*(Layout 2 colunas: texto e diagrama à esquerda, schema DBDesignerWeb real à direita.)*

Na conversa com a gestão local, mapeamos o fluxo da porta de entrada até a alta e as metas da unidade: 7.500 atendimentos por mês, 90% dentro do prazo do Protocolo de Manchester e picos entre 200 e 230 pacientes por dia (sobretudo das 06h às 09h e das 18h às 21h).

No DBDesignerWeb, o modelo evoluiu do rascunho inicial da Etapa 4 (`fato_atendimentos` com cinco dimensões) para o Star Schema consolidado no relatório final, com `f_metricas` conectada a `d_atendimentos`, `d_calendario`, `d_medicos`, `d_classificacao`, `d_CID` e `d_paciente`.

> **Diagrama (coluna esquerda):** `assets/eixo3-saude-star-schema.jpg` (Figura 4 do relatório final)

```text
dim_classificacao_risco {
  id_classificacao int pk
  nivel varchar(20)
  cor varchar(20)
  prioridade int
}

dim_tempo {
  id_tempo int pk
  ano integer
  mes integer
  semana integer
  dia integer
  hora integer
}

fato_atendimentos {
  id_tipo_atendimento integer >* dim_tipo_atendimento.id_tipo_atendimento
  id_classificacao integer >* dim_classificacao_risco.id_classificacao
  id_tempo integer >* dim_tempo.id_tempo
  id_faixa_etaria integer >* dim_faixa_etaria.id_faixa_etaria
  id_nivel_atencao integer >* dim_nivel_atencao.id_nivel_atencao
  tempo_espera_minutos decimal
  tempo_internacao_horas decimal
  quantidade_atendimentos integer
  mortalidade int
}
```

---

## 3) ETL em Power Query M: do SharePoint ao grão de diagnóstico

*(Layout 2 colunas: texto e lista à esquerda, script Power Query M real à direita.)*

As planilhas `.xlsx` de atendimento chegavam em uma pasta compartilhada no SharePoint da equipe. Para evitar consolidação manual, escrevemos um script em linguagem M direto no Power Query:

- **Extração automatizada:** conexão via `SharePoint.Files`, filtro pela pasta `f_atendimentos` e combinação das abas `"Planilha"` com `Table.Combine`.
- **Padronização de datas e textos:** troca de `.` por `/` nos seis campos de data e limpeza de caracteres ocultos com `Text.Clean` e `Text.Trim`.
- **Expansão de CIDs e protocolo:** divisão de múltiplos códigos CID na mesma célula em linhas separadas e separação de `CID` e `Protocolo Manchester` em código e descrição.
- **Privacidade e enxugamento:** remoção de colunas desnecessárias ou sensíveis (como nome do paciente e dados de transporte) antes do carregamento.

```powerquery
let
  SiteURL = "https://sgapucminasbr.sharepoint.com/sites/team_sga_2419_2025_2_8562101",
  Fonte = SharePoint.Files(SiteURL, [ApiVersion = 15]),
  CaminhoPasta = Table.SelectRows(Fonte, each Text.Contains([Folder Path], "f_atendimentos")),
  SomenteExcel = Table.SelectRows(CaminhoPasta, each Text.EndsWith([Name], ".xlsx")),
  ...
  #"Valor Substituído" = Table.ReplaceValue(
    CombinaTudo, ".", "/", Replacer.ReplaceText,
    {"Data Senha", "Data Triagem", "Data.Nasc.", "Data Recepcao", "DataMedico", "Data Alta"}
  ),
  #"CID Expandido" = Table.ExpandListColumn(...)
```

---

## 4) Duas páginas no Power BI: volume, Manchester e dispersão de espera

*(Layout 2 colunas: texto e lista à esquerda, código DAX real à direita; imagem em largura total abaixo.)*

O arquivo `Lagoa Santa Final.pbix` (1280 x 720) usa o tema `SantaCasa_Distinct_Green`, cores do Protocolo de Manchester, filtros laterais (`Class. de Risco`, `Especialidade`, `Médico` e período) e botão `Limpar Filtros`:

- **Visão Geral:** reúne os cartões principais (81 mil atendimentos, 6,72 mil/mês, 110/dia e 61 min de espera média), colunas mensais (pico em março com 7.714), rosca por especialidade (Clínica Médica com 62,72%) e barras horizontais em escala logarítmica para mostrar 113 emergências ao lado de 52.338 casos pouco urgentes.
- **Média Tempo:** acompanha a queda da espera média de 87 min em janeiro para 49 min em outubro, barras por classificação confirmando a priorização (14 min em Muito Urgente e 17 min em Emergência contra 70 min em Pouco Urgente e 106 min em Não Urgente) e dispersão em dupla escala logarítmica para localizar outliers por médico e especialidade.
- **Medidas e DAX Query View:** as métricas ficam centralizadas na tabela `#Medidas`, apoiadas por consultas DAX que perfilaram contagem, nulos, média, mediana, desvio padrão e quartis de espera e atendimento.

```dax
DEFINE
  MEASURE '#Medidas'[Média de Tempo de Espera (mm)] =
    AVERAGE(f_metricas[TEMPO DE ESPERA (mm)])

EVALUATE
  SUMMARIZECOLUMNS(
    "Média de Tempo de Espera (mm)", [Média de Tempo de Espera (mm)]
  )
```

> **Imagem (largura total):** `assets/eixo3-saude-dashboard-media-tempo.png` (Página 2 — Média Tempo, extraída de `Etapa7.pdf`, pág. 14)

---

## 5) Próximos passos

A entrega original de 2025/2 está preservada aqui como foi construída. A partir do levantamento com a gestão de Lagoa Santa, a evolução natural do projeto envolve:

- Integrar taxa de ocupação de leitos e negativas de internação com dados de SUSFÁCIL e SISREG.
- Evoluir das planilhas no SharePoint para uma base estruturada (conector PostgreSQL previsto na arquitetura) com atualização agendada e perfis de acesso no Power BI Service / Microsoft Fabric.
- Expandir a visão comparativa para outras unidades e acompanhar de forma contínua a meta de 90% dos atendimentos dentro dos prazos do Protocolo de Manchester.

> **Embed Power BI (espaço reservado):** reservado para futuro embed sob demanda via *Publish to web* (Microsoft 365 E5 Developer) com base anonimizada/sintética.
