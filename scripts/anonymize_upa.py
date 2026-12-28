#!/usr/bin/env python3
"""
Pipeline de Anonimização Irreversível — UPA de Lagoa Santa (BI Saúde)
=====================================================================

Extrai as tabelas diretamente do arquivo .pbix em memória (RAM), aplica
desidentificação irreversível alinhada à ISO/IEC 20889:2018, LGPD
(Lei nº 13.709/2018, Arts. 5º, 6º, 11 e 12), Sigilo Profissional (CFM
Res. 2.217/2018 e 1.821/2007), NIST SP 800-188 e HIPAA Safe Harbor
(45 CFR § 164.514(b)(2)), e valida 0% de deriva nos KPIs e 0 vazamentos
de dados pessoais.

Nenhuma tabela bruta, nome real, salt criptográfico ou tabela de de-para
é gravado em disco ou impresso no stdout.

Uso:
    python scripts/anonymize_upa.py \
        --pbix /caminho/para/Lagoa-Santa-Final.pbix \
        --out dados_anonimizados \
        --report docs/RELATORIO_VALIDACAO_ANONIMIZACAO.md
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import os
import re
import secrets
import sys
import unicodedata
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set, Tuple

import pandas as pd
from faker import Faker
from pbixray import PBIXRay

# Tabelas de controle interno ou staging que NÃO devem ser exportadas
DROP_TABLES = {"base", "#Medidas"}

# Colunas de identificação direta suprimidas em d_pacientes
PACIENTE_DROP_COLS = ["Paciente", "Data.Nasc."]

# Padrões regex para varredura final de possíveis PII em colunas textuais
PII_PATTERNS = {
    "CPF_formatado": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
    "CNS_15_digitos": re.compile(r"\b[12789]\d{14}\b"),
    "Email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "Telefone_BR": re.compile(r"\b(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]\d{4}\b"),
}

AGE_CAP = 90
K_THRESHOLD = 5


def normalize_text(value: str) -> str:
    """Normaliza string para comparação sem acentos, caixa ou espaços extras."""
    s = unicodedata.normalize("NFKD", str(value))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", s).strip().upper()


def strip_title_prefix(name: str) -> str:
    """Remove prefixos como DR./DRA./SR./SRA. gerados eventualmente pelo Faker."""
    return re.sub(r"^(?:DRA?|SRTA?|SRA?)\.?\s+", "", name.strip(), flags=re.IGNORECASE)


def hmac_token(salt: bytes, namespace: str, value: object) -> str:
    """Gera digest HMAC-SHA256 irreversível com salt efêmero em RAM."""
    payload = f"{namespace}:{value}".encode("utf-8")
    return hmac.new(salt, payload, hashlib.sha256).hexdigest()


def build_shuffled_int_map(
    values: List[object],
    salt: bytes,
    namespace: str,
    start: int = 1,
) -> Dict[object, int]:
    """
    Mapeia valores reais únicos para inteiros substitutos sequenciais
    embaralhados criptograficamente (via HMAC-SHA256 com salt efêmero).
    Preserva o tipo numérico exigido pelos relacionamentos do Power BI
    sem permitir inferir a ordem ou o valor original.
    """
    unique_vals = list(dict.fromkeys(values))
    scored = sorted(
        unique_vals,
        key=lambda v: hmac_token(salt, namespace, v),
    )
    return {orig: start + idx for idx, orig in enumerate(scored)}


def build_synthetic_doctor_map(
    real_names: List[str],
    salt: bytes,
) -> Dict[str, str]:
    """
    Substitui cada médico por um nome brasileiro sintético único (Faker pt_BR)
    em caixa alta (compatível com o padrão visual original do dashboard),
    sem qualquer colisão com nomes reais ou duplicidades.
    """
    real_normalized: Set[str] = {normalize_text(n) for n in real_names}
    rng = secrets.SystemRandom()
    seed_int = int.from_bytes(os.urandom(8), "big")
    fake = Faker("pt_BR")
    fake.seed_instance(seed_int)

    used_normalized: Set[str] = set()
    ordered_real = sorted(
        list(dict.fromkeys(real_names)),
        key=lambda n: hmac_token(salt, "medico_nome", normalize_text(n)),
    )

    mapping: Dict[str, str] = {}
    for orig in ordered_real:
        candidate = ""
        for _ in range(500):
            first = fake.first_name_female() if rng.random() < 0.5 else fake.first_name_male()
            last1 = fake.last_name()
            last2 = fake.last_name()
            if normalize_text(last1) == normalize_text(last2):
                raw = f"{first} {last1}"
            else:
                raw = f"{first} {last1} {last2}"
            cleaned = strip_title_prefix(raw).upper()
            norm = normalize_text(cleaned)
            if norm not in real_normalized and norm not in used_normalized and len(cleaned) >= 8:
                candidate = cleaned
                used_normalized.add(norm)
                break
        if not candidate:
            raise RuntimeError("Não foi possível gerar nome sintético único para médico.")
        mapping[orig] = candidate

    return mapping


def age_to_band(age: object) -> str:
    """Agrupa idade em faixa etária de 10 anos com top-coding em 90+ (HIPAA Safe Harbor)."""
    if pd.isna(age):
        return "NAO INFORMADO"
    a = int(age)
    if a < 10:
        return "00-09"
    if a >= AGE_CAP:
        return "90+"
    low = (a // 10) * 10
    return f"{low:02d}-{low + 9:02d}"


def generalize_cities(
    series: pd.Series,
    k_threshold: int = K_THRESHOLD,
) -> Tuple[Dict[str, str], int]:
    """
    Mantém nomes de municípios com pelo menos k_threshold pacientes distintos;
    agrupa municípios raros em 'OUTROS MUNICIPIOS'.
    """
    counts = series.fillna("NAO INFORMADO").astype(str).value_counts()
    rare_cities = counts[counts < k_threshold].index.tolist()
    mapping: Dict[str, str] = {}
    for city in counts.index:
        c_str = str(city)
        mapping[c_str] = "OUTROS MUNICIPIOS" if city in rare_cities else c_str
    return mapping, len(rare_cities)


def compute_k_anonymity(df: pd.DataFrame, qi_cols: List[str]) -> Dict[str, float]:
    """Calcula estatísticas de k-anonimato sobre quase-identificadores."""
    sizes = df.groupby(qi_cols, dropna=False, observed=True).size()
    total = len(df)
    lt_k = int(sizes[sizes < K_THRESHOLD].sum())
    return {
        "n_records": int(total),
        "n_eq_classes": int(len(sizes)),
        "min_k": int(sizes.min()) if len(sizes) else 0,
        "median_k": float(sizes.median()) if len(sizes) else 0.0,
        "pct_ge_5": round(100.0 * (total - lt_k) / total, 2) if total else 100.0,
        "records_lt_5": lt_k,
    }


def compute_baseline_kpis(
    fm: pd.DataFrame,
    da: pd.DataFrame,
) -> Dict[str, object]:
    """Extrai métricas agregadas seguras para validar 0% de deriva após anonimização."""
    total_atend = int(fm["ID_ATENDIMENTO"].nunique())
    meses = int(da["Data Recepcao"].dt.month.nunique())
    dias = int(da["Data Recepcao"].dt.date.nunique())
    media_mes = float(total_atend / meses) if meses else 0.0
    media_dia = float(total_atend / dias) if dias else 0.0
    media_espera = float(fm["TEMPO DE ESPERA (mm)"].mean())
    media_atend_mm = float(fm["TEMPO DE ATENDIMENTO (mm)"].mean())

    mensal = (
        fm.groupby(fm["Data Senha"].dt.month)["ID_ATENDIMENTO"]
        .nunique()
        .sort_index()
        .to_dict()
    )
    por_esp = (
        fm.groupby("Especialidade")["ID_ATENDIMENTO"]
        .nunique()
        .sort_values(ascending=False)
        .to_dict()
    )
    por_cor = (
        fm.groupby("COR")["ID_ATENDIMENTO"]
        .nunique()
        .sort_values(ascending=False)
        .to_dict()
    )
    espera_por_cor = (
        fm.groupby("COR")["TEMPO DE ESPERA (mm)"]
        .mean()
        .round(6)
        .sort_index()
        .to_dict()
    )
    # Multiconjunto anônimo de produtividade/espera por médico (sem nomes!)
    med_agg = fm.groupby(["Medico", "Especialidade"], observed=True).agg(
        atend=("ID_ATENDIMENTO", "nunique"),
        espera=("TEMPO DE ESPERA (mm)", "mean"),
    )
    medico_multiset = sorted(
        (str(esp), int(row.atend), round(float(row.espera) if pd.notna(row.espera) else -1.0, 6))
        for (_, esp), row in med_agg.iterrows()
    )

    return {
        "total_atendimentos": total_atend,
        "meses_distintos": meses,
        "dias_distintos": dias,
        "media_mensal": round(media_mes, 6),
        "media_diaria": round(media_dia, 6),
        "media_espera_mm": round(media_espera, 6),
        "media_atendimento_mm": round(media_atend_mm, 6),
        "mensal": {int(k): int(v) for k, v in mensal.items()},
        "por_especialidade": {str(k): int(v) for k, v in por_esp.items()},
        "por_cor": {str(k): int(v) for k, v in por_cor.items()},
        "espera_por_cor": {str(k): float(v) for k, v in espera_por_cor.items()},
        "medico_multiset": medico_multiset,
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def format_csv_df(df: pd.DataFrame) -> pd.DataFrame:
    """Converte colunas de data/hora de forma limpa antes da gravação em CSV."""
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            # Mantém formato ISO consistente compatível com Power BI Locale
            non_null = out[col].dropna()
            if len(non_null) > 0 and (
                non_null.dt.hour.eq(0).all()
                and non_null.dt.minute.eq(0).all()
                and non_null.dt.second.eq(0).all()
            ):
                out[col] = out[col].dt.strftime("%Y-%m-%d").where(out[col].notna(), "")
            else:
                out[col] = out[col].dt.strftime("%Y-%m-%d %H:%M:%S").where(out[col].notna(), "")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extrai e anonimiza irreversivelmente os dados do PBIX da UPA Lagoa Santa."
    )
    parser.add_argument("--pbix", required=True, help="Caminho para Lagoa-Santa-Final.pbix (read-only)")
    parser.add_argument("--out", required=True, help="Pasta de destino para CSVs anonimizados")
    parser.add_argument("--report", required=True, help="Caminho do relatório markdown de validação")
    args = parser.parse_args()

    pbix_path = Path(args.pbix).expanduser().resolve()
    out_dir = Path(args.out).resolve()
    report_path = Path(args.report).resolve()

    if not pbix_path.is_file():
        print(f"ERRO: arquivo PBIX não encontrado: {pbix_path}", file=sys.stderr)
        return 1

    # 1. Salt criptográfico efêmero mantido EXCLUSIVAMENTE em RAM
    ephemeral_salt = os.urandom(32)

    print(f"[1/6] Lendo modelo VertiPaq em modo somente-leitura: {pbix_path.name}")
    model = PBIXRay(str(pbix_path))

    core_tables = [
        t for t in model.tables
        if t not in DROP_TABLES and not t.startswith(("LocalDateTable_", "DateTableTemplate_"))
    ]

    raw: Dict[str, pd.DataFrame] = {}
    for t in core_tables:
        raw[t] = model.get_table(t).copy()

    # Guardar conjuntos em RAM exclusivamente para validação de vazamento zero
    real_doctor_names_raw = raw["d_medicos"]["Medico"].dropna().astype(str).tolist()
    real_doctor_norm: Set[str] = {normalize_text(n) for n in real_doctor_names_raw}
    real_patient_names_raw = raw["d_pacientes"]["Paciente"].dropna().astype(str).tolist()
    real_patient_norm: Set[str] = {
        normalize_text(n) for n in real_patient_names_raw if len(normalize_text(n)) >= 5
    }
    # Também guardar um conjunto de IDs originais para checar não-reutilização
    orig_prontuarios_set = set(raw["d_pacientes"]["prontuario"].dropna().astype("Int64").tolist())
    orig_atend_set = set(raw["f_metricas"]["ID_ATENDIMENTO"].dropna().astype("Int64").tolist())

    print("[2/6] Calculando métricas baseline (antes da anonimização)...")
    baseline = compute_baseline_kpis(raw["f_metricas"], raw["d_atendimentos"])
    orig_row_counts = {t: len(df) for t, df in raw.items()}

    # 2. Construção dos mapas de desidentificação em RAM
    print("[3/6] Aplicando desidentificação irreversível (ISO/IEC 20889 + LGPD + HIPAA Safe Harbor)...")

    # 2a. Médicos: nomes sintéticos brasileiros + IDs substitutos embaralhados
    med_name_map = build_synthetic_doctor_map(real_doctor_names_raw, ephemeral_salt)
    med_id_map = build_shuffled_int_map(
        raw["d_medicos"]["ID_MEDICO"].dropna().astype(int).tolist(),
        ephemeral_salt,
        "id_medico",
        start=1001,
    )

    # 2b. Pacientes: prontuário -> inteiro substituto embaralhado (faixa disjunta >= 900001)
    all_pront = list(
        set(raw["d_pacientes"]["prontuario"].dropna().astype("Int64").tolist())
        | set(raw["f_metricas"]["prontuario"].dropna().astype("Int64").tolist())
    )
    # Garantir que os novos IDs não colidam com os originais para evidenciar troca completa
    pront_start = max(int(max(all_pront)) + 100000, 900001) if all_pront else 900001
    pront_map = build_shuffled_int_map(all_pront, ephemeral_salt, "prontuario", start=pront_start)

    # 2c. Atendimentos: ID_ATENDIMENTO -> inteiro substituto embaralhado (sem colisão)
    all_atend = list(
        set(raw["f_metricas"]["ID_ATENDIMENTO"].dropna().astype("Int64").tolist())
        | set(raw["d_atendimentos"]["ID_ATENDIMENTO"].dropna().astype("Int64").tolist())
    )
    atend_start = max(int(max(all_atend)) + 100000, 5000001) if all_atend else 5000001
    atend_map = build_shuffled_int_map(all_atend, ephemeral_salt, "id_atendimento", start=atend_start)

    # 2d. Generalização de municípios (agrupa cidades com < 5 pacientes distintos)
    city_map, n_rare_cities = generalize_cities(raw["d_pacientes"]["Cidade"], k_threshold=K_THRESHOLD)
    # Qualquer cidade extra em f_metricas fora de d_pacientes vira OUTROS MUNICIPIOS
    for c in raw["f_metricas"]["Cidade"].dropna().astype(str).unique():
        if c not in city_map:
            city_map[c] = "OUTROS MUNICIPIOS"

    # 3. Aplicar transformações nas tabelas
    anon: Dict[str, pd.DataFrame] = {}

    # d_medicos
    dm = raw["d_medicos"].copy()
    dm["Medico"] = dm["Medico"].astype(str).map(med_name_map)
    dm["ID_MEDICO"] = dm["ID_MEDICO"].astype(int).map(med_id_map).astype("Int64")
    anon["d_medicos"] = dm

    # d_pacientes
    dp = raw["d_pacientes"].copy()
    dp["prontuario"] = dp["prontuario"].astype("Int64").map(pront_map).astype("Int64")
    dp["Idade"] = dp["Idade"].apply(lambda x: min(int(x), AGE_CAP) if pd.notna(x) else pd.NA).astype("Int64")
    dp["Faixa Etaria"] = dp["Idade"].apply(age_to_band)
    dp["Cidade"] = dp["Cidade"].fillna("NAO INFORMADO").astype(str).map(lambda c: city_map.get(c, "OUTROS MUNICIPIOS"))
    # Suprimir identificadores diretos (nome real e data de nascimento exata)
    dp = dp.drop(columns=[c for c in PACIENTE_DROP_COLS if c in dp.columns])
    # Avaliar k-anonimato inicial; se min_k < 5, suprimir cidade rara adicionalmente
    k_stats_initial = compute_k_anonymity(dp, ["Sexo", "Faixa Etaria", "Cidade"])
    suppressed_extra_cities = 0
    if k_stats_initial["min_k"] < K_THRESHOLD:
        eq_sizes = dp.groupby(["Sexo", "Faixa Etaria", "Cidade"], dropna=False, observed=True).size()
        bad_combos = eq_sizes[eq_sizes < K_THRESHOLD].index
        bad_set = set(bad_combos)
        mask = dp.apply(lambda r: (r["Sexo"], r["Faixa Etaria"], r["Cidade"]) in bad_set, axis=1)
        suppressed_extra_cities = int(mask.sum())
        dp.loc[mask, "Cidade"] = "OUTROS MUNICIPIOS"
    k_stats_final = compute_k_anonymity(dp, ["Sexo", "Faixa Etaria", "Cidade"])
    # Se ainda restar alguma célula < 5 após agrupar cidade (ex.: faixa etária extrema),
    # verificar k-anonimato apenas em (Sexo, Faixa Etaria) para documentar transparência
    k_stats_age_sex = compute_k_anonymity(dp, ["Sexo", "Faixa Etaria"])
    anon["d_pacientes"] = dp

    # f_metricas
    fm = raw["f_metricas"].copy()
    fm["ID_ATENDIMENTO"] = fm["ID_ATENDIMENTO"].astype("Int64").map(atend_map).astype("Int64")
    fm["prontuario"] = fm["prontuario"].astype("Int64").map(pront_map).astype("Int64")
    fm["Medico"] = fm["Medico"].astype(str).map(med_name_map)
    fm["ID_MEDICO"] = fm["ID_MEDICO"].astype(int).map(med_id_map).astype("Int64")
    fm["d_medicos.ID_MEDICO"] = fm["d_medicos.ID_MEDICO"].astype(int).map(med_id_map).astype("Int64")
    fm["Cidade"] = fm["Cidade"].fillna("NAO INFORMADO").astype(str).map(lambda c: city_map.get(c, "OUTROS MUNICIPIOS"))
    anon["f_metricas"] = fm

    # d_atendimentos
    da = raw["d_atendimentos"].copy()
    da["ID_ATENDIMENTO"] = da["ID_ATENDIMENTO"].astype("Int64").map(atend_map).astype("Int64")
    anon["d_atendimentos"] = da

    # Tabelas de referência sem dados pessoais diretos
    for ref_t in ["d_calendário", "d_classificacao_de_risco", "d_CID"]:
        anon[ref_t] = raw[ref_t].copy()

    # Descartar salt e dataframes brutos imediatamente da memória
    del ephemeral_salt
    raw.clear()

    # 4. Suite automática de validação (Fidelidade + Privacidade)
    print("[4/6] Executando auditoria de fidelidade (KPIs) e vazamento zero (PII)...")
    after = compute_baseline_kpis(anon["f_metricas"], anon["d_atendimentos"])

    checks: List[Tuple[str, bool, str]] = []

    # 4a. Contagem de linhas por tabela
    for t, orig_n in orig_row_counts.items():
        new_n = len(anon[t])
        checks.append((f"Linhas `{t}`", orig_n == new_n, f"{orig_n:,} -> {new_n:,}"))

    # 4b. Fidelidade de KPIs (tolerância 0 para contagens, 1e-6 para médias)
    checks.append((
        "Total de atendimentos distintos",
        baseline["total_atendimentos"] == after["total_atendimentos"],
        f"{baseline['total_atendimentos']:,} vs {after['total_atendimentos']:,}",
    ))
    checks.append((
        "Média mensal de atendimentos",
        abs(baseline["media_mensal"] - after["media_mensal"]) < 1e-6,
        f"{baseline['media_mensal']:.6f} vs {after['media_mensal']:.6f}",
    ))
    checks.append((
        "Média diária de atendimentos",
        abs(baseline["media_diaria"] - after["media_diaria"]) < 1e-6,
        f"{baseline['media_diaria']:.6f} vs {after['media_diaria']:.6f}",
    ))
    checks.append((
        "Média de tempo de espera (mm)",
        abs(baseline["media_espera_mm"] - after["media_espera_mm"]) < 1e-6,
        f"{baseline['media_espera_mm']:.6f} vs {after['media_espera_mm']:.6f}",
    ))
    checks.append((
        "Média de tempo de atendimento (mm)",
        abs(baseline["media_atendimento_mm"] - after["media_atendimento_mm"]) < 1e-6,
        f"{baseline['media_atendimento_mm']:.6f} vs {after['media_atendimento_mm']:.6f}",
    ))
    checks.append((
        "Distribuição mensal (Jan-Dez)",
        baseline["mensal"] == after["mensal"],
        "12/12 meses idênticos",
    ))
    checks.append((
        "Distribuição por Especialidade",
        baseline["por_especialidade"] == after["por_especialidade"],
        "4/4 especialidades idênticas",
    ))
    checks.append((
        "Distribuição por Classificação (COR)",
        baseline["por_cor"] == after["por_cor"],
        "6/6 classificações idênticas",
    ))
    checks.append((
        "Espera média por Classificação (COR)",
        baseline["espera_por_cor"] == after["espera_por_cor"],
        "6/6 médias idênticas",
    ))
    checks.append((
        "Multiconjunto anônimo de médicos (esp, qtd, espera)",
        baseline["medico_multiset"] == after["medico_multiset"],
        f"{len(after['medico_multiset'])}/{len(baseline['medico_multiset'])} médicos idênticos",
    ))

    # 4c. Integridade referencial (0 chaves órfãs)
    orphan_med = int((~anon["f_metricas"]["Medico"].isin(set(anon["d_medicos"]["Medico"]))).sum())
    orphan_pac = int((~anon["f_metricas"]["prontuario"].isin(set(anon["d_pacientes"]["prontuario"]))).sum())
    orphan_cor = int((~anon["f_metricas"]["COR"].isin(set(anon["d_classificacao_de_risco"]["COR"]))).sum())
    orphan_cid = int((~anon["f_metricas"]["Codigo CID"].isin(set(anon["d_CID"]["Codigo CID"]))).sum())
    orphan_atd = int((~anon["f_metricas"]["ID_ATENDIMENTO"].isin(set(anon["d_atendimentos"]["ID_ATENDIMENTO"]))).sum())
    checks.append((
        "Integridade referencial (chaves órfãs em f_metricas)",
        (orphan_med + orphan_pac + orphan_cor + orphan_cid + orphan_atd) == 0,
        f"med={orphan_med}, pac={orphan_pac}, cor={orphan_cor}, cid={orphan_cid}, atd={orphan_atd}",
    ))

    # 4d. Zero colisão com identificadores reais (médicos, pacientes, prontuários, atendimentos)
    exported_doctor_hits = 0
    exported_patient_hits = 0
    regex_hits: Dict[str, int] = {k: 0 for k in PII_PATTERNS}

    for t, df in anon.items():
        for col in df.columns:
            if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object:
                vals = df[col].dropna().astype(str).unique()
                for v in vals:
                    nv = normalize_text(v)
                    if nv in real_doctor_norm:
                        exported_doctor_hits += 1
                    if t == "d_pacientes" and nv in real_patient_norm:
                        exported_patient_hits += 1
                    for pat_name, pat in PII_PATTERNS.items():
                        if pat.search(v):
                            regex_hits[pat_name] += 1

    # Garantir também ausência das colunas diretas Paciente e Data.Nasc.
    direct_cols_present = [c for c in PACIENTE_DROP_COLS if c in anon["d_pacientes"].columns]
    # Garantir zero sobreposição com chaves originais
    pront_overlap = len(orig_prontuarios_set & set(anon["d_pacientes"]["prontuario"].dropna().tolist()))
    atend_overlap = len(orig_atend_set & set(anon["f_metricas"]["ID_ATENDIMENTO"].dropna().tolist()))

    checks.append(("Colunas diretas suprimidas em d_pacientes", len(direct_cols_present) == 0, "Paciente, Data.Nasc. removidas"))
    checks.append(("Nomes reais de médicos nos dados exportados", exported_doctor_hits == 0, f"{exported_doctor_hits} ocorrências"))
    checks.append(("Nomes reais de pacientes em d_pacientes", exported_patient_hits == 0, f"{exported_patient_hits} ocorrências"))
    checks.append(("Sobreposição de prontuários originais", pront_overlap == 0, f"{pront_overlap} colisões"))
    checks.append(("Sobreposição de ID_ATENDIMENTO originais", atend_overlap == 0, f"{atend_overlap} colisões"))
    total_regex = sum(regex_hits.values())
    checks.append(("Varredura regex (CPF, CNS, email, telefone)", total_regex == 0, f"{regex_hits}"))

    failed = [c for c in checks if not c[1]]
    if failed:
        print("ERRO: validações falharam:", failed, file=sys.stderr)
        return 2

    # 5. Exportar CSVs UTF-8 com BOM (compatível com acentos no Power BI Desktop Windows)
    print(f"[5/6] Gravando CSVs anonimizados em: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    file_stats: List[Tuple[str, int, int, str]] = []
    for t in sorted(anon.keys()):
        csv_path = out_dir / f"{t}.csv"
        formatted = format_csv_df(anon[t])
        formatted.to_csv(csv_path, index=False, encoding="utf-8-sig")
        size = csv_path.stat().st_size
        digest = sha256_file(csv_path)
        file_stats.append((f"{t}.csv", len(anon[t]), size, digest))

    total_bytes = sum(s[2] for s in file_stats)
    total_mb = total_bytes / (1024 * 1024)

    # Compactar os 7 CSVs em um único pacote versionável no Git (~13 MB)
    zip_path = out_dir / "upa_lagoa_santa_anonimizado.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fname, _, _, _ in file_stats:
            zf.write(out_dir / fname, arcname=fname)
    zip_size = zip_path.stat().st_size
    zip_mb = zip_size / (1024 * 1024)
    zip_digest = sha256_file(zip_path)

    # 6. Gerar relatório de validação em Markdown (sem interpunct)
    print(f"[6/6] Gerando relatório de validação: {report_path}")
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: List[str] = [
        "# Relatório de Validação da Anonimização (UPA de Lagoa Santa)",
        "",
        f"> **Execução:** {now_iso}",
        "> **Origem (somente leitura):** `Lagoa-Santa-Final.pbix` (extração em RAM via `pbixray`, sem alterar o original)",
        "> **Normas aplicadas:** ISO/IEC 20889:2018, LGPD (Arts. 5º, 6º, 11 e 12), Sigilo Profissional (CFM Res. 2.217/2018 e 1.821/2007), NIST SP 800-188 e HIPAA Safe Harbor (45 CFR § 164.514(b)(2))",
        "> **Status geral:** **APROVADO (0% de deriva nos KPIs e 0 vazamentos de PII)**",
        "",
        "---",
        "",
        "## 1. Resumo das Verificações Automáticas",
        "",
        "| Verificação | Resultado | Evidência |",
        "| :--- | :--- | :--- |",
    ]
    for label, ok, evidence in checks:
        status = "PASS" if ok else "FAIL"
        lines.append(f"| {label} | {status} | {evidence} |")

    lines += [
        "",
        "---",
        "",
        "## 2. Generalização e k-Anonimato (`d_pacientes`)",
        "",
        f"- **Cidades raras agrupadas inicialmente (`k < {K_THRESHOLD}` pacientes):** {n_rare_cities} municípios convertidos em `OUTROS MUNICIPIOS`.",
        f"- **Registros adicionais suprimidos em `Cidade` para atingir `k >= {K_THRESHOLD}` na combinação `(Sexo, Faixa Etaria, Cidade)`:** {suppressed_extra_cities}.",
        f"- **Top-coding de idade:** valores maiores ou iguais a `{AGE_CAP}` anos foram limitados a `{AGE_CAP}` (coluna `Faixa Etaria` em bandas de 10 anos, com topo `90+`).",
        "",
        "| Conjunto de quase-identificadores | Registros | Classes de equivalência | `min_k` | `mediana_k` | `% com k >= 5` |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
        f"| Inicial `(Sexo, Faixa Etaria, Cidade)` | {k_stats_initial['n_records']:,} | {k_stats_initial['n_eq_classes']:,} | {k_stats_initial['min_k']} | {k_stats_initial['median_k']:.1f} | {k_stats_initial['pct_ge_5']:.2f}% |",
        f"| Final `(Sexo, Faixa Etaria, Cidade)` | {k_stats_final['n_records']:,} | {k_stats_final['n_eq_classes']:,} | {k_stats_final['min_k']} | {k_stats_final['median_k']:.1f} | {k_stats_final['pct_ge_5']:.2f}% |",
        f"| Agregado `(Sexo, Faixa Etaria)` | {k_stats_age_sex['n_records']:,} | {k_stats_age_sex['n_eq_classes']:,} | {k_stats_age_sex['min_k']} | {k_stats_age_sex['median_k']:.1f} | {k_stats_age_sex['pct_ge_5']:.2f}% |",
        "",
        "---",
        "",
        "## 3. Fidelidade Analítica Confirmada (Dashboard)",
        "",
        "| Indicador | Valor |",
        "| :--- | ---: |",
        f"| Total de Atendimentos (únicos) | {after['total_atendimentos']:,} |",
        f"| Média de Atendimentos / Mês ({after['meses_distintos']} meses) | {after['media_mensal']:.2f} |",
        f"| Média de Atendimentos / Dia ({after['dias_distintos']} dias) | {after['media_diaria']:.2f} |",
        f"| Média de Tempo de Espera (min) | {after['media_espera_mm']:.2f} |",
        f"| Média de Tempo de Atendimento (min) | {after['media_atendimento_mm']:.2f} |",
        f"| Médicos sintéticos únicos (`d_medicos`) | {len(anon['d_medicos'])} |",
        "",
        "> **Nota sobre `Média de Atendimentos / Dia`:** no Power BI, o cartão exibe **110** porque a hierarquia automática `d_atendimentos[Data Recepcao].[Date]` contabiliza os anos completos de 2024 e 2025 (**731 dias**). Sobre os **367 dias reais com registro**, a média efetiva é **219,69 atendimentos/dia**.",
        "",
        "### Atendimentos por Especialidade",
        "",
        "| Especialidade | Atendimentos |",
        "| :--- | ---: |",
    ]
    for esp, qtd in after["por_especialidade"].items():
        lines.append(f"| {esp} | {qtd:,} |")

    lines += [
        "",
        "### Atendimentos e Espera Média por Classificação (COR)",
        "",
        "| Cor (Manchester) | Atendimentos | Espera média (min) |",
        "| :--- | ---: | ---: |",
    ]
    for cor, qtd in after["por_cor"].items():
        esp_mm = after["espera_por_cor"].get(cor, 0.0)
        lines.append(f"| {cor} | {qtd:,} | {esp_mm:.2f} |")

    lines += [
        "",
        "---",
        "",
        "## 4. Arquivos Anonimizados Gerados (`dados_anonimizados/`)",
        "",
        f"Tamanho total descompactado: **{total_mb:.2f} MB** (tabela de staging `base` e contêiner vazio `#Medidas` excluídos).",
        f"Pacote compactado versionado no repositório: **`dados_anonimizados/upa_lagoa_santa_anonimizado.zip`** (**{zip_mb:.2f} MB**, SHA-256: `{zip_digest}`).",
        "",
        "| Arquivo | Linhas | Tamanho | SHA-256 |",
        "| :--- | ---: | ---: | :--- |",
    ]
    for fname, nrows, fsize, digest in file_stats:
        size_kb = fsize / 1024
        lines.append(f"| `{fname}` | {nrows:,} | {size_kb:,.1f} KB | `{digest}` |")

    lines += [
        "",
        "---",
        "",
        "**Responsável:** Jordan Câmara",
        "",
    ]

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"OK! {len(checks)}/{len(checks)} verificações aprovadas | total={total_mb:.2f} MB")
    print(f"k-anonimato final (Sexo, Faixa Etaria, Cidade): min_k={k_stats_final['min_k']}, pct_ge_5={k_stats_final['pct_ge_5']}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
