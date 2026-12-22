"""Parser de Boletim de Urna (BU) - suporta V1 (2022) e V2 (2024+)."""

import logging
from pathlib import Path

from ..config import CARGOS
from ..models import (
    BoletimUrna,
    Fase,
    ResultadoCargo,
    ResultadoEleicao,
    SpecVersion,
    TipoVoto,
    VotoTupla,
)
from .asn1_helper import decode_envelope, detect_spec_version

logger = logging.getLogger(__name__)


class BUParseError(ValueError):
    """BU com conteúdo que não pode ser interpretado com segurança."""


def _unwrap_tuple(val, index=1):
    """Desempacota tuplas ASN.1 do tipo (nome, valor)."""
    if isinstance(val, tuple) and len(val) > index:
        return val[index]
    return val


def _unwrap_choice(val):
    """Desempacota CHOICE ASN.1 que vem como (nome_str, valor)."""
    if isinstance(val, tuple) and len(val) == 2 and isinstance(val[0], str):
        return val[0], val[1]
    return None, val


# Mapeamento de nomes de cargo ASN.1 para código numérico
_CARGO_NAME_MAP = {
    "presidente": 1,
    "vicePresidente": 2,
    "governador": 3,
    "viceGovernador": 4,
    "senador": 5,
    "deputadoFederal": 6,
    "deputadoEstadual": 7,
    "deputadoDistrital": 8,
    "primeiroSuplenteSenador": 9,
    "segundoSuplenteSenador": 10,
    "prefeito": 11,
    "vicePrefeito": 12,
    "vereador": 13,
}

# Mapeamento de tipoVoto do ASN.1 para o enum
_TIPO_VOTO_MAP = {
    "nominal": TipoVoto.NOMINAL,
    "branco": TipoVoto.BRANCO,
    "nulo": TipoVoto.NULO,
    "legenda": TipoVoto.LEGENDA,
    "cargoSemCandidato": TipoVoto.CARGO_SEM_CANDIDATO,
    # Mapeamento numérico (quando numeric_enums=True não e usado)
    1: TipoVoto.NOMINAL,
    2: TipoVoto.BRANCO,
    3: TipoVoto.NULO,
    4: TipoVoto.LEGENDA,
    5: TipoVoto.CARGO_SEM_CANDIDATO,
}


def _parse_tipo_voto(vv: dict) -> TipoVoto:
    """Converte o tipoVoto decodificado no enum.

    Tipo ausente ou desconhecido levanta BUParseError: assumir "nominal"
    contaria votos de natureza desconhecida para um candidato.
    """
    if "tipoVoto" not in vv:
        raise BUParseError("tipoVoto ausente em TotalVotosVotavel")
    tipo_raw = vv["tipoVoto"]
    if isinstance(tipo_raw, tuple):
        tipo_raw = tipo_raw[0] if isinstance(tipo_raw[0], str) else tipo_raw[1]
    try:
        return _TIPO_VOTO_MAP[tipo_raw]
    except (KeyError, TypeError):
        raise BUParseError(f"tipoVoto desconhecido: {tipo_raw!r}") from None


def _parse_fase(fase_raw) -> Fase:
    """Convert the decoded phase, given as name ("oficial") or number.

    An unknown phase raises BUParseError: assuming "oficial" would count
    rehearsal or training files as real results.
    """
    if isinstance(fase_raw, tuple):
        fase_raw = fase_raw[1]
    try:
        return Fase[fase_raw.upper()] if isinstance(fase_raw, str) else Fase(fase_raw)
    except (KeyError, ValueError):
        raise BUParseError(f"fase desconhecida: {fase_raw!r}") from None


def _numero_serie(raw) -> int | None:
    """NumeroSerieFlash (OCTET STRING de 4 bytes) para inteiro."""
    if isinstance(raw, (bytes, bytearray)) and raw:
        return int.from_bytes(raw, "big")
    if isinstance(raw, int):
        return raw
    return None


