"""Interface de linha de comando do DataUrnas-BR."""

import asyncio
import json
import logging
import subprocess
import sys
from pathlib import Path

import click

from . import __version__
from .config import ELE2026, ESTADOS, JSON_DIR
from .downloader.client import TSEClient
from .downloader.tse_api import TSEApi
from .downloader.manager import DownloadManager
from .parsers.bu import BUParser
from .parsers.log import LogParser
from .analyzer.batch import MENSAGEM_2026, BatchAnalyzer
from .analyzer.integrity import IntegrityAnalyzer, ConsistencyAnalyzer


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


@click.group()
@click.version_option(__version__, prog_name="dataurnas", message="%(prog)s %(version)s")
@click.option("-v", "--verbose", is_flag=True, help="Modo verboso")
def main(verbose):
    """DataUrnas-BR: Auditoria dos dados eleitorais brasileiros."""
    setup_logging(verbose)


# ============================================================
# Comandos de download
# ============================================================

@main.group()
def download():
    """Comandos de download de dados do TSE."""
    pass


@download.command("list")
def download_list():
    """Lista eleições disponíveis no TSE."""

    async def _run():
        async with TSEClient() as client:
            api = TSEApi(client)
            data = await api.list_elections()
            if not data:
                click.echo("Erro: não foi possível acessar a API do TSE")
                return

            click.echo(f"Ciclo atual: {data.get('c', '?')}")
            click.echo(f"Gerado em: {data.get('dg', '?')} {data.get('hg', '?')}")
            click.echo()

            for pleito in data.get("pl", []):
                click.echo(f"Pleito {pleito.get('cd', '?')}:")
                click.echo(f"  Turno: {pleito.get('t', '?')}")
                click.echo(f"  Data: {pleito.get('dt', '?')}")
                for eleicao in pleito.get("e", []):
                    click.echo(
                        f"  Eleição {eleicao.get('cd', '?')}: {eleicao.get('nm', '?')} "
                        f"(turno {eleicao.get('t', '?')})"
                    )
                click.echo()

    asyncio.run(_run())


_UF_CHOICE = click.Choice(ESTADOS, case_sensitive=False)


def _recusar_download_2026(ciclo: str, pleito: str) -> None:
    """Stop before mixing 2026 files into the 2022 folder tree."""
    if ciclo == ELE2026["ciclo"] or pleito.lstrip("0") in (
            ELE2026["pleito_1t"], ELE2026["pleito_2t"]):
        raise click.ClickException(MENSAGEM_2026)


def _mostrar_resultado(stats: dict) -> None:
    """Print the download counts and end with an error if anything failed."""
    click.echo(f"\nResultado: {json.dumps(stats, indent=2)}")
    if stats["errors"]:
        raise click.ClickException(f"download incompleto: {stats['errors']} erro(s), ver o log acima")


@download.command("state")
@click.argument("uf", type=_UF_CHOICE)
@click.option("--ciclo", default="ele2022", help="Ciclo eleitoral (padrão: ele2022)")
@click.option("--pleito", default="406", help="Código do pleito (padrão: 406 = Presidente 2022, 1º turno)")
@click.option("--tipo", multiple=True, help="Tipos de arquivo: bu, rdv, logjez, imgbu, vscmr")
@click.option("--max-secoes", type=int, default=None, help="Máximo de seções (amostra)")
@click.option("--municipio", multiple=True, help="Filtrar por código de município")
def download_state(uf, ciclo, pleito, tipo, max_secoes, municipio):
    """Baixa dados de um estado. Ex: dataurnas download state df"""
    _recusar_download_2026(ciclo, pleito)

    uf = uf.lower()
    file_types = list(tipo) if tipo else None
    mun_filter = list(municipio) if municipio else None

    async def _run():
        async with TSEClient() as client:
            api = TSEApi(client)
            manager = DownloadManager()
            stats = await manager.download_state(
                client, api, ciclo, pleito, uf,
                file_types=file_types,
                max_sections=max_secoes,
                municipio_filter=mun_filter,
            )
            _mostrar_resultado(stats)

    asyncio.run(_run())


