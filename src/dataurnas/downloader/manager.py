"""Orquestrador de downloads do TSE."""

import asyncio
import logging
import random
from pathlib import Path
from typing import Callable, Optional

from ..config import FILE_TYPES_V1, FILE_TYPES_V2, JSON_DIR, RAW_DIR
from ..models import Section, UrnaMeta
from .client import DownloadResult, TSEClient, env_int
from .tse_api import TSEApi

logger = logging.getLogger(__name__)

#: Downloads simultâneos por gerenciador. Padrão conservador; ajuste com
#: a variável de ambiente DATAURNAS_MAX_CONCURRENT.
DEFAULT_MAX_CONCURRENT = env_int("DATAURNAS_MAX_CONCURRENT", 50)


def _new_stats() -> dict:
    return {"downloaded": 0, "skipped": 0, "errors": 0, "sections_processed": 0,
            "sections_without_files": 0}


def _nome_simples(nome) -> bool:
    """True if the name, which comes from a remote JSON, is a plain file name."""
    return (isinstance(nome, str) and nome not in ("", ".", "..")
            and not any(c in nome for c in "/\\\x00"))


def _sufixos_do_tipo(tipo: str) -> tuple[str, ...]:
    """File name endings of a file type: "bu" is .bu (2022) or -bu.dat (2024), not .imgbu."""
    nome = tipo.lstrip(".")
    return (f".{nome}", *(tipos[nome] for tipos in (FILE_TYPES_V1, FILE_TYPES_V2) if nome in tipos))


def escolher_conjunto(urnas: list[UrnaMeta]) -> UrnaMeta:
    """Set of files to keep when the section published more than one.

    Same rule as ele2026.escolher_hash: the last set counted by the TSE
    ("Totalizado"), or the last one listed. File names repeat across sets, so
    only one of them fits in the folder of the section.
    """
    totalizados = [u for u in urnas if str(u.status).lower().startswith("totalizad")]
    return (totalizados or urnas)[-1]


