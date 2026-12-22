from pathlib import Path

import pytest
from conftest import default_log_lines, make_bu_bytes, make_log_7z

from dataurnas.analyzer.batch import BatchAnalyzer, aptos_da_secao
from dataurnas.database.rows import SECOES_COLUMNS, extract_rows


def test_find_e_locate(raw_tree):
    an = BatchAnalyzer(raw_dir=raw_tree)
    assert len(an.find_bu_files()) == 3
    secs = an.find_sections()
    assert len(secs) == 2 and secs == sorted(secs)
    loc = an.locate(secs[0])
    assert loc == {"uf": "am", "municipio": "02291", "zona": "0005", "secao": "0010"}


def test_locate_com_raw_no_caminho_pai(tmp_path):
    # Um diretório "raw" acima de raw_dir não pode confundir a extração
    base = tmp_path / "raw" / "x" / "data" / "raw"
    sec = base / "sp" / "1" / "2" / "3"
    sec.mkdir(parents=True)
    loc = BatchAnalyzer(raw_dir=base).locate(sec)
    assert loc == {"uf": "sp", "municipio": "1", "zona": "2", "secao": "3"}


def test_secao_id_e_pleito(raw_tree):
    an = BatchAnalyzer(raw_dir=raw_tree)
    ids = sorted(an.secao_id_for(f) for f in an.find_bu_files())
    assert ids == ["1T/am/02291/0005/0010", "1T/sp/71072/0001/0001", "2T/am/02291/0005/0010"]
    assert BatchAnalyzer.pleito_to_turno("") == 1


def test_pleito_desconhecido_avisa(caplog):
    assert BatchAnalyzer.pleito_to_turno("999") == 1
    assert "desconhecido" in caplog.text


def test_analyze_section_t2_filtra_log_do_t1(raw_tree):
    an = BatchAnalyzer(raw_dir=raw_tree)
    sec = raw_tree / "am" / "02291" / "0005" / "0010"
    res = an.analyze_section(sec, bu_file=sec / "o00407-0229100050010.bu")
    assert res["turno"] == 2
    assert res["log_events"]["reboots"] == 0
    assert res["log_timing"]["hora_abertura"].startswith("30/10/2022")
    assert res["modelo"] == "2020"
    # Eirunepé (UTC-5): abertura às 07:00 locais = 09:00 de Brasília -> A04
    assert "A04" in {i.codigo for i in res["issues"]}
    assert all(i.uf == "am" and i.secao == "0010" for i in res["issues"])


def test_bu_invalido_vira_issue_e02(raw_tree):
    sec = raw_tree / "sp" / "71072" / "0001" / "0001"
    bu = sec / "o00406-7107200010001.bu"
    bu.write_bytes(b"\x00\x01lixo")
    res = BatchAnalyzer(raw_dir=raw_tree).analyze_section(sec, bu_file=bu)
    assert res["bu_obj"] is None
    assert [i.codigo for i in res["issues"]] == ["E02"]


def test_analyze_all_agrega_por_turno(raw_tree, capsys):
    an = BatchAnalyzer(raw_dir=raw_tree)
    res = an.analyze_all()
    assert res["total_secoes"] == 3
    cand = res["votacao"]["votos_por_candidato"]
    assert cand[1]["BR"]["Presidente"][0]["votos"] == 240  # 120 + 120
    assert cand[2]["BR"]["Presidente"][0]["votos"] == 130
    assert cand[1]["am"]["Governador"][0]["votos"] == 150
    assert cand[1]["sp"]["Governador"][0]["votos"] == 150
    an.print_report(res)
    out = capsys.readouterr().out
    assert "Presidente (1º turno)" in out and "Presidente (2º turno)" in out


def test_verify_hashes_opcional(raw_tree, monkeypatch):
    from dataurnas.analyzer.integrity import IntegrityAnalyzer

    chamadas = []
    monkeypatch.setattr(IntegrityAnalyzer, "check_section_hashes",
                        lambda self, d, prefixo: chamadas.append((d, prefixo)) or ([], 0))
    sec = raw_tree / "sp" / "71072" / "0001" / "0001"
    BatchAnalyzer(raw_dir=raw_tree).analyze_section(sec)
    assert chamadas == []
    BatchAnalyzer(raw_dir=raw_tree, verify_hashes=True).analyze_section(sec)
    assert chamadas == [(sec, "o00406-7107200010001")]


def test_aptos_vem_da_eleicao_de_presidente():
    """Voters in transit: the state election comes first and has fewer voters."""
    loc = {"uf": "sp", "municipio": "71072", "zona": "0001", "secao": "0001"}
    res = BatchAnalyzer().analyze_section_bytes(
        loc, make_bu_bytes(aptos=300, aptos_estadual=200), turno=1)
    linha = dict(zip(SECOES_COLUMNS, extract_rows(res).secao, strict=True))
    assert (linha["eleitores_aptos"], linha["comparecimento"]) == (300, 235)
    assert linha["pct_abstencao"] == 21.67


def test_biometria_de_2022_desconta_os_liberados_por_codigo(raw_tree):
    """2022 BU: the fingerprint count (230) includes the voters released by code (5)."""
    an = BatchAnalyzer(raw_dir=raw_tree)
    bu = next(iter(an.find_bu_files("sp")))
    linha = dict(zip(SECOES_COLUMNS, extract_rows(an.analyze_section(bu.parent)).secao, strict=True))
    assert (linha["lib_codigo"], linha["comp_biometrico"]) == (5, 230)
    assert linha["pct_biometria"] == 97.83  # (230 - 5) / 230
    res = an.analyze_all()
    assert res["biometria_por_uf"]["am"]["com_biometria"] == 460
    assert res["biometria_por_uf_pct"]["am"] == {"pct_biometria": 97.83, "pct_codigo": 2.17}