@download.command("sample")
@click.option("--ciclo", default="ele2022", help="Ciclo eleitoral")
@click.option("--pleito", default="406", help="Código do pleito")
@click.option("--secoes", default=20, help="Seções por estado")
@click.option("--tipo", multiple=True, help="Tipos de arquivo")
@click.option(
    "--estados",
    default="ac,ce,df,sp,rs",
    help="Estados separados por vírgula",
)
def download_sample(ciclo, pleito, secoes, tipo, estados):
    """Baixa amostra de dados de múltiplos estados."""
    _recusar_download_2026(ciclo, pleito)

    states = [s.strip().lower() for s in estados.split(",") if s.strip()]
    invalidos = [s for s in states if s not in ESTADOS]
    if invalidos:
        raise click.BadParameter(f"UF inválida: {', '.join(invalidos)}", param_hint="--estados")
    file_types = list(tipo) if tipo else None

    async def _run():
        async with TSEClient() as client:
            api = TSEApi(client)
            manager = DownloadManager()
            stats = await manager.download_sample(
                client, api, ciclo, pleito, states,
                sections_per_state=secoes,
                file_types=file_types,
            )
            _mostrar_resultado(stats)

    asyncio.run(_run())


@download.command("info")
@click.argument("uf", type=_UF_CHOICE)
@click.option("--ciclo", default="ele2022", help="Ciclo eleitoral")
@click.option("--pleito", default="406", help="Código do pleito")
def download_info(uf, ciclo, pleito):
    """Mostra informações de um estado (municípios, zonas, seções)."""

    async def _run():
        async with TSEClient() as client:
            api = TSEApi(client)
            state = await api.get_state_config(ciclo, pleito, uf.lower())
            if not state:
                click.echo(f"Erro: estado {uf} não encontrado")
                return

            total = api.count_sections(state)
            click.echo(f"Estado: {state.nome} ({state.uf})")
            click.echo(f"Municípios: {len(state.municipios)}")
            click.echo(f"Total de seções: {total}")
            click.echo()
            for mun in state.municipios[:20]:
                n_secoes = sum(len(z.get("sec", [])) for z in mun.get("zon", []))
                click.echo(
                    f"  {mun['cd']} {mun['nm']}: "
                    f"{len(mun.get('zon', []))} zonas, {n_secoes} seções"
                )
            if len(state.municipios) > 20:
                click.echo(f"  ... e mais {len(state.municipios) - 20} municípios")

    asyncio.run(_run())


# ============================================================
# Comandos de análise
# ============================================================

@main.group()
def analyze():
    """Comandos de análise de dados."""
    pass


@analyze.command("bu")
@click.argument("path")
@click.option("--raw", is_flag=True, help="Mostrar dict bruto (debug)")
def analyze_bu(path, raw):
    """Analisa um arquivo BU. Ex: dataurnas analyze bu data/raw/df/.../arquivo.bu"""
    parser = BUParser()
    file_path = Path(path)

    if raw:
        data = parser.parse_to_dict(file_path)
        click.echo(json.dumps(_serialize(data), indent=2, ensure_ascii=False))
        return

    bu = parser.parse(file_path)
    click.echo(f"Município: {bu.municipio} | Zona: {bu.zona} | Seção: {bu.secao}")
    click.echo(f"Fase: {bu.fase.name}")
    click.echo(f"Emissão: {bu.data_hora_emissao}")
    click.echo(f"Spec: {bu.spec_version.value}")
    click.echo()

    for eleicao in bu.resultados_por_eleicao:
        click.echo(f"Eleição {eleicao.id_eleicao}: {eleicao.eleitores_aptos} eleitores aptos")
        for resultado in eleicao.resultados:
            click.echo(f"  {resultado.nome_cargo} (comparecimento: {resultado.comparecimento})")
            for voto in resultado.votos:
                if voto.tipo_voto.value == "nominal":
                    click.echo(
                        f"    Candidato {voto.codigo_votavel} "
                        f"(partido {voto.partido}): {voto.quantidade} votos"
                    )
                else:
                    click.echo(f"    {voto.tipo_voto.value.upper()}: {voto.quantidade}")
        click.echo()

    # Análise de consistência
    analyzer = ConsistencyAnalyzer()
    issues = analyzer.full_analysis(bu)
    if issues:
        click.echo("=== INCONSISTÊNCIAS DETECTADAS ===")
        for issue in issues:
            click.echo(f"  [{issue.severidade.value}] {issue.codigo}: {issue.descricao}")
    else:
        click.echo("Nenhuma inconsistência detectada.")


