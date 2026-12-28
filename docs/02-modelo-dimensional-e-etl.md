# Modelagem Dimensional e ETL em Power Query M

> **Fontes:** `t1_15292536_DBDesignerWeb ProjetoSaude.txt` (Etapa 4), `t1_15485221_Etapa 5.docx`, `t1_15588706_Etapa 6.pdf` e `t1_15733549_Etapa7.pdf` (seções 8.2 e 8.3).

---

## 1. Versão 1 — Modelagem da Etapa 4 (`DBDesignerWeb ProjetoSaude.txt`)

A primeira modelagem registrada no acervo (`assets/eixo3-saude-modelo-dimensional.png`) define uma tabela fato (`fato_atendimentos`) ligada a cinco dimensões. Conteúdo integral do arquivo `.txt` da Etapa 4:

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

dim_faixa_etaria {
	id_faixa_etaria int pk
	descricao varchar(50)
	idade_min integer
	idade_max integer
}

dim_tipo_atendimento {
	id_tipo_atendimento int pk
	tipo varchar(50)
	descricao varchar(100)
}

dim_nivel_atencao {
	id_nivel_atencao int pk
	nivel varchar(50)
	descricao varchar(100)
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

## 2. Versão 2 — Modelagem Star Schema consolidada (Figura 4)

A partir da Etapa 5, o modelo foi adaptado às colunas reais das planilhas recebidas da Secretaria de Saúde de Lagoa Santa (`assets/eixo3-saude-star-schema.jpg`). O link original do DBDesignerWeb registrado em `Etapa 6.pdf` (pág. 8) é: `https://erd.dbdesigner.net/designer/schema/1759271860-projeto-saude-2025`.

| Tabela | Papel | Chave primária | Principais atributos documentados |
| :--- | :--- | :--- | :--- |
| **`f_metricas`** | Fato | `id_atendimento` | `data`, `id_classificacao`, `id_medico`, `prontuario`, `Codigo_CID`, `qtd_atendimentos`, `media_tempo_espera`, `media_tempo_atendimento`, `max_tempo_espera`, `qtd_altas`, `qtd_encaminhamentos` |
| **`d_atendimentos`** | Dimensão | `id_atendimento` | `Protocolo_Manchester`, `Descricao_Protocolo_Manchester`, `origem`, `local_de_atendimento`, `demanda`, `equipe_medica`, datas e horas de senha, triagem, recepção, médico e alta |
| **`d_classificacao`** | Dimensão | `id_classificacao` | `Classificacao`, `cor` |
| **`d_medicos`** | Dimensão | `id_medico` | `nome_medico`, `especialidade` |
| **`d_CID`** | Dimensão | `Codigo_CID` | `Descricao` |
| **`d_paciente`** | Dimensão | `prontuario` | `nome_completo`, `data_nascimento`, `idade`, `sexo`, `cidade` |
| **`d_calendario`** | Dimensão | `data` | `ano`, `Anomes`, `Dia_da_semana`, `Dia_da_semana_completo`, `Mes_nome`, `Mes_numero` |

---

## 3. Pipeline ETL em Power Query M (Seção 8.3)

Os trechos abaixo foram transcritos fielmente das capturas de código da seção 8.3 em `Etapa 6.pdf` (págs. 8–10) e `Etapa7.pdf` (págs. 8–9).

### Extração (Extract)

Conecta ao site do SharePoint da equipe, filtra a pasta `f_atendimentos`, seleciona arquivos `.xlsx`, lê apenas abas nomeadas `"Planilha"` e combina tudo em uma única tabela:

```powerquery
let
    SiteURL = "https://sgapucminasbr.sharepoint.com/sites/team_sga_2419_2025_2_8562101",
    Fonte = SharePoint.Files(SiteURL, [ApiVersion = 15]),

    CaminhoPasta = Table.SelectRows(
        Fonte,
        each Text.Contains(
            [Folder Path],
            "Documentos Compartilhados/20h às 20h30 - Terça-feira - Saúde Lagoa Santa/f_atendimentos"
        )
    ),

    SomenteExcel = Table.SelectRows(CaminhoPasta, each Text.EndsWith([Name], ".xlsx")),

    AdicionaPlanilhas = Table.AddColumn(SomenteExcel, "Planilhas", each Excel.Workbook([Content], true)),
    ExpandePlanilhas = Table.ExpandTableColumn(
        AdicionaPlanilhas,
        "Planilhas",
        {"Name", "Data", "Kind"},
        {"NomeAba", "Data", "Kind"}
    ),
    FiltraSheets = Table.SelectRows(ExpandePlanilhas, each ([Kind] = "Sheet") and ([NomeAba] = "Planilha")),

    CombinaTudo = Table.Combine(FiltraSheets[Data]),
```

### Transformação (Transform)

Padroniza separadores de data (`.` para `/`), expande múltiplos códigos CID contidos na mesma célula (tratando quebras de linha e ponto e vírgula), limpa caracteres ocultos e divide `CID` e `Protocolo Manchester` em código e descrição:

```powerquery
    #"Valor Substituído" = Table.ReplaceValue(
        CombinaTudo,
        ".","/",
        Replacer.ReplaceText,
        {"Data Senha", "Data Triagem", "Data.Nasc.", "Data Recepcao", "DataMedico", "Data Alta"}
    ),

    #"CID Expandido" = Table.ExpandListColumn(
        Table.TransformColumns(
            #"Valor Substituído",
            {"CID", each
                if _ is text
                then Text.Split(Text.Replace(Text.Replace(_, "#(lf)", ";"), "#(cr)", ";"), ";")
                else {},
            type list}
        ),
        "CID"
    ),

    #"CID Limpo" = Table.TransformColumns(
        #"CID Expandido",
        {{"CID", each Text.Trim(Text.Clean(_)), type text}}
    ),

    #"Linhas Vazias Removidas" = Table.SelectRows(#"CID Limpo", each [CID] <> null and Text.Length(Text.Trim([CID])) > 0),

    #"Dividir CID" = Table.SplitColumn(
        #"Linhas Vazias Removidas",
        "CID",
        Splitter.SplitTextByEachDelimiter({" - "}, QuoteStyle.Csv, false),
        {"Codigo CID", "Descricao CID"}
    ),

    #"Dividir Protocolo" = Table.SplitColumn(
        #"Dividir CID",
        "Protocolo Manchester",
        Splitter.SplitTextByEachDelimiter({" - "}, QuoteStyle.Csv, false),
        {"Protocolo Manchester", "Descricao Prot. Manchester"}
    )
```

### Carregamento (Load)

A tabela consolidada e limpa é carregada no modelo de dados do Power BI para relacionar as dimensões ao redor da fato `f_metricas` e alimentar as medidas DAX das duas páginas do painel. Conforme documentado na seção 8.3, colunas desnecessárias ou sensíveis (como nome do paciente e dados de transporte) foram removidas nessa etapa.
