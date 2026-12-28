# Estrutura Técnica de `Lagoa Santa Final.pbix`

> **Arquivo analisado:** `downloads/2025-2/251969_eixo_3_projeto_desenvolvimento_de_projeto_de_business_intelligence_bi_turma_01_2/1186075_entrega_da_tarefa_da_etapa_6/t1_15588709_Lagoa Santa Final.pbix` (38.901.774 bytes).
> **Observação:** o arquivo usa o formato PBIR (`Report/definition/pages/`) com `DataModel` em formato binário XPress9 (25.268.328 bytes), sem `DataMashup` exposto em texto dentro do ZIP. Os detalhes abaixo refletem exatamente as definições legíveis do pacote (`DiagramLayout`, `Metadata`, tema JSON, `visual.json` e `DAXQueries/`).

---

## 1. Metadados e tema

- **Versão do formato:** `Version: 5`, `CreatedFrom: Cloud`, `CreatedFromRelease: 2025.11`
- **Tema customizado:** `SantaCasa_Distinct_Green` (`#0354AB`, `#00ADE0`, `#0A6752`, `#50C000`, `#044B7B`, `#5F6B6D`, entre outros)
- **Identidade visual:** logotipo do Hospital Lindouro Avelar (`logo2529946878979584.svg`) e ícones de navegação (`hospital`, `waiting_room`).

---

## 2. Tabelas registradas no `DiagramLayout` (9 tabelas)

| Tabela | Papel observado |
| :--- | :--- |
| `#Medidas` | Tabela dedicada às medidas DAX exibidas nos visuais |
| `f_metricas` | Tabela fato central |
| `d_atendimentos` | Dimensão de detalhes de atendimento |
| `d_calendário` | Dimensão temporal com hierarquia Ano, Mês e Dia |
| `d_classificacao_de_risco` | Dimensão de classificação de risco (Manchester) |
| `d_medicos` | Dimensão de profissionais e especialidades |
| `d_pacientes` | Dimensão demográfica de pacientes |
| `d_CID` | Dimensão de códigos de diagnóstico CID |
| `base` | Tabela auxiliar/base presente no diagrama |

---

## 3. Inventário das 2 páginas (`1280 x 720`)

### Página 1: `Visão Geral` (`371f12122558830752b3`)
Imagem extraída: `assets/eixo3-saude-dashboard-visao-geral.png`

- **4 cartões superiores (`cardVisual`):**
  - `Total de Atendimentos` (`#Medidas.Quantidade de Atendimentos`): **81 Mil**
  - `Média de Atendimentos Mês` (`#Medidas.Média de Atendimentos Mês`): **6,72 Mil**
  - `Média Atendimentos Dia` (`#Medidas.Média de Atendimentos Dia`): **110**
  - `Média de Tempo de Espera` (`#Medidas.Média de Tempo de Espera (mm)`): **61**
- **Colunas agrupadas (`clusteredColumnChart`):** *Quantidade de Atendimentos* por hierarquia de datas (`Ano`, `Mês`, `Dia`). Valores mensais exibidos na captura: jan 7.369, fev 7.488, mar 7.714 (pico), abr 7.321, mai 6.663, jun 5.990, jul 5.418 (mínimo), ago 6.468, set 6.964, out 6.550, nov 6.455 e dez 6.226.
- **Rosca (`donutChart`):** *Quantidade de Atendimentos por Especialidade* (com tooltip de média de tempo de espera):
  - `CLÍNICA MÉDICA`: **51 Mil (62,72%)**
  - `PEDIATRIA`: **15 Mil (18,43%)**
  - `CIRURGIA GERAL`: **9 Mil (10,86%)**
  - `ORTOPEDIA E TRAUMATOLOGIA`: **6 Mil (7,99%)**
- **Barras horizontais (`clusteredBarChart`, escala logarítmica):** *Quantidade de Atendimentos por Classificação*:
  - `EMERGÊNCIA`: **113**
  - `NÃO URGENTE`: **281**
  - `MUITO URGENTE`: **1.406**
  - `PROCEDIMENTOS`: **4.277**
  - `URGENTE`: **22.211**
  - `POUCO URGENTE`: **52.338**