@analyze.command("hashes")
@click.argument("section_dir", type=click.Path(exists=True, file_okay=False, path_type=Path))
def analyze_hashes(section_dir):
    """Verifica hashes SHA-512 de uma seção."""
    analyzer = IntegrityAnalyzer()
    issues, conferidos = analyzer.check_section_hashes(section_dir)

    click.echo(f"Arquivos com hash conferido: {conferidos}")
    if not issues:
        click.echo("Todos os hashes verificáveis estão corretos.")
    else:
        for issue in issues:
            click.echo(f"[{issue.severidade.value}] {issue.codigo}: {issue.descricao}")
            if issue.detalhes:
                for k, v in issue.detalhes.items():
                    click.echo(f"  {k}: {v}")


@analyze.command("log")
@click.argument("path")
def analyze_log(path):
    """Analisa um arquivo de log de urna."""
    parser = LogParser()
    entries = parser.parse(Path(path))
    if not entries:
        raise click.ClickException(f"log não lido: {path}")
    # The log of the second round also holds the events of the first one
    data = BatchAnalyzer.pleito_to_date(
        BatchAnalyzer.extract_pleito_from_filename(Path(path)))
    events = parser.extract_events(entries, turno_date=data or None)

    click.echo(f"Total de entradas: {len(entries)}")
    if data:
        click.echo(f"Entradas do dia {data}: {events['total_entries']}")
    click.echo(f"Modelo da urna: {events['modelo'] or 'não identificado'}")

    if events["abertura"]:
        e = events["abertura"]
        click.echo(f"Abertura: {e.data} {e.hora}")
    if events["encerramento"]:
        e = events["encerramento"]
        click.echo(f"Encerramento: {e.data} {e.hora}")

    click.echo(f"Erros no log: {len(events['erros'])}")
    for err in events["erros"][:10]:
        click.echo(f"  [{err.hora}] {err.descricao[:100]}")

    if events["substituicoes"]:
        click.echo(f"Eventos de substituição: {len(events['substituicoes'])}")
    if events["ajustes_hora"]:
        click.echo(f"Ajustes de hora: {len(events['ajustes_hora'])}")


