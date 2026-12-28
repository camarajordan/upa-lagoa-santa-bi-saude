# Governança de Privacidade, LGPD e Anonimização Irreversível

> **Projeto:** Saúde — BI Operacional da UPA de Lagoa Santa (`camarajordan/upa-lagoa-santa-bi-saude`)
> **Escopo:** Desidentificação irreversível da base extraída de `Lagoa-Santa-Final.pbix` para demonstração pública segura e futura publicação via Power BI *Publish to web* (Microsoft 365 E5 Developer).
> **Evidência auditável:** [`scripts/anonymize_upa.py`](../scripts/anonymize_upa.py) e [`docs/RELATORIO_VALIDACAO_ANONIMIZACAO.md`](./RELATORIO_VALIDACAO_ANONIMIZACAO.md).

---

## 1. Contexto e Risco Identificado na Auditoria do Modelo

O recurso **Publish to web** do Power BI disponibiliza publicamente **todo o modelo semântico subjacente**, não apenas os visuais renderizados nas páginas do relatório. Ao inspecionar os metadados do arquivo original `Lagoa-Santa-Final.pbix` (sem expor nem copiar dados brutos), foram identificados três riscos críticos de vazamento:

1. **`d_pacientes` (41.355 linhas):** continha a coluna `Paciente` (40.965 nomes reais distintos), `Data.Nasc.` (22.058 datas de nascimento exatas), `prontuario` (identificador clínico direto) e `Cidade` com municípios raros.
2. **`d_medicos` (172 linhas):** continha nomes reais de profissionais e seus códigos internos (`ID_MEDICO`), também replicados em `f_metricas`.
3. **`base` (144.894 linhas x 31 colunas):** tabela de staging duplicada contendo as mesmas informações sensíveis e operacionais.

Em resposta, o arquivo original foi preservado em ambiente privado (somente leitura) e um pipeline reprodutível em memória (`RAM`) foi construído para gerar a base desidentificada com **0,00% de deriva nos indicadores do dashboard** e **0 vazamentos de PII**.

---

## 2. Enquadramento Normativo e Técnico

A tabela abaixo mapeia cada controle implementado no código às normas e boas práticas internacionais e brasileiras de proteção de dados e sigilo em saúde:

| Norma / Referência | Requisito / Cláusula | Controle Implementado neste Repositório |
| :--- | :--- | :--- |
| **ISO/IEC 20889:2018** | Supressão de identificadores diretos (§9.1) | Remoção definitiva das colunas `Paciente` e `Data.Nasc.` em `d_pacientes` e descarte completo da tabela de staging `base`. |
| **ISO/IEC 20889:2018** | Pseudonimização irreversível com chave descartada (§8.3.2 / §10.2) | Geração de salt CSPRNG de 256 bits (`os.urandom(32)`) exclusivamente em RAM, aplicação de `HMAC-SHA256` para embaralhar criptograficamente `prontuario`, `ID_ATENDIMENTO` e `ID_MEDICO`, e descarte imediato do salt ao fim do processo (sem tabela de de-para). |
| **ISO/IEC 20889:2018** | Substituição sintética de atributos nominais | Troca dos 172 nomes reais em `d_medicos` e `f_metricas` por nomes brasileiros sintéticos únicos (`Faker('pt_BR')` em caixa alta), com verificação de zero colisão com a lista real. |
| **ISO/IEC 20889:2018** | Generalização, *top-coding* e *k*-anonimato (§9.2) | Limitação de `Idade` em `90+`, criação de `Faixa Etaria` em bandas de 10 anos, agrupamento de 196 municípios raros (`k < 5`) em `OUTROS MUNICIPIOS` e supressão adicional de 377 registros em `Cidade` até atingir `min_k = 5` (100,00% dos registros com `k >= 5`). |
| **ISO/IEC 27701:2019** | PIMS — minimização, segregação e trilha de auditoria | Separação física entre `.pbix` original (privado/read-only) e base desidentificada (`dados_anonimizados/`), relatório automático de validação e hashes `SHA-256` de cada CSV e do pacote ZIP. |
| **LGPD (Lei nº 13.709/2018)** | Arts. 5º III/XI, 6º III, 11 e 12 (dados sensíveis de saúde e irreversibilidade) | Tratamento orientado à necessidade mínima, sem persistência de identificadores diretos nem de chaves de reversão, tornando a reidentificação inviável com meios técnicos razoáveis. |
| **Sigilo Profissional (CFM)** | Código de Ética Médica (Res. CFM nº 2.217/2018, Arts. 73–79) e Res. CFM nº 1.821/2007 | Proteção integral da identidade de pacientes e profissionais assistentes associados a códigos CID, prontuários e tempos de atendimento. |
| **NIST SP 800-188** e **HIPAA Safe Harbor** | Desidentificação de datasets e 45 CFR § 164.514(b)(2) | Remoção de nomes e datas de nascimento completas, *top-coding* de idade em `90+`, remoção de chaves operacionais originais e varredura automatizada por padrões de CPF, CNS, e-mail e telefone. |

