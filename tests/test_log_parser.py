import io
import zipfile

import py7zr
import pytest
from conftest import default_log_lines, log_line, make_log_7z

from dataurnas.models import LogEntry
from dataurnas.parsers import log as log_module
from dataurnas.parsers.log import LogParser


def test_parse_log_7z(tmp_path):
    path = make_log_7z(tmp_path / "a.logjez", default_log_lines(votos=3) + ["lixo sem formato"])
    entries = LogParser().parse(path)
    assert len(entries) == 7
    assert entries[0].data == "02/10/2022"
    assert entries[0].timestamp is not None


def test_extract_events_basico(tmp_path):
    parser = LogParser()
    entries = parser.parse(make_log_7z(tmp_path / "a.logjez", default_log_lines(votos=4)))
    ev = parser.extract_events(entries)
    assert ev["modelo"] == "2020"
    assert ev["abertura"].hora == "07:00:05"
    assert ev["encerramento"].hora == "16:00:30"
    assert ev["votos_computados"] == 4
    assert ev["reboots"] == 0


def test_filtro_turno_date_remove_eventos_do_t1(tmp_path):
    lines = default_log_lines(votos=2) + default_log_lines(data="30/10/2022", votos=3)
    parser = LogParser()
    entries = parser.parse(make_log_7z(tmp_path / "t2.logjez", lines))

    sem_filtro = parser.extract_events(entries)
    assert sem_filtro["reboots"] == 1  # falso reboot

    ev = parser.extract_events(entries, turno_date="30/10/2022")
    assert ev["reboots"] == 0
    assert ev["votos_computados"] == 3
    assert ev["abertura"].data == "30/10/2022"


def test_reboot_e_encerramento_ultimo(tmp_path):
    d = "02/10/2022"
    lines = [
        log_line(d, "07:00:00", "Urna pronta para receber votos"),
        log_line(d, "09:00:00", "Urna pronta para receber votos"),
        log_line(d, "17:00:00", "Início do Encerramento"),
        log_line(d, "17:05:00", "Início do Encerramento"),
    ]
    parser = LogParser()
    ev = parser.extract_events(parser.parse(make_log_7z(tmp_path / "r.logjez", lines)))
    assert ev["reboots"] == 1
    assert ev["abertura"].hora == "07:00:00"
    assert ev["encerramento"].hora == "17:05:00"


def test_log_acima_do_limite_e_recusado(tmp_path, monkeypatch):
    monkeypatch.setattr(log_module, "MAX_LOG_BYTES", 10)
    path = make_log_7z(tmp_path / "big.logjez", default_log_lines(votos=5))
    assert LogParser().parse(path) == []


def _pacote_7z(membros: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with py7zr.SevenZipFile(buf, "w") as archive:
        for nome, dados in membros.items():
            archive.writestr(dados, nome)
    return buf.getvalue()


def _log_bytes(*eventos: tuple[str, str]) -> bytes:
    return "\r\n".join(log_line("02/10/2022", h, d) for h, d in eventos).encode("latin-1")


def test_7z_com_log_da_urna_substituida():
    """2022: the replaced machine's log is a nested .jez whose name sorts first."""
    antiga = _log_bytes(("08:00:01", "Urna pronta para receber votos"),
                        ("08:10:00", "O voto do eleitor foi computado"))
    nova = _log_bytes(("09:50:00", "Contingência executada com sucesso"),
                      ("10:00:00", "Urna pronta para receber votos"),
                      ("10:10:00", "O voto do eleitor foi computado"),
                      ("10:12:00", "O voto do eleitor foi computado"))
    raw = _pacote_7z({
        "0123456702102022093000-01.jez": _pacote_7z({"logd.dat": antiga}),
        "logd.dat": nova,
    })
    parser = LogParser()
    ev = parser.extract_events(parser.parse_bytes(raw), turno_date="02/10/2022")
    assert ev["votos_computados"] == 3
    assert ev["abertura"].hora == "08:00:01"
    assert ev["reboots"] == 0  # another machine, although the 2022 id is the same


PRONTA = "Urna pronta para receber votos"


@pytest.mark.parametrize(("eventos", "reboots"), [
    ([("111", PRONTA), ("222", PRONTA)], 0),
    ([("111", PRONTA), ("111", PRONTA), ("222", PRONTA), ("222", PRONTA), ("222", PRONTA)], 3),
    # 2022, up to UE2015: every machine writes the same id
    ([("67305985", PRONTA), ("67305985", "Contingência executada com sucesso"),
      ("67305985", PRONTA), ("67305985", PRONTA)], 1),
    # only the memory card was replaced: same machine, so it is a restart
    ([("111", PRONTA), ("111", "Contingência de MV executada com sucesso"), ("111", PRONTA)], 1),
    # reserve machine installed before the voting started
    ([("222", "Contingência executada com sucesso"), ("222", PRONTA)], 0),
    ([], 0),
])
def test_troca_de_urna_nao_conta_como_reinicio(eventos, reboots):
    entradas = [LogEntry("02/10/2022", f"08:{i:02d}:00", "INFO", urna, "VOTA", desc)
                for i, (urna, desc) in enumerate(eventos)]
    assert LogParser().extract_events(entradas)["reboots"] == reboots


def test_limite_vale_para_a_soma_dos_aninhados(monkeypatch):
    """Each nested file fits the limit, the whole package does not."""
    monkeypatch.setattr(log_module, "MAX_LOG_BYTES", 5000)
    grande = _log_bytes(*[("08:00:00", "O voto do eleitor foi computado")] * 40)
    assert len(grande) < 5000
    for empacotar in (_pacote_7z, _pacote_zip):
        aninhado = empacotar({"logd.dat": grande})
        assert LogParser().parse_bytes(aninhado)
        assert LogParser().parse_bytes(empacotar(
            {f"0123456{i}02102022093000-01.jez": aninhado for i in range(3)})) == []


def _pacote_zip(membros: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, dados in membros.items():
            z.writestr(nome, dados)
    return buf.getvalue()


def test_zip_com_fluxo_corrompido_retorna_vazio():
    raw = bytearray(_pacote_zip({"logd.dat": bytes(range(256)) * 40}))
    ini = 30 + len("logd.dat")
    raw[ini:ini + 20] = b"\xff" * 20  # invalid deflate block: zlib.error
    assert LogParser().parse_bytes(bytes(raw)) == []


def test_log_aninhado_corrompido_nao_perde_o_log_principal(caplog):
    principal = _log_bytes(("10:00:00", "Urna pronta para receber votos"),
                           ("10:10:00", "O voto do eleitor foi computado"))
    for empacotar in (_pacote_7z, _pacote_zip):
        caplog.clear()
        nome = "0123456702102022093000" "01MI.jez"
        truncado = empacotar({"logd.dat": principal})[:60]
        raw = empacotar({nome: truncado, "logd.dat": principal})
        assert [e.hora for e in LogParser().parse_bytes(raw)] == ["10:00:00", "10:10:00"]
        assert nome in caplog.text


def test_arquivo_invalido_retorna_vazio(tmp_path):
    path = tmp_path / "x.logjez"
    path.write_bytes(b"nao e 7z")
    assert LogParser().parse(path) == []