@analyze.command("section")
@click.argument("section_dir", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--hashes/--no-hashes", default=True, help="Verificar hashes SHA-512")
def analyze_section(section_dir, hashes):
    """Análise completa de uma seção (BU + log + hashes), um resultado por turno."""
    analyzer = BatchAnalyzer(verify_hashes=hashes)
    bu_files = sorted(section_dir.glob("*.bu")) + sorted(section_dir.glob("*-bu.dat"))
    if not bu_files:
        click.echo("Arquivo BU não encontrado.")
        return

    for bu_file in bu_files:
        result = analyzer.analyze_section(section_dir, bu_file=bu_file)
        bu = result["bu_obj"]
        click.echo(f"=== {bu_file.name} ({result['turno']}º turno) ===")
        if bu is not None:
            click.echo(f"Mun {bu.municipio} / Zona {bu.zona} / Seção {bu.secao}")
            click.echo(f"Modelo: {result['modelo']} | Emissão: {bu.data_hora_emissao}")
            for eleicao in bu.resultados_por_eleicao:
                click.echo(f"Eleição {eleicao.id_eleicao}: {eleicao.eleitores_aptos} aptos")
                for r in eleicao.resultados:
                    total = sum(v.quantidade for v in r.votos)
                    click.echo(f"  {r.nome_cargo}: {total} votos, {r.comparecimento} comp.")
        log_events = result["log_events"]
        if log_events:
            click.echo(
                f"Log: modelo {log_events['modelo']}, {log_events['erros']} erros, "
                f"{log_events['reboots']} reinício(s)"
            )

        issues = result["issues"]
        click.echo(f"Resultado: {len(issues)} inconsistência(s)")
        for issue in issues:
            click.echo(f"  [{issue.severidade.value}] {issue.codigo}: {issue.descricao}")
        click.echo()


@analyze.command("batch")
@click.option("--uf", type=_UF_CHOICE, default=None, help="Filtrar por estado")
@click.option("--output", "-o", default=None, help="Salvar JSON em arquivo")
@click.option("--hashes", is_flag=True, help="Verificar hashes SHA-512 (lento)")
def analyze_batch(uf, output, hashes):
    """Análise em lote de todas as seções baixadas."""
    analyzer = BatchAnalyzer(verify_hashes=hashes)
    try:
        results = analyzer.analyze_all(uf=uf)
    except ValueError as e:  # 2026 files in data/raw
        raise click.ClickException(str(e)) from None
    if not results["total_secoes"]:
        raise click.ClickException("nenhum arquivo BU encontrado; nenhum relatório foi gravado")
    analyzer.print_report(results)

    out_path = output or str(JSON_DIR / "relatorio_2022.json")
    serializable = json.loads(json.dumps(results, default=str))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(serializable, f, indent=2, ensure_ascii=False)
    click.echo(f"\nRelatório salvo em: {out_path}")


# ============================================================
# Comandos de banco de dados
# ============================================================

@main.group()
def db():
    """Comandos de banco de dados."""
    pass


@db.command("build")
@click.option("--incremental", is_flag=True, help="Compilar apenas seções ainda ausentes")
@click.option("--batch-size", default=500, show_default=True, help="Seções por transação")
@click.option("--hashes/--no-hashes", default=False, show_default=True,
              help="Verificar hashes SHA-512 de cada seção (lento). O resultado fica "
                   "registrado na tabela metadados (verify_hashes).")
def db_build(incremental, batch_size, hashes):
    """Compila todos os dados brutos em DuckDB."""
    from .database.duckdb_store import DuckDBStore

    click.echo("Compilando dados para DuckDB...")
    with DuckDBStore() as store:
        try:
            if incremental:
                count = store.build_incremental(batch_size=batch_size, verify_hashes=hashes)
            else:
                count = store.build_from_raw(batch_size=batch_size, verify_hashes=hashes)
        except ValueError as e:  # no BU to compile, or 2026 files in data/raw
            raise click.ClickException(str(e)) from None
        click.echo(f"Banco compilado: {count} seções")
        verificado = store.hashes_verificados()
        click.echo(f"  Hashes SHA-512 verificados: {'sim' if verificado else 'não'}")
        summary = store.get_summary()
        click.echo(f"  Eleitores: {summary['total_eleitores']}")
        click.echo(f"  Comparecimento: {summary['total_comparecimento']}")
        click.echo(f"  Issues: {summary['total_issues']}")
        click.echo(f"  UFs: {summary['ufs']}")
        click.echo(f"  Reboots: {summary['total_reboots']}")


@db.command("stats")
def db_stats():
    """Mostra estatísticas do banco compilado (somente leitura)."""
    from .database.duckdb_store import DEFAULT_DB_PATH, DuckDBStore

    if not DEFAULT_DB_PATH.exists():
        click.echo("Banco não encontrado. Execute: dataurnas db build")
        return

    with DuckDBStore(DEFAULT_DB_PATH, read_only=True) as store:
        s = store.get_summary()
        click.echo(f"Total de seções: {s['total_secoes']}")
        click.echo(f"Seções OK: {s['secoes_ok']}")
        click.echo(f"Seções com issues: {s['secoes_com_issues']}")
        click.echo(f"Total issues: {s['total_issues']}")
        click.echo(f"Eleitores: {s['total_eleitores']}")
        click.echo(f"Comparecimento: {s['total_comparecimento']}")
        click.echo(f"UFs: {s['ufs']}")


# ============================================================
# Comando de dashboard
# ============================================================

@main.command("dashboard")
@click.option("--port", default=8501, help="Porta do servidor")
def run_dashboard(port):
    """Inicia o dashboard web (Streamlit)."""
    dashboard_path = Path(__file__).parent / "dashboard" / "app.py"
    click.echo(f"Iniciando dashboard em http://localhost:{port}")
    proc = subprocess.run([
        sys.executable, "-m", "streamlit", "run", str(dashboard_path),
        "--server.port", str(port),
        "--server.headless", "true",
    ])
    sys.exit(proc.returncode)


def _serialize(obj):
    """Serializa objetos para JSON."""
    if isinstance(obj, bytes):
        return obj.hex()
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_serialize(v) for v in obj]
    return obj


if __name__ == "__main__":
    main()
