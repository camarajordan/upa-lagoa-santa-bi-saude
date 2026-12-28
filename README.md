# Saúde — BI Operacional da UPA de Lagoa Santa

> Repositório verdade do estudo de caso publicado em [camarajordan.dev](https://camarajordan.dev) (PUC Minas, Tecnologia em Banco de Dados, 2025/2).

![Prancha do projeto](./portfolio/plate.svg)

## Sobre o projeto

Projeto extensionista de Business Intelligence para apoiar a gestão operacional da UPA de Lagoa Santa (Hospital Lindouro Avelar), com modelagem dimensional, ETL em Power Query M e painel Power BI em duas páginas.

**Stack:** Power BI, Power Query (M), DAX, Modelagem Dimensional (Star Schema), SharePoint

## Estrutura do repositório

- `src/`: scripts SQL/notebooks/esquemas leves para leitura rápida.
- `scripts/`: pipeline reprodutível de anonimização irreversível (`anonymize_upa.py`).
- `dados_anonimizados/`: pacote compactado com os 7 CSVs anonimizados (`upa_lagoa_santa_anonimizado.zip`).
- `powerbi/`: scripts Power Query M e guia de atualização do `.pbix` no Windows (`guia_atualizacao_pbix.md`).
- `docs/`: documentação técnica, governança LGPD/ISO 20889 e relatório automático de validação.
- `portfolio/`: contrato de sincronização automática com o portfólio `camarajordan.dev` (`case.json`, `plate.svg` e `assets/`).
- `.github/workflows/notify-portfolio.yml`: dispara atualização automática no `camarajordan-dev` sempre que `portfolio/**` muda na `main`.

## Governança, LGPD e Anonimização (ISO/IEC 20889:2018)

Antes de qualquer publicação interativa via Power BI *Publish to web*, foi realizada a desidentificação irreversível da base em memória (`RAM`), preservando intacto o arquivo original privado:

- **Normas e referências:** ISO/IEC 20889:2018, ISO/IEC 27701:2019, LGPD (Lei nº 13.709/2018, Arts. 5º, 6º, 11 e 12), Sigilo Profissional (CFM Res. 2.217/2018 e 1.821/2007), NIST SP 800-188 e HIPAA Safe Harbor (45 CFR § 164.514(b)(2)).
- **Resultado validado:** **24/24 verificações aprovadas**, **0,00% de deriva nos KPIs**, **0 vazamentos de PII** e *k*-anonimato final `min_k = 5` (100,00% dos registros com `k >= 5`).
- **Artefatos principais:**
  - Script reprodutível: [`scripts/anonymize_upa.py`](./scripts/anonymize_upa.py)
  - Pacote anonimizado: [`dados_anonimizados/upa_lagoa_santa_anonimizado.zip`](./dados_anonimizados/upa_lagoa_santa_anonimizado.zip)
  - Relatório automático de validação: [`docs/RELATORIO_VALIDACAO_ANONIMIZACAO.md`](./docs/RELATORIO_VALIDACAO_ANONIMIZACAO.md)
  - Documento de governança e texto para carta de apresentação: [`docs/GOVERNANCA_LGPD_ANONIMIZACAO.md`](./docs/GOVERNANCA_LGPD_ANONIMIZACAO.md)
  - Guia para gerar `Lagoa-Santa-Anonimizado.pbix` no Windows: [`powerbi/guia_atualizacao_pbix.md`](./powerbi/guia_atualizacao_pbix.md)

## Entregáveis na Release `v1.0.0`

Por política de privacidade (LGPD) e curadoria executiva, apenas o **documento executivo final** fica disponível para download público na **[Release v1.0.0](https://github.com/camarajordan/upa-lagoa-santa-bi-saude/releases/tag/v1.0.0)**:

- `Etapa7.pdf` (documento executivo final, auditado com zero nomes reais de pacientes ou médicos)

Demais entregas intermediárias e o painel Power BI em versão anonimizada podem ser solicitados via WhatsApp `(31) 97160-1204`.

## Aviso de privacidade

O arquivo bruto `Lagoa-Santa-Final.pbix` foi **removido** das Releases do GitHub e permanece apenas em backup privado local. Os dados disponíveis neste repositório (`dados_anonimizados/upa_lagoa_santa_anonimizado.zip`) passaram por anonimização irreversível (ISO/IEC 20889:2018, LGPD Arts. 11 e 12, *k*-anonimato mínimo `k = 5`).

---

**Autor:** Jordan Câmara.
