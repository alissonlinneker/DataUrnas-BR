"""Parser de logs da urna eletrônica (.logjez / .jez)."""

import logging
import re
from pathlib import Path
from typing import Optional

from ..models import LogEntry

logger = logging.getLogger(__name__)

# Formato de cada linha do log (separado por TAB):
# DD/MM/YYYY HH:MM:SS\tSEVERIDADE\tID_URNA\tAPLICATIVO\tDESCRICAO\tMAC
_LOG_LINE_PATTERN = re.compile(
    r"^(\d{2}/\d{2}/\d{4}) (\d{2}:\d{2}:\d{2})\t(\w+)\t(\d+)\t(\w+)\t(.+?)\t([A-Fa-f0-9]+)\s*$"
)

# Padrões de eventos relevantes
PATTERN_MODELO_URNA = re.compile(r"(?:Modelo de [Uu]rna|Modelo UE|UE)[\s:]*(\d{4})")
PATTERN_MODELO_VST = re.compile(r"avusrlibue(\d{4})\.vst")
PATTERN_ABERTURA = re.compile(r"Urna pronta para receber votos")
PATTERN_ENCERRAMENTO = re.compile(r"In[ií]cio do Encerramento")
PATTERN_ENCERRAMENTO_CONFIRMADO = re.compile(r"Procedimento de encerramento confirmado")
PATTERN_ERRO = re.compile(r"(?:ERRO|ERROR|FALHA|FAIL)", re.IGNORECASE)
PATTERN_SUBSTITUICAO = re.compile(r"(?:substitui|contingencia|conting[eê]ncia)", re.IGNORECASE)
PATTERN_AJUSTE_HORA = re.compile(r"(?:ajust|acert).*(?:hora|relogio|rel[oó]gio)", re.IGNORECASE)
PATTERN_MESARIO_ALERTA = re.compile(r"Mes[aá]rio indagado")
PATTERN_VOTO_COMPUTADO = re.compile(r"O voto do eleitor foi computado")
PATTERN_LIGADA = re.compile(r"Urna ligada em (.+)")
PATTERN_DESLIGADA = re.compile(r"Urna desligada")
PATTERN_CARGA = re.compile(r"Modo de carga da UE")
PATTERN_REBOOT = re.compile(r"In[ií]cio das opera[çc][oõ]es do logd")
# Written by the reserve urn when it takes over the section. The swap of the
# memory card alone has another text ("Contingência de MV executada...").
PATTERN_TROCA_URNA = re.compile(r"Conting[eê]ncia executada com sucesso")

# Limite de segurança para o log descompactado (logs reais têm poucos MB)
MAX_LOG_BYTES = 256 * 1024 * 1024

# First bytes of the two package formats: ZIP in 2026, 7-zip in 2022
_MAGIC_ZIP = b"PK\x03\x04"
_MAGIC_7Z = b"7z\xbc\xaf\x27\x1c"


# Nome do .jez aninhado: <8 dígitos da urna><ddmmaaaahhmmss><sufixo>.jez
_NOME_ANINHADO = re.compile(r"^\d{8}(\d{2})(\d{2})(\d{4})(\d{2})(\d{2})(\d{2})")


def _chave_aninhado(nome: str) -> tuple:
    """Ordem dos arquivos do pacote: data e hora embutida no nome (aaaammddhhmmss),
    com o nome como desempate; nomes sem data (logd.dat) vão depois."""
    m = _NOME_ANINHADO.match(Path(nome).name)
    if not m:
        return (1, "", nome)
    d, mes, a, h, mi, s = m.groups()
    return (0, a + mes + d + h + mi + s, nome)