class BUParser:
    """Parser de Boletim de Urna."""

    def parse(self, file_path: Path) -> BoletimUrna:
        """Parseia um arquivo BU e retorna dados estruturados."""
        file_path = Path(file_path)
        spec_version = detect_spec_version(file_path)

        with open(file_path, "rb") as f:
            raw = f.read()

        envelope, bu = decode_envelope(raw, "EntidadeBoletimUrna", spec_version)

        return self._build_bu(envelope, bu, spec_version)

    def parse_bytes(self, raw: bytes) -> BoletimUrna:
        """Parseia um BU já em memória (tenta a spec v2 e depois a v1)."""
        try:
            spec_version = SpecVersion.V2
            envelope, bu = decode_envelope(raw, "EntidadeBoletimUrna", spec_version)
        except Exception:
            spec_version = SpecVersion.V1
            envelope, bu = decode_envelope(raw, "EntidadeBoletimUrna", spec_version)
        return self._build_bu(envelope, bu, spec_version)

    def _build_bu(
        self, envelope: dict, bu: dict, spec_version: SpecVersion
    ) -> BoletimUrna:
        """Constrói BoletimUrna a partir dos dicts decodificados."""
        # Identificação da seção
        ident = envelope.get("identificacao", (None, {}))
        ident_data = ident[1] if isinstance(ident, tuple) else ident
        mz = ident_data.get("municipioZona", {})

        # Dados da urna
        urna_data = bu.get("urna", {}) or envelope.get("urna", {})
        numero_serie = None
        codigo_carga = None
        tipo_arquivo = None
        tipo_urna = None
        numero_interno = None
        versao_votacao = None

        if urna_data:
            numero_serie = _numero_serie(urna_data.get("numeroSerieFV"))
            corr = urna_data.get("correspondenciaResultado", {})
            if corr:
                carga = corr.get("carga", {})
                codigo_carga = str(carga.get("codigoCarga", "")) if carga else None
                numero_interno = carga.get("numeroInternoUrna", None) if carga else None

            # tipoUrna e o tipo (secao/reservaSecao/contingencia), NÃO o modelo de hardware
            tipo_urna_raw = urna_data.get("tipoUrna", None)
            if isinstance(tipo_urna_raw, tuple):
                tipo_urna = tipo_urna_raw[0] if isinstance(tipo_urna_raw[0], str) else str(tipo_urna_raw[1])
            elif tipo_urna_raw:
                tipo_urna = str(tipo_urna_raw)

            versao_votacao = urna_data.get("versaoVotacao", None)

            tipo_arquivo_raw = urna_data.get("tipoArquivo", None)
            if isinstance(tipo_arquivo_raw, tuple):
                tipo_arquivo = tipo_arquivo_raw[0]
            elif tipo_arquivo_raw:
                tipo_arquivo = str(tipo_arquivo_raw)

        # Fase
        fase_raw = bu.get("fase", envelope.get("fase", 2))
        fase = _parse_fase(fase_raw)

        # Dados de SA (abertura/encerramento) - vem como tupla ('dadosSecao', {...})
        dados_sa_raw = bu.get("dadosSecaoSA", None)
        dados_sa = _unwrap_tuple(dados_sa_raw) if isinstance(dados_sa_raw, tuple) else (dados_sa_raw or {})
        if not isinstance(dados_sa, dict):
            dados_sa = {}
        hora_abertura = dados_sa.get("dataHoraAbertura", None)
        hora_encerramento = dados_sa.get("dataHoraEncerramento", None)

        # Resultados por eleição
        resultados = []
        for res_eleicao in bu.get("resultadosVotacaoPorEleicao", []):
            resultados.append(self._parse_resultado_eleicao(res_eleicao, spec_version))

        # UF não esta diretamente no envelope V1, extrair do path se possível
        uf = ident_data.get("uf", "")
        if not uf or not isinstance(uf, str):
            uf = ""

        return BoletimUrna(
            uf=uf,
            municipio=mz.get("municipio", 0),
            zona=mz.get("zona", 0),
            secao=ident_data.get("secao", 0),
            local_votacao=ident_data.get("localVotacao", None),
            modelo_urna=None,  # Modelo vem do arquivo .vscmr ou log, não do BU
            numero_serie=numero_serie,
            numero_interno=numero_interno,
            codigo_carga=codigo_carga,
            tipo_urna=tipo_urna,
            tipo_arquivo=tipo_arquivo,
            versao_votacao=versao_votacao,
            fase=fase,
            spec_version=spec_version,
            data_hora_emissao=bu.get("dataHoraEmissao", None),
            hora_abertura=hora_abertura,
            hora_encerramento=hora_encerramento,
            # Spec v2 (2024+): não há qtdEleitoresLibCodigo; o equivalente é o
            # eleitor com biometria cadastrada habilitado manualmente (por ano
            # de nascimento, "HabilitadosPorBiografia"). Quem não tinha
            # biometria cadastrada fica fora das duas contagens, como em 2022.
            qtd_eleitores_lib_codigo=bu.get(
                "qtdEleitoresLibCodigo",
                (bu.get("detalhamentoComparecimento") or {}).get(
                    "qtdEleitoresHabilitadosPorBiografia", 0)),
            qtd_eleitores_comp_biometrico=bu.get(
                "qtdEleitoresCompBiometrico",
                (bu.get("detalhamentoComparecimento") or {}).get(
                    "qtdEleitoresHabilitadosPorBiometria", 0)),
            resultados_por_eleicao=resultados,
            historico_correspondencias=bu.get("historicoCorrespondencias", None),
        )

    def _parse_resultado_eleicao(
        self, res: dict, spec_version: SpecVersion
    ) -> ResultadoEleicao:
        """Parseia resultado de uma eleição dentro do BU."""
        resultados_cargo = []
        for res_votacao in res.get("resultadosVotacao", []):
            for totais in res_votacao.get("totaisVotosCargo", []):
                codigo_cargo_raw = totais.get("codigoCargo", (None, 0))
                if isinstance(codigo_cargo_raw, tuple):
                    # Pode ser ('cargoConstitucional', 'presidente') ou ('cargoConstitucional', 1)
                    cargo_val = codigo_cargo_raw[1]
                    if isinstance(cargo_val, str):
                        # Mapear nome para código numérico
                        if cargo_val not in _CARGO_NAME_MAP:
                            raise BUParseError(f"cargo desconhecido: {cargo_val!r}")
                        codigo_cargo = _CARGO_NAME_MAP[cargo_val]
                    else:
                        codigo_cargo = cargo_val
                else:
                    codigo_cargo = codigo_cargo_raw

                votos = []
                for vv in totais.get("votosVotaveis", []):
                    tipo_voto = _parse_tipo_voto(vv)

                    ident_votavel = vv.get("identificacaoVotavel", {}) or {}
                    codigo_votavel = ident_votavel.get("codigo", None)
                    partido = ident_votavel.get("partido", None)

                    votos.append(
                        VotoTupla(
                            tipo_voto=tipo_voto,
                            quantidade=vv.get("quantidadeVotos", 0),
                            codigo_votavel=codigo_votavel,
                            partido=partido,
                            hash=vv.get("hash", None),
                            ordem_hash=vv.get("ordemGeracaoHash", None),
                        )
                    )

                resultados_cargo.append(
                    ResultadoCargo(
                        codigo_cargo=codigo_cargo,
                        nome_cargo=CARGOS.get(codigo_cargo, f"Cargo {codigo_cargo}"),
                        comparecimento=res_votacao.get("qtdComparecimento", 0),
                        votos=votos,
                    )
                )

        # Hash encadeado (V2)
        ultimo_hash = res.get("ultimoHashVotosVotavel", None)
        assinatura = res.get("assinaturaUltimoHashVotosVotavel", None)

        return ResultadoEleicao(
            id_eleicao=res.get("idEleicao", 0),
            eleitores_aptos=res.get("qtdEleitoresAptos", 0),
            eleitores_aptos_secao=res.get("qtdEleitoresAptosSecao", None),
            eleitores_aptos_tte=res.get("qtdEleitoresAptosTTE", None),
            resultados=resultados_cargo,
            ultimo_hash=ultimo_hash,
            assinatura_ultimo_hash=assinatura,
        )

    def parse_to_dict(self, file_path: Path) -> dict:
        """Parseia BU e retorna como dicionário (para debug/exploracao)."""
        file_path = Path(file_path)
        spec_version = detect_spec_version(file_path)

        with open(file_path, "rb") as f:
            raw = f.read()

        envelope, bu = decode_envelope(raw, "EntidadeBoletimUrna", spec_version)
        return {"envelope": envelope, "bu": bu, "spec_version": spec_version.value}