---

## 3. Fluxo Técnico de Anonimização Irreversível

```mermaid
flowchart LR
    A["Lagoa-Santa-Final.pbix<br/>(Somente leitura)"] --> B["Extração em RAM<br/>via pbixray (VertiPaq)"]
    B --> C["Descarte imediato:<br/>tabela base e #Medidas"]
    B --> D["Salt CSPRNG 256 bits<br/>(exclusivo em RAM)"]
    C --> E["Transformações ISO/IEC 20889:<br/>HMAC-SHA256 + Faker pt_BR<br/>+ Supressão + Top-coding + k>=5"]
    D --> E
    E --> F["Descarte do salt e<br/>dataframes brutos da RAM"]
    F --> G["Auditoria automática:<br/>24/24 PASS (0% deriva, 0 PII)"]
    G --> H["upa_lagoa_santa_anonimizado.zip<br/>(7 CSVs UTF-8 + SHA-256)"]
```

---

## 4. Inventário de Transformações (Tabela x Coluna)

| Tabela | Coluna(s) | Classificação | Ação Aplicada |
| :--- | :--- | :--- | :--- |
| **`base`** | Todas (31 colunas, 144.894 linhas) | Staging com PII | **Tabela excluída integralmente.** |
| **`#Medidas`** | Contêiner vazio (9 medidas DAX) | Lógica analítica | Não exportada em CSV; preservada no modelo Power BI. |
| **`d_pacientes`** | `Paciente` | Identificador direto | **Suprimida (removida).** |
| **`d_pacientes`** | `Data.Nasc.` | Identificador / quase-identificador | **Suprimida (removida).** |
| **`d_pacientes`** | `prontuario` | Identificador direto (chave) | **Substituída** por inteiro embaralhado via `HMAC-SHA256` efêmero (faixa disjunta sem colisão). |
| **`d_pacientes`** | `Idade` | Quase-identificador | **Top-coding em `90`** (compatível com 2 medidas DAX não exibidas nos visuais; pode ser removida no Power BI Desktop se desejar). |
| **`d_pacientes`** | `Faixa Etaria` *(nova)* | Atributo generalizado | Criada em bandas de 10 anos (`00-09` até `90+`) para avaliação de *k*-anonimato. |
| **`d_pacientes`** | `Cidade` | Quase-identificador geográfico | **Generalizada:** municípios com `< 5` pacientes e combinações raras convertidos em `OUTROS MUNICIPIOS` (`min_k = 5`). |
| **`d_pacientes`** | `Sexo` | Quase-identificador | Preservada (combinada com `Faixa Etaria` e `Cidade`, atinge `min_k = 5`). |
| **`d_medicos`** | `Medico` | Identificador profissional | **Substituída** por nome brasileiro sintético único (`Faker('pt_BR')` em caixa alta, zero colisão). |
| **`d_medicos`** | `ID_MEDICO` | Identificador interno (chave) | **Substituída** por inteiro embaralhado via `HMAC-SHA256` efêmero (`1001..1172`). |
| **`d_medicos`** | `Especialidade` | Atributo operacional público | Preservada (4 especialidades). |
| **`f_metricas`** | `ID_ATENDIMENTO`, `prontuario`, `Medico`, `ID_MEDICO`, `d_medicos.ID_MEDICO`, `Cidade` | Chaves e atributos replicados | Aplicados exatamente os **mesmos mapas em RAM** das dimensões (0 chaves órfãs). |
| **`f_metricas`** | Demais métricas e carimbos operacionais | Atributos analíticos | Preservados para garantir **0,00% de deriva** nos KPIs e gráficos. |
| **`d_atendimentos`** | `ID_ATENDIMENTO` | Chave de atendimento | Aplicado o mesmo mapa embaralhado de `f_metricas`. |
| **`d_calendário`**, **`d_classificacao_de_risco`**, **`d_CID`** | Todas | Tabelas de referência | Preservadas e submetidas à varredura regex de PII (0 ocorrências). |

