// =====================================================================
// Repontamento Power Query M — UPA de Lagoa Santa (Base Anonimizada)
// =====================================================================
// Como usar no Power BI Desktop (Windows):
// 1. Crie um parâmetro chamado PastaDados (Tipo: Texto) apontando para
//    a pasta onde extraiu upa_lagoa_santa_anonimizado.zip, ex.:
//    C:\upa-anonimizado
// 2. Exclua a tabela de staging `base` (e seus relacionamentos).
// 3. Mantenha intacta a tabela `#Medidas` (ela guarda as 9 medidas DAX).
// 4. Abra o Editor Avançado de cada uma das 7 tabelas abaixo e cole
//    o respectivo bloco `let ... in ...`.
// =====================================================================

// ---------------------------------------------------------------------
// PARÂMETRO: PastaDados
// ---------------------------------------------------------------------
// "C:\upa-anonimizado" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// ---------------------------------------------------------------------
// 1. d_classificacao_de_risco
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\d_classificacao_de_risco.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"Classificacao", type text},
        {"COR", type text},
        {"ID_Classificacao", Int64.Type}
    }, "en-US")
in
    Tipos

// ---------------------------------------------------------------------
// 2. d_CID
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\d_CID.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"Codigo CID", type text},
        {"Descricao CID", type text}
    }, "en-US")
in
    Tipos

// ---------------------------------------------------------------------
// 3. d_medicos (nomes sintéticos brasileiros via Faker pt_BR)
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\d_medicos.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"Especialidade", type text},
        {"Medico", type text},
        {"ID_MEDICO", Int64.Type}
    }, "en-US")
in
    Tipos

// ---------------------------------------------------------------------
// 4. d_pacientes (Paciente e Data.Nasc. suprimidos; k-anonimato >= 5)
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\d_pacientes.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"Sexo", type text},
        {"Idade", Int64.Type},
        {"prontuario", Int64.Type},
        {"Cidade", type text},
        {"Faixa Etaria", type text}
    }, "en-US")
in
    Tipos

// ---------------------------------------------------------------------
// 5. d_calendário
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\d_calendário.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"Data", type date},
        {"Ano", Int64.Type},
        {"Mês Número", Int64.Type},
        {"Mês Nome Completo", type text},
        {"Mês Nome", type text},
        {"Dia da Semana", Int64.Type},
        {"Dia da Semana Completo", type text},
        {"Dia da Semana Nome", type text},
        {"Referência", type date},
        {"AnoMes", type text}
    }, "en-US")
in
    Tipos

// ---------------------------------------------------------------------
// 6. d_atendimentos
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\d_atendimentos.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"ID_ATENDIMENTO", Int64.Type},
        {"Data Senha", type date},
        {"Hora", type datetime},
        {"Data Triagem", type date},
        {"Hora Triagem", type datetime},
        {"Data Recepcao", type date},
        {"Hora Recepcao", type datetime},
        {"Origem", type text},
        {"DEMANDA", type text},
        {"DataMedico", type date},
        {"HoraMedico", type datetime},
        {"Protocolo Manchester", type text},
        {"Descricao Prot. Manchester", type text},
        {"Data Alta", type date},
        {"Hora Alta", type datetime},
        {"HoraEvPA", type datetime},
        {"Equipe Medica", type text},
        {"Local de Atendimento", type text}
    }, "en-US")
in
    Tipos

// ---------------------------------------------------------------------
// 7. f_metricas
// ---------------------------------------------------------------------
let
    Fonte = Csv.Document(
        File.Contents(PastaDados & "\f_metricas.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
    Tipos = Table.TransformColumnTypes(Cabecalho, {
        {"ID_ATENDIMENTO", Int64.Type},
        {"Data Senha", type date},
        {"Hora", type datetime},
        {"Data Triagem", type date},
        {"Hora Triagem", type datetime},
        {"prontuario", Int64.Type},
        {"Data Recepcao", type date},
        {"Hora Recepcao", type datetime},
        {"Origem", type text},
        {"DEMANDA", type text},
        {"Cidade", type text},
        {"Medico", type text},
        {"Especialidade", type text},
        {"DataMedico", type date},
        {"HoraMedico", type datetime},
        {"Classificacao", type text},
        {"COR", type text},
        {"Protocolo Manchester", type text},
        {"Data Alta", type date},
        {"Hora Alta", type datetime},
        {"HoraEvPA", type datetime},
        {"Equipe Medica", type text},
        {"Local de Atendimento", type text},
        {"TEMPO DE ESPERA (mm)", Int64.Type},
        {"TEMPO DE ESPERA (hh:mm)", type datetime},
        {"TEMPO DE ATENDIMENTO (mm)", Int64.Type},
        {"TEMPO DE ATENDIMENTO (hh:mm)", type text},
        {"Codigo CID", type text},
        {"Descricao Prot. Manchester", type text},
        {"Descricao CID", type text},
        {"ID_MEDICO", Int64.Type},
        {"d_medicos.Especialidade", type text},
        {"d_medicos.ID_MEDICO", Int64.Type},
        {"d_classificacao_de_risco.Classificacao", type text},
        {"d_classificacao_de_risco.COR", type text},
        {"d_classificacao_de_risco.ID_Classificacao", Int64.Type}
    }, "en-US")
in
    Tipos