def _sem_linhas_repetidas(textos: list[str]) -> list[str]:
    """União dos logs por linha completa, na ordem dos arquivos.

    O pacote às vezes traz o mesmo log mais de uma vez: o log corrompido é
    guardado em dupla (<urna><data>01MI.jez e 02ME.jez, cópia da memória
    interna e da mídia externa, às vezes com a MI truncada) e cada urna de
    contingência que lê a mesma mídia externa grava a sua cópia. Uma linha
    só é duplicata se for idêntica byte a byte (data, hora, urna, aplicativo,
    evento e código de verificação), então eventos iguais de urnas diferentes
    continuam contando. A união é de multiconjuntos: uma linha que aparece k
    vezes num arquivo e j vezes num anterior entra max(k, j) vezes, o que
    preserva repetições legítimas dentro do mesmo log.
    """
    vistos: dict[str, int] = {}
    saida: list[str] = []
    for texto in textos:
        locais: dict[str, int] = {}
        linhas: list[str] = []
        for ln in texto.splitlines():
            if ln.strip():
                locais[ln] = locais.get(ln, 0) + 1
                if locais[ln] <= vistos.get(ln, 0):
                    continue
            linhas.append(ln)
        for ln, n in locais.items():
            if n > vistos.get(ln, 0):
                vistos[ln] = n
        saida.append("\n".join(linhas))
    return saida


class _LimiteExcedido(ValueError):
    """The package declares more than MAX_LOG_BYTES of uncompressed data."""


def _membros(raw: bytes, saldo: list[int]) -> list[tuple[str, bytes]]:
    """Name and content of every file in a ZIP or 7-zip package.

    The declared sizes are charged to `saldo` before anything is unpacked.
    Raises _LimiteExcedido when the budget runs out, and the error of the
    archive library when the package is corrupted.
    """
    import io
    import zipfile

    def cobrar(tamanho: int) -> None:
        saldo[0] -= tamanho
        if saldo[0] < 0:
            raise _LimiteExcedido("log acima do limite descompactado")

    if raw.startswith(_MAGIC_ZIP):
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos = [i for i in z.infolist() if not i.is_dir()]
            cobrar(sum(i.file_size for i in infos))
            return [(i.filename, z.read(i)) for i in infos]

    import py7zr
    from py7zr.io import BytesIOFactory

    with py7zr.SevenZipFile(io.BytesIO(raw), mode="r") as archive:
        infos = [i for i in archive.list() if not i.is_directory]
        cobrar(sum(i.uncompressed or 0 for i in infos))
        factory = BytesIOFactory(MAX_LOG_BYTES)
        archive.extract(targets=[i.filename for i in infos], factory=factory)
    membros = []
    for nome, buf in factory.products.items():
        buf.seek(0)
        membros.append((nome, buf.read()))
    return membros


def textos_zip(raw: bytes, nivel: int = 0,
               saldo: Optional[list[int]] = None) -> Optional[list[str]]:
    """Textos dos logs de um -log.jez em ZIP (2026), logs aninhados primeiro.

    Na troca de urna (contingência) o pacote traz o logd.dat da urna que
    encerrou a votação e, como .jez aninhado (outro ZIP com logd.dat), o log
    da urna substituída, nomeado <urna><ddmmaaaahhmmss>-NN.jez (ou ...01MI.jez
    e ...02ME.jez, cópias de log corrompido). Os aninhados vêm antes, na
    ordem da data e hora do nome (o nome começa pelo número da urna, então a
    ordem alfabética misturaria urnas), e o logd.dat do pacote por último,
    para que as entradas fiquem na ordem em que as urnas foram usadas. Linhas
    repetidas entre arquivos (o mesmo log copiado mais de uma vez) entram uma
    vez só (ver _sem_linhas_repetidas). Devolve None se o pacote estiver
    vazio ou passar de MAX_LOG_BYTES descompactado. A nested log that cannot
    be read is skipped with a warning, without losing the others.

    The same layout exists in the 2022 .logjez files, only packed as 7-zip at
    every level, so both formats are read here. MAX_LOG_BYTES is one budget
    for the whole package, nested files included; `saldo` carries what is left
    of it through the recursion.
    """
    topo = saldo is None
    if saldo is None:
        saldo = [MAX_LOG_BYTES]
    try:
        aninhados: list[str] = []
        proprios: list[str] = []
        membros = _membros(raw, saldo)
        for nome, dados in sorted(membros, key=lambda m: _chave_aninhado(m[0])):
            if dados.startswith((_MAGIC_ZIP, _MAGIC_7Z)):
                if nivel < 2:
                    try:
                        aninhados.extend(textos_zip(dados, nivel + 1, saldo) or [])
                    except (_LimiteExcedido, ImportError):
                        raise
                    except Exception as e:  # noqa: BLE001 - each archive library has its own errors
                        # The copy of a damaged log is often truncated; the other
                        # logs of the package are still good
                        logger.warning("Log aninhado %s ilegível, ignorado: %r", nome, e)
            else:
                proprios.append(dados.decode("latin-1", errors="replace"))
    except _LimiteExcedido:
        if topo:
            return None
        raise
    if not membros:
        return None
    textos = aninhados + proprios
    return _sem_linhas_repetidas(textos) if topo else textos