def test_biometria_de_2026_soma_os_dois_campos():
    """2026 BU (v2): the two counts are separate."""
    bu = Path(__file__).parent / "ele2026" / "fixtures" / "bu_ac_m01066_z0004_s0077.bin"
    loc = {"uf": "ac", "municipio": "01066", "zona": "0004", "secao": "0077"}
    res = BatchAnalyzer().analyze_section_bytes(loc, bu.read_bytes())
    linha = dict(zip(SECOES_COLUMNS, extract_rows(res).secao, strict=True))
    assert linha["pct_biometria"] == 94.22  # 212 / (212 + 13)


@pytest.mark.parametrize(("tipo", "reserva"), [
    ("secao", False), ("reservaSecao", True), ("reservaEncerrandoSecao", True)])
def test_is_reserva_cobre_os_dois_tipos_de_urna_de_reserva(tipo, reserva):
    loc = {"uf": "sp", "municipio": "71072", "zona": "0001", "secao": "0001"}
    res = BatchAnalyzer().analyze_section_bytes(loc, make_bu_bytes(tipo_urna=tipo))
    linha = dict(zip(SECOES_COLUMNS, extract_rows(res).secao, strict=True))
    assert linha["is_reserva"] is reserva


def test_aptos_sem_presidente_usa_o_maior():
    eleicoes = [{"aptos": 200, "cargos": [{"codigo": 3}]},
                {"aptos": 210, "cargos": [{"codigo": 11}]}]
    assert aptos_da_secao(eleicoes) == 210
    assert aptos_da_secao([]) == 0


@pytest.mark.parametrize("fase", ["simulado", "treinamento"])
def test_bu_nao_oficial_fica_fora_dos_totais(fase):
    loc = {"uf": "sp", "municipio": "71072", "zona": "0001", "secao": "0001"}
    res = BatchAnalyzer().analyze_section_bytes(loc, make_bu_bytes(fase=fase))
    assert res["bu_obj"] is None and res["bu"] is None
    assert [i.codigo for i in res["issues"]] == ["E02"]
    assert fase in res["issues"][0].detalhes["erro"]


def test_log_ilegivel_vira_e01_e_nulos(raw_tree):
    sec = raw_tree / "am" / "02291" / "0005" / "0010"
    (sec / "o00406-0229100050010.logjez").write_bytes(b"7z\xbc\xaf\x27\x1clixo")
    res = BatchAnalyzer(raw_dir=raw_tree).analyze_section(
        sec, bu_file=sec / "o00406-0229100050010.bu")
    assert "E01" in {i.codigo for i in res["issues"]}
    linha = dict(zip(SECOES_COLUMNS, extract_rows(res).secao, strict=True))
    assert linha["votos_log"] is None and linha["reboots"] is None


def test_nomes_de_2026(tmp_path):
    bu = tmp_path / "ac" / "01007" / "0009" / "0001" / "o03221ac0100700090001-bu.dat"
    assert BatchAnalyzer.extract_pleito_from_filename(bu) == "3221"
    assert BatchAnalyzer.extract_pleito_from_filename(bu.with_name("o03221-1-bu.dat")) == "3221"
    assert BatchAnalyzer.pleito_to_date("3221") == "25/10/2026"
    assert BatchAnalyzer(raw_dir=tmp_path).secao_id_for(bu) == "2T/ac/01007/0009/0001"


def test_analise_em_lote_recusa_2026(raw_tree):
    sec = raw_tree / "sp" / "71072" / "0001" / "0001"
    (sec / "o03220sp7107200010001-bu.dat").write_bytes(b"x")
    with pytest.raises(ValueError, match="scripts/ele2026"):
        BatchAnalyzer(raw_dir=raw_tree).analyze_all()


@pytest.mark.parametrize(("nome", "mensagem"), [
    ("o03220sp7107200010001-bu.dat", "scripts/ele2026"),
    ("o00452-7107200010001.bu", "mais de uma eleição"),
])
def test_busca_de_bus_recusa_eleicoes_que_se_misturam(raw_tree, nome, mensagem):
    """The scripts call find_bu_files directly, so the refusal lives there."""
    (raw_tree / "sp" / "71072" / "0001" / "0001" / nome).write_bytes(b"x")
    with pytest.raises(ValueError, match=mensagem):
        BatchAnalyzer(raw_dir=raw_tree).find_bu_files()


def test_log_sem_linha_do_dia_do_turno_conta_como_nao_lido(raw_tree):
    sec = raw_tree / "am" / "02291" / "0005" / "0010"
    log = sec / "o00407-0229100050010.logjez"
    log.unlink()
    make_log_7z(log, default_log_lines())  # first round only
    res = BatchAnalyzer(raw_dir=raw_tree).analyze_section(
        sec, bu_file=sec / "o00407-0229100050010.bu")
    assert "E01" in {i.codigo for i in res["issues"]}
    assert res["log_events"] is None


def test_fixture_reutilizavel():
    assert make_bu_bytes()[:1] == b"\x30"
