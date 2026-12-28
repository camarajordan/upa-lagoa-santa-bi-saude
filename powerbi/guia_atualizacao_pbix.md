# Guia de Atualização do PBIX com a Base Anonimizada (Windows)

> **Objetivo:** gerar `Lagoa-Santa-Anonimizado.pbix` a partir da base anonimizada em `dados_anonimizados/upa_lagoa_santa_anonimizado.zip`, **preservando intacto o arquivo original `Lagoa-Santa-Final.pbix`**, antes de publicar o painel via Power BI *Publish to web* (Microsoft 365 E5 Developer).

---

## Por que este passo é obrigatório antes do *Publish to web*?

O recurso **Publish to web** do Power BI expõe **todo o modelo semântico subjacente**, e não apenas os gráficos visíveis na tela. A auditoria técnica de `Lagoa-Santa-Final.pbix` identificou:

- A tabela **`d_pacientes`** com **41.355 nomes reais** e datas de nascimento exatas.
- A tabela **`d_medicos`** com **172 nomes reais** de profissionais.
- A tabela de staging **`base`** com **144.894 linhas** duplicadas.

Publicar o `.pbix` original sem esse procedimento violaria a LGPD (Arts. 11 e 12) e o sigilo profissional médico (CFM Res. 2.217/2018).

---

## Passo a passo (Power BI Desktop no Windows)

### 1. Criar cópia de trabalho segura
1. Faça uma cópia de `Lagoa-Santa-Final.pbix` com o nome **`Lagoa-Santa-Anonimizado.pbix`**.
2. **Não apague nem sobrescreva** o arquivo original no Umbrel ou em seu backup privado.

### 2. Extrair a base anonimizada
1. Extraia o arquivo `dados_anonimizados/upa_lagoa_santa_anonimizado.zip` para uma pasta local simples, por exemplo:
   ```text
   C:\upa-anonimizado\
   ```
2. Confirme que os 7 arquivos CSV estão nessa pasta: `d_CID.csv`, `d_atendimentos.csv`, `d_calendário.csv`, `d_classificacao_de_risco.csv`, `d_medicos.csv`, `d_pacientes.csv` e `f_metricas.csv`.

### 3. Remover a tabela de staging `base`
1. Abra `Lagoa-Santa-Anonimizado.pbix` no Power BI Desktop.
2. Clique em **Transformar Dados** (Power Query Editor).
3. Clique com o botão direito sobre a tabela **`base`** e selecione **Excluir** (ou desmarque **Habilitar carga** e remova os relacionamentos que partem de `base` na exibição de Modelo).
   - **Recomendação:** exclua a tabela `base` por completo para garantir que ela não exista no modelo publicado.
4. **Não exclua `#Medidas`:** ela guarda as 9 medidas DAX usadas nos visuais.

### 4. Criar o parâmetro `PastaDados` e repontar as 7 tabelas
1. Ainda no Power Query Editor, vá em **Gerenciar Parâmetros > Novo Parâmetro**:
   - **Nome:** `PastaDados`
   - **Tipo:** `Texto`
   - **Valor atual:** `C:\upa-anonimizado` (sem barra invertida no final)
2. Abra o arquivo [`repoint_csv_folder.m`](./repoint_csv_folder.m).
3. Para cada uma das 7 tabelas (`d_classificacao_de_risco`, `d_CID`, `d_medicos`, `d_pacientes`, `d_calendário`, `d_atendimentos`, `f_metricas`):
   - Selecione a consulta no painel esquerdo.
   - Abra o **Editor Avançado**.
   - Substitua o conteúdo pelo bloco `let ... in ...` correspondente do arquivo `repoint_csv_folder.m`.
   - Clique em **Concluído**.
4. Clique em **Fechar e Aplicar**.

### 5. Conferência obrigatória antes de publicar
Verifique na exibição de **Relatório**:

- [ ] **Total de Atendimentos:** `81 Mil` (`80.626` únicos)
- [ ] **Média de Atendimentos Mês:** `6,72 Mil`
- [ ] **Média Atendimentos Dia:** `110` (considera 731 dias de 2024–2025 na hierarquia automática do Power BI)
- [ ] **Média de Tempo de Espera:** `61` min
- [ ] Abra o filtro **Médico** e confirme que **todos os nomes são sintéticos brasileiros** em caixa alta.
- [ ] Na exibição de **Modelo**, confirme que **não existe a tabela `base`** e que `d_pacientes` **não contém as colunas `Paciente` nem `Data.Nasc.`**.
- [ ] Confirme na exibição de **Dados** que os relacionamentos ativos estão preservados (`f_metricas` -> `d_medicos`, `d_pacientes`, `d_classificacao_de_risco`, `d_CID`, `d_calendário`).

### 6. Salvar e publicar no Microsoft 365 E5 Developer
1. Salve **`Lagoa-Santa-Anonimizado.pbix`**.
2. Publique no workspace desejado do Power BI Service (tenant E5 Developer).
3. Gere o código de incorporação em **Arquivo > Inserir relatório > Publicar na Web (público)**.
4. Cole a URL do `iframe` no campo `embedPowerBI.url` de `portfolio/case.json` e execute a sincronização com o portfólio `camarajordan.dev`.

---

**Responsável:** Jordan Câmara
