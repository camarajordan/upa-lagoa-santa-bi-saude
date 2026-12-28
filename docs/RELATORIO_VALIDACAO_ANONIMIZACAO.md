# Relatório de Validação da Anonimização (UPA de Lagoa Santa)

> **Execução:** 2026-12-28 15:31 UTC
> **Origem (somente leitura):** `Lagoa-Santa-Final.pbix` (extração em RAM via `pbixray`, sem alterar o original)
> **Normas aplicadas:** ISO/IEC 20889:2018, LGPD (Arts. 5º, 6º, 11 e 12), Sigilo Profissional (CFM Res. 2.217/2018 e 1.821/2007), NIST SP 800-188 e HIPAA Safe Harbor (45 CFR § 164.514(b)(2))
> **Status geral:** **APROVADO (0% de deriva nos KPIs e 0 vazamentos de PII)**

---

## 1. Resumo das Verificações Automáticas

| Verificação | Resultado | Evidência |
| :--- | :--- | :--- |
| Linhas `d_CID` | PASS | 2,779 -> 2,779 |
| Linhas `d_atendimentos` | PASS | 144,894 -> 144,894 |
| Linhas `d_calendário` | PASS | 2,649 -> 2,649 |
| Linhas `d_classificacao_de_risco` | PASS | 6 -> 6 |
| Linhas `d_medicos` | PASS | 172 -> 172 |
| Linhas `d_pacientes` | PASS | 41,355 -> 41,355 |
| Linhas `f_metricas` | PASS | 144,894 -> 144,894 |
| Total de atendimentos distintos | PASS | 80,626 vs 80,626 |
| Média mensal de atendimentos | PASS | 6718.833333 vs 6718.833333 |
| Média diária de atendimentos | PASS | 219.689373 vs 219.689373 |
| Média de tempo de espera (mm) | PASS | 60.968809 vs 60.968809 |
| Média de tempo de atendimento (mm) | PASS | 133.646191 vs 133.646191 |
| Distribuição mensal (Jan-Dez) | PASS | 12/12 meses idênticos |
| Distribuição por Especialidade | PASS | 4/4 especialidades idênticas |
| Distribuição por Classificação (COR) | PASS | 6/6 classificações idênticas |
| Espera média por Classificação (COR) | PASS | 6/6 médias idênticas |
| Multiconjunto anônimo de médicos (esp, qtd, espera) | PASS | 173/173 médicos idênticos |
| Integridade referencial (chaves órfãs em f_metricas) | PASS | med=0, pac=0, cor=0, cid=0, atd=0 |
| Colunas diretas suprimidas em d_pacientes | PASS | Paciente, Data.Nasc. removidas |
| Nomes reais de médicos nos dados exportados | PASS | 0 ocorrências |
| Nomes reais de pacientes em d_pacientes | PASS | 0 ocorrências |
| Sobreposição de prontuários originais | PASS | 0 colisões |
| Sobreposição de ID_ATENDIMENTO originais | PASS | 0 colisões |
| Varredura regex (CPF, CNS, email, telefone) | PASS | {'CPF_formatado': 0, 'CNS_15_digitos': 0, 'Email': 0, 'Telefone_BR': 0} |

---

## 2. Generalização e k-Anonimato (`d_pacientes`)

- **Cidades raras agrupadas inicialmente (`k < 5` pacientes):** 196 municípios convertidos em `OUTROS MUNICIPIOS`.
- **Registros adicionais suprimidos em `Cidade` para atingir `k >= 5` na combinação `(Sexo, Faixa Etaria, Cidade)`:** 377.
- **Top-coding de idade:** valores maiores ou iguais a `90` anos foram limitados a `90` (coluna `Faixa Etaria` em bandas de 10 anos, com topo `90+`).