- **Filtros e navegação lateral:** botões de navegação entre `Visão Geral` e `Média Tempo` (`PageNavigation`), seletor de período, 3 slicers dropdown (`Class. de Risco`, `Especialidade`, `Médico`) e botão `Limpar Filtros` (`ClearAllSlicers`).

### Página 2: `Média Tempo` (`d4c6c8f14876eaae7ce0`)
Imagem extraída: `assets/eixo3-saude-dashboard-media-tempo.png`

- **3 cartões superiores (`cardVisual`):**
  - `Média de Atendimentos Mês`: **6,72 Mil**
  - `Média de Tempo de Espera (min)`: **61**
  - `Média Atendimentos Dia`: **110**
- **Linha temporal (`lineStackedColumnComboChart`):** *Média de Tempo de Espera (mm)* por mês. Valores exibidos na captura: jan 87, fev 76, mar 66, abr 71, mai 63, jun 50, jul 52, ago 53, set 50, out 49, nov 51 e dez 55.
- **Dispersão (`scatterChart`, dupla escala logarítmica):** *Média Tempo de Espera por Especialidade*.
  - Eixo X: `#Medidas.Média de Tempo de Espera (mm)` (`logAxisScale: true`)
  - Eixo Y: `#Medidas.Quantidade de Atendimentos` (`logAxisScale: true`)
  - Detalhe: `d_medicos.Medico`; Legenda/Série: `d_medicos.Especialidade`
  - Linhas de referência médias exibidas na captura: **60 min** (vertical) e **469 atendimentos** (horizontal).
- **Barras horizontais (`clusteredBarChart`, escala logarítmica):** *Média de tempo por Classificação*:
  - `MUITO URGENTE`: **14 min**
  - `EMERGÊNCIA`: **17 min**
  - `URGENTE`: **30 min**
  - `PROCEDIMENTOS`: **34 min**
  - `POUCO URGENTE`: **70 min**
  - `NÃO URGENTE`: **106 min**
- **Filtros e navegação lateral:** mesmos controles da Página 1.

---

## 4. Consultas DAX salvas em `DAXQueries/`

O pacote contém 8 arquivos na DAX Query View (`Query 1.dax` a `Query 7.dax` e `Query 9.dax`), usados para perfilar distribuições de tempo de espera e de atendimento na tabela `f_metricas` e testar a medida principal de `#Medidas`.

### `DAXQueries/Query 7.dax` (definição de medida)
```dax
DEFINE
    MEASURE '#Medidas'[Média de Tempo de Espera (mm)] = AVERAGE(f_metricas[TEMPO DE ESPERA (mm)])

EVALUATE
    SUMMARIZECOLUMNS(
        "Média de Tempo de Espera (mm)", [Média de Tempo de Espera (mm)]
    )
```

### `DAXQueries/Query 6.dax` (perfil estatístico de tempo de espera)
```dax
EVALUATE
	ROW(
		"Table", "f_metricas",
		"Column", "TEMPO DE ESPERA (mm)",
		"Count", COUNT('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Distinct Values", DISTINCTCOUNTNOBLANK('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Null Count", COUNTROWS('f_metricas') - COUNT('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Min", MIN('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Max", MAX('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Median", MEDIAN('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Mean", AVERAGE('f_metricas'[TEMPO DE ESPERA (mm)]),
		"Standard Deviation", STDEV.P('f_metricas'[TEMPO DE ESPERA (mm)]),
		"P25", PERCENTILE.INC('f_metricas'[TEMPO DE ESPERA (mm)], 0.25),
		"P75", PERCENTILE.INC('f_metricas'[TEMPO DE ESPERA (mm)], 0.75)
	)
```

As demais consultas (`Query 1.dax`, `Query 2.dax`, `Query 3.dax` e `Query 9.dax`) repetem o mesmo padrão de inspeção de nulos, distintos, média, mediana e quartis para `TEMPO DE ATENDIMENTO (hh:mm)`, `TEMPO DE ATENDIMENTO (mm)` e `TEMPO DE ESPERA (hh:mm)`.