class LogParser:
    """Parser de logs da urna eletrônica."""

    def parse(self, file_path: Path) -> list[LogEntry]:
        """Parseia um arquivo de log da urna.

        O arquivo .logjez/.jez e compactado em 7-zip.
        Dentro dele existe um arquivo logd.dat em texto puro.
        """
        file_path = Path(file_path)
        return self._parse_text(self._extract_text(file_path), str(file_path))

    def parse_bytes(self, raw: bytes, origem: str = "<memória>") -> list[LogEntry]:
        """Parseia um log .logjez/.jez já em memória (sem gravar em disco)."""
        import io

        return self._parse_text(self._extract_text(io.BytesIO(raw), origem), origem)

    def _parse_text(self, text: Optional[str], file_path: str) -> list[LogEntry]:
        if not text:
            return []

        entries = []
        ignoradas = 0
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            entry = self._parse_line(line)
            if entry:
                entries.append(entry)
            else:
                ignoradas += 1

        if ignoradas:
            logger.debug(
                "%s: %d linha(s) fora do formato esperado ignoradas", file_path, ignoradas
            )
        return entries

    def _extract_text(self, file_path, origem: Optional[str] = None) -> Optional[str]:
        """Extrai em memória o texto do arquivo 7-zip (2022) ou ZIP (2026).

        Lê todos os logs do pacote, sem gravar nada em disco (ver textos_zip:
        na troca de urna, o log da urna substituída vem antes do logd.dat).
        Pacotes acima de MAX_LOG_BYTES (descompactados) são recusados: o
        conteúdo vem de fonte externa e não pode esgotar a memória. Devolve
        None em erro.
        """
        try:
            if hasattr(file_path, "read"):
                file_path.seek(0)
                raw = file_path.read()
            else:
                raw = Path(file_path).read_bytes()
            textos = textos_zip(raw)
            if textos is None:
                logger.error("Log %s vazio ou acima do limite descompactado",
                             origem or file_path)
                return None
            return "\n".join(textos)
        except ImportError:
            logger.error("py7zr não instalado. Execute: pip install py7zr")
            return None
        except Exception as e:
            logger.error("Erro ao extrair log de %s: %s", origem or file_path, e)
            return None

    def _parse_line(self, line: str) -> Optional[LogEntry]:
        """Parseia uma linha do log."""
        match = _LOG_LINE_PATTERN.match(line)
        if match:
            return LogEntry(
                data=match.group(1),
                hora=match.group(2),
                severidade=match.group(3),
                id_urna=match.group(4),
                aplicativo=match.group(5),
                descricao=match.group(6),
                mac=match.group(7),
            )
        # Linhas que não seguem o padrão são ignoradas silenciosamente
        return None

    def extract_model(self, entries: list[LogEntry]) -> Optional[str]:
        """Extrai o modelo da urna dos eventos de log."""
        for entry in entries:
            match = PATTERN_MODELO_URNA.search(entry.descricao)
            if match:
                return match.group(1)
        return None

    def extract_events(
        self, entries: list[LogEntry], turno_date: Optional[str] = None
    ) -> dict:
        """Extrai eventos relevantes do log.

        Critérios (assimetria intencional):
            - abertura: PRIMEIRA ocorrência de "Urna pronta para receber votos"
              no dia; as demais contam como reinicializações.
            - reboots: the first opening of a machine that replaced another one
              is not a restart. A new machine is a new id_urna or, since the
              models up to UE2015 all wrote the same id (67305985) in 2022, an
              opening after the swap event.
            - encerramento: ÚLTIMA ocorrência de "Início do Encerramento", que é
              o encerramento efetivo quando o procedimento é repetido.

        Args:
            entries: Lista de entradas do log.
            turno_date: Data do turno (DD/MM/YYYY) para filtrar entradas.
                Se fornecido, apenas entradas dessa data são consideradas.
                Necessário para T2, pois o .logjez acumula eventos do T1.
        """
        # Filtrar por data do turno (corrige T2 que acumula eventos do T1)
        if turno_date:
            entries = [e for e in entries if e.data == turno_date]

        events = {
            "modelo": None,
            "abertura": None,
            "aberturas": [],  # Todas as aberturas (para detectar reboots)
            "encerramento": None,
            "encerramento_confirmado": None,
            "erros": [],
            "substituicoes": [],
            "ajustes_hora": [],
            "alertas_mesario": [],
            "votos_computados": 0,
            "ligada": None,
            "desligadas": [],
            "reboots": 0,  # Reinicializações durante votação
            "total_entries": len(entries),
            "severidades": {},
        }
        trocas = 0
        urnas_abertas: set[tuple[str, int]] = set()  # (id_urna, swaps before the opening)

        for entry in entries:
            desc = entry.descricao

            # Contagem de severidades
            sev = entry.severidade.upper() if entry.severidade else "UNKNOWN"
            events["severidades"][sev] = events["severidades"].get(sev, 0) + 1

            # Modelo - tentar padrão principal e depois vst
            if not events["modelo"]:
                m = PATTERN_MODELO_URNA.search(desc)
                if m:
                    events["modelo"] = m.group(1)
                else:
                    m = PATTERN_MODELO_VST.search(desc)
                    if m:
                        events["modelo"] = m.group(1)

            if PATTERN_TROCA_URNA.search(desc):
                trocas += 1

            if PATTERN_ABERTURA.search(desc):
                events["aberturas"].append(entry)
                urnas_abertas.add((entry.id_urna, trocas))
                # Usar a PRIMEIRA abertura como a oficial
                if not events["abertura"]:
                    events["abertura"] = entry

            if PATTERN_ENCERRAMENTO.search(desc):
                events["encerramento"] = entry

            if PATTERN_ENCERRAMENTO_CONFIRMADO.search(desc):
                events["encerramento_confirmado"] = entry

            if PATTERN_ERRO.search(desc):
                events["erros"].append(entry)

            if PATTERN_SUBSTITUICAO.search(desc):
                events["substituicoes"].append(entry)

            if PATTERN_AJUSTE_HORA.search(desc):
                events["ajustes_hora"].append(entry)

            if PATTERN_MESARIO_ALERTA.search(desc):
                events["alertas_mesario"].append(entry)

            if PATTERN_VOTO_COMPUTADO.search(desc):
                events["votos_computados"] += 1

            if not events["ligada"]:
                m = PATTERN_LIGADA.search(desc)
                if m:
                    events["ligada"] = entry

            if PATTERN_DESLIGADA.search(desc):
                events["desligadas"].append(entry)

        # Calcular reboots: múltiplas aberturas da mesma urna = reinicializações
        events["reboots"] = len(events["aberturas"]) - len(urnas_abertas)

        return events