class DownloadManager:
    """Gerencia downloads massivos do TSE com concorrência controlada."""

    def __init__(
        self,
        raw_dir: Path = RAW_DIR,
        json_dir: Path = JSON_DIR,
        max_concurrent: int = DEFAULT_MAX_CONCURRENT,
        on_section_done: Optional[Callable[[Path, str], None]] = None,
    ):
        self._raw_dir = raw_dir
        self._json_dir = json_dir
        self._max_concurrent = max(1, max_concurrent)
        self._semaphore = asyncio.Semaphore(self._max_concurrent)
        self._on_section_done = on_section_done
        self._stats = _new_stats()

    def _section_dir(self, section: Section) -> Path:
        partes = (section.uf, section.municipio_codigo, section.zona, section.secao)
        if not all(_nome_simples(p) for p in partes):
            raise ValueError(f"identificação de seção inválida: {partes!r}")
        return (
            self._raw_dir
            / section.uf.lower()
            / section.municipio_codigo
            / section.zona
            / section.secao
        )

    async def download_section_files(
        self,
        client: TSEClient,
        api: TSEApi,
        ciclo: str,
        pleito: str,
        urna: UrnaMeta,
        file_types: Optional[list[str]] = None,
        skip_existing: bool = True,
    ) -> dict:
        """Baixa os arquivos de uma urna especifica."""
        section = urna.section
        dest_dir = self._section_dir(section)
        results = {"ok": 0, "skip": 0, "fail": 0}

        for filename in urna.arquivos:
            if not _nome_simples(filename):
                logger.error("Nome de arquivo inválido no aux.json: %r", filename)
                results["fail"] += 1
                continue

            # Filtrar por tipo de arquivo se especificado
            if file_types and not any(
                    filename.endswith(_sufixos_do_tipo(ft)) for ft in file_types):
                continue

            url = api.build_file_url(ciclo, pleito, section, urna.hash, filename)
            dest = dest_dir / filename

            async with self._semaphore:
                outcome = await client.download_file(url, dest, skip_existing=skip_existing)
            if outcome is DownloadResult.DOWNLOADED:
                results["ok"] += 1
            elif outcome is DownloadResult.SKIPPED:
                results["skip"] += 1
            else:
                results["fail"] += 1

        return results

    async def _process_one_section(
        self,
        section_sem: asyncio.Semaphore,
        client: TSEClient,
        api: TSEApi,
        ciclo: str,
        pleito: str,
        section,
        file_types: Optional[list[str]],
        uf: str,
        total: int,
    ):
        """Baixa e processa uma única seção (chamado em paralelo)."""
        async with section_sem:
            try:
                urnas = await api.get_section_meta(ciclo, pleito, section)
                section_dir = self._section_dir(section)
                completa = False
                if urnas:
                    urna = escolher_conjunto(urnas)
                    # The marker tells which set the files on disk came from. Without
                    # it they may belong to a replaced set, if there is more than one.
                    marca = section_dir / f".conjunto-{int(pleito)}"
                    mesmo = (marca.read_text() == urna.hash if marca.exists()
                             else len(urnas) == 1)
                    results = await self.download_section_files(
                        client, api, ciclo, pleito, urna, file_types, skip_existing=mesmo
                    )
                    self._stats["downloaded"] += results["ok"]
                    self._stats["skipped"] += results["skip"]
                    self._stats["errors"] += results["fail"]
                    completa = results["fail"] == 0
                    # A filtered run on another set replaces only part of the files,
                    # so the marker must keep pointing to the old set.
                    if (completa and results["ok"] + results["skip"]
                            and (mesmo or not file_types)):
                        marca.write_text(urna.hash)
                else:
                    self._stats["sections_without_files"] += 1

                self._stats["sections_processed"] += 1

                # An incomplete section is not compiled: the row would never be redone
                if self._on_section_done and completa:
                    try:
                        self._on_section_done(section_dir, pleito)
                    except Exception as cb_err:
                        logger.debug("Callback erro: %s", cb_err)

                processed = self._stats["sections_processed"]
                if processed % 100 == 0:
                    logger.info(
                        "Progresso %s: %d/%d seções | %d baixados, %d ignorados, %d erros",
                        uf.upper(),
                        processed,
                        total,
                        self._stats["downloaded"],
                        self._stats["skipped"],
                        self._stats["errors"],
                    )
            except Exception as e:
                logger.error(
                    "Erro na seção %s/%s/%s: %s",
                    section.municipio_codigo,
                    section.zona,
                    section.secao,
                    e,
                )
                self._stats["errors"] += 1

    async def download_state(
        self,
        client: TSEClient,
        api: TSEApi,
        ciclo: str,
        pleito: str,
        uf: str,
        file_types: Optional[list[str]] = None,
        max_sections: Optional[int] = None,
        municipio_filter: Optional[list[str]] = None,
    ) -> dict:
        """Baixa dados de um estado inteiro (ou amostra) com seções em paralelo."""
        logger.info("Baixando dados de %s...", uf.upper())

        try:
            state_config = await api.get_state_config(ciclo, pleito, uf)
        except Exception as exc:
            logger.error("Falha ao obter configuração de %s: %s", uf, exc)
            state_config = None
        if not state_config:
            logger.error("Não foi possível obter configuração de %s", uf)
            self._stats["errors"] += 1
            return self._stats

        total_sections = api.count_sections(state_config)
        logger.info(
            "%s: %d municípios, %d seções totais",
            state_config.nome,
            len(state_config.municipios),
            total_sections,
        )

        sections = list(api.iter_sections(state_config))

        # Filtrar por município se especificado
        if municipio_filter:
            codigos = set(municipio_filter)
            nomes = {m.upper() for m in municipio_filter}
            sections = [
                s for s in sections
                if s.municipio_codigo in codigos or s.municipio_nome.upper() in nomes
            ]
            logger.info("Filtrado para %d seções em municípios selecionados", len(sections))

        # Limitar amostra se especificado
        if max_sections and max_sections < len(sections):
            sections = random.sample(sections, max_sections)
            logger.info("Amostra aleatória de %d seções", max_sections)

        # Semáforo para limitar seções concorrentes (separado do semáforo de arquivos)
        section_sem = asyncio.Semaphore(self._max_concurrent)

        # Processar seções em lotes paralelos
        BATCH = 500
        for batch_start in range(0, len(sections), BATCH):
            batch = sections[batch_start:batch_start + BATCH]
            tasks = [
                self._process_one_section(
                    section_sem, client, api, ciclo, pleito,
                    section, file_types, uf, len(sections),
                )
                for section in batch
            ]
            await asyncio.gather(*tasks)

        logger.info(
            "Concluído %s: %d seções, %d baixados, %d ignorados, %d erros",
            uf.upper(),
            self._stats["sections_processed"],
            self._stats["downloaded"],
            self._stats["skipped"],
            self._stats["errors"],
        )
        return self._stats

    async def download_sample(
        self,
        client: TSEClient,
        api: TSEApi,
        ciclo: str,
        pleito: str,
        states: list[str],
        sections_per_state: int = 50,
        file_types: Optional[list[str]] = None,
    ) -> dict:
        """Baixa amostra de dados de múltiplos estados."""
        logger.info(
            "Baixando amostra: %d estados, %d seções/estado",
            len(states),
            sections_per_state,
        )
        all_stats = _new_stats()

        for uf in states:
            self._stats = _new_stats()
            await self.download_state(
                client, api, ciclo, pleito, uf,
                file_types=file_types,
                max_sections=sections_per_state,
            )
            for k in all_stats:
                all_stats[k] += self._stats[k]

        logger.info(
            "Amostra concluída: %d seções, %d baixados, %d erros",
            all_stats["sections_processed"],
            all_stats["downloaded"],
            all_stats["errors"],
        )
        return all_stats