---

## 5. Checklist de Publicação Pública (Fase 5)

- [x] **Remover `.pbix` bruto e arquivos intermediários da Release `v1.0.0`:** apenas `Etapa7.pdf` (auditado sem nomes reais de pacientes ou médicos nem CPFs) permanece anexado.
- [x] **Demonstração web interativa segura:** painel publicado sobre cubo JSON agregado anonimizado (`77,6 KB`, zero registros de pacientes, 172 médicos sintéticos).
- [ ] **Opcional — Reempacotar `Lagoa-Santa-Anonimizado.pbix` no Windows:** seguir [`powerbi/guia_atualizacao_pbix.md`](../powerbi/guia_atualizacao_pbix.md) caso deseje também distribuir o `.pbix` recompilado ou publicar em *Publish to web* futuro.

---

## 6. Texto Pronto para Carta de Apresentação / Entrevista

> **Versão curta (1 parágrafo para carta de apresentação):**
>
> No projeto de Business Intelligence operacional para a UPA de Lagoa Santa (80.626 atendimentos/ano), conduzi uma auditoria pré-publicação do modelo Power BI e implementei um pipeline automatizado de anonimização irreversível alinhado à **ISO/IEC 20889:2018**, à **LGPD (Lei nº 13.709/2018, Arts. 11 e 12)**, às diretrizes de **sigilo profissional do CFM (Res. 2.217/2018 e 1.821/2007)** e ao padrão **HIPAA Safe Harbor**. O fluxo descarta a tabela de staging bruta, suprime identificadores diretos (nomes de pacientes e datas de nascimento), aplica pseudonimização criptográfica com salt efêmero descartado em memória (`HMAC-SHA256`), substitui profissionais por nomes sintéticos brasileiros e garante *k*-anonimato mínimo `k = 5` (100% dos registros) sobre `(Sexo, Faixa Etaria, Cidade)`, mantendo 0,00% de deriva nos indicadores do painel.

> **Versão técnica (bullets para currículo ou entrevista de Coordenação de TI em Saúde):**
>
> - Identifiquei que o recurso Power BI *Publish to web* expõe todo o modelo semântico subjacente (incluindo tabelas ocultas como `d_pacientes` e `base`), inviabilizando a publicação direta da base original.
> - Desenvolvi em Python (`pbixray` + `Faker` + `HMAC-SHA256` efêmero em RAM) um script reprodutível de desidentificação em conformidade com **ISO/IEC 20889:2018**, **LGPD (Arts. 11 e 12)** e **HIPAA Safe Harbor**, com suíte automática de 24 verificações de fidelidade e vazamento zero (`docs/RELATORIO_VALIDACAO_ANONIMIZACAO.md`).
> - Mantive separação estrita entre o ambiente original privado (somente leitura) e o artefato desidentificado versionado (`dados_anonimizados/upa_lagoa_santa_anonimizado.zip`), documentando todo o processo e os controles com hashes `SHA-256` para auditabilidade.

---

**Responsável:** Jordan Câmara