| Conjunto de quase-identificadores | Registros | Classes de equivalência | `min_k` | `mediana_k` | `% com k >= 5` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Inicial `(Sexo, Faixa Etaria, Cidade)` | 41,355 | 443 | 1 | 4.0 | 99.09% |
| Final `(Sexo, Faixa Etaria, Cidade)` | 41,355 | 222 | 5 | 16.5 | 100.00% |
| Agregado `(Sexo, Faixa Etaria)` | 41,355 | 20 | 92 | 2477.5 | 100.00% |

---

## 3. Fidelidade Analítica Confirmada (Dashboard)

| Indicador | Valor |
| :--- | ---: |
| Total de Atendimentos (únicos) | 80,626 |
| Média de Atendimentos / Mês (12 meses) | 6718.83 |
| Média de Atendimentos / Dia (367 dias) | 219.69 |
| Média de Tempo de Espera (min) | 60.97 |
| Média de Tempo de Atendimento (min) | 133.65 |
| Médicos sintéticos únicos (`d_medicos`) | 172 |

> **Nota sobre `Média de Atendimentos / Dia`:** no Power BI, o cartão exibe **110** porque a hierarquia automática `d_atendimentos[Data Recepcao].[Date]` contabiliza os anos completos de 2024 e 2025 (**731 dias**). Sobre os **367 dias reais com registro**, a média efetiva é **219,69 atendimentos/dia**.

### Atendimentos por Especialidade

| Especialidade | Atendimentos |
| :--- | ---: |
| CLÍNICA MÉDICA | 50,685 |
| PEDIATRIA | 14,863 |
| CIRURGIA GERAL | 8,636 |
| ORTOPEDIA E TRAUMATOLOGIA | 6,442 |

### Atendimentos e Espera Média por Classificação (COR)

| Cor (Manchester) | Atendimentos | Espera média (min) |
| :--- | ---: | ---: |
| Verde | 52,338 | 70.45 |
| Amarelo | 22,211 | 29.58 |
| Branco | 4,277 | 34.12 |
| Laranja | 1,406 | 14.19 |
| Azul | 281 | 105.99 |
| Vermelho | 113 | 16.62 |

---

## 4. Arquivos Anonimizados Gerados (`dados_anonimizados/`)

Tamanho total descompactado: **106.55 MB** (tabela de staging `base` e contêiner vazio `#Medidas` excluídos).
Pacote compactado versionado no repositório: **`dados_anonimizados/upa_lagoa_santa_anonimizado.zip`** (**12.91 MB**, SHA-256: `8aebd3316e6a39c9531472cd394fe85da00e0b9cdda94f0e315bfca208c8c633`).

| Arquivo | Linhas | Tamanho | SHA-256 |
| :--- | ---: | ---: | :--- |
| `d_CID.csv` | 2,779 | 138.3 KB | `68532f8f65a0aee861991c0f8bd5a244440cc68d39e2ea46948de800ca7b45a0` |
| `d_atendimentos.csv` | 144,894 | 39,687.6 KB | `fbc2d320e7ec3443f157ad3cffde9c48c532c585c6d2cd19c46ae5ccd814852e` |
| `d_calendário.csv` | 2,649 | 183.9 KB | `01b73e84e3a09197ef57597286fdeea94f001e47e606e4b370a0541096190b33` |
| `d_classificacao_de_risco.csv` | 6 | 0.2 KB | `92e242a0af4691d9c2bb8271e0744d60c20eb96ed72acb84bb499725aa4676f6` |
| `d_medicos.csv` | 172 | 7.8 KB | `947c71491f85c1587463c5b28c2e7f5c7f7757dec4439f9caf2edc3d7632c123` |
| `d_pacientes.csv` | 41,355 | 1,218.5 KB | `d5d3f14375e0fd204bdd2e901434785f8acc76b3ab1b6d18c9d8b77861ef69a4` |
| `f_metricas.csv` | 144,894 | 67,867.4 KB | `3a5365b419f52cf2af0c4328d6e359e48c48a9150825a73f045c9e90ed5c9d9d` |

---

**Responsável:** Jordan Câmara
