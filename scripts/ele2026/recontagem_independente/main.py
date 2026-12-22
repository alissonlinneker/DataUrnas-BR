"""Recount every 2026 BU of the public release with the bu_der decoder.

Run through run.sh, which downloads the release files and checks their SHA-512 first.
"""
import glob
import hashlib
import json
import os
import re
import sys
import tarfile
from multiprocessing import Pool

import pyarrow as pa
import pyarrow.parquet as pq
import zstandard

from bu_der import BuError, chain, decode, log_mode_pmf

TMP, OUT = sys.argv[1], sys.argv[2]
DIA = {1: '20261004', 2: '20261025'}
PLEITO = {1: 3220, 2: 3221}
ELEICAO_PR = {1: 6257, 2: 6258}
NOME = re.compile(r'^o(\d{5})([a-z]{2})(\d{5})(\d{4})(\d{4})-(bu|busa)\.dat$')


def check(nome, b, uf, t):
    """Decode and cross-check one BU. Returns (row, presidential rows, cargo rows)."""
    flags = []
    row = {'arquivo': nome, 'turno': t, 'uf': uf, 'bytes': len(b),
           'sha512': hashlib.sha512(b).hexdigest()}
    m = NOME.match(os.path.basename(nome))
    if not m:
        flags.append('nome_fora_do_padrao')
    else:
        pl, fuf, mun, zona, sec, kind = m.groups()
        row |= {'mun': int(mun), 'zona': int(zona), 'secao': int(sec), 'tipo': kind}
        if fuf != uf:
            flags.append('uf_nome_x_pacote')
        if int(pl) != PLEITO[t]:
            flags.append('pleito_nome')
    try:
        r = decode(b)
    except (BuError, IndexError) as e:
        row['flags'] = ['estrutura:' + str(e)]
        return row, [], []
    im, iz, il, isec = r['ident']
    row['bu_local'] = il
    if m and (im, iz, isec) != (row['mun'], row['zona'], row['secao']):
        flags.append('ident_bu_x_nome')
    if r['env_ident'][0] == 'secao':
        if r['env_ident'][1:] != r['ident']:
            flags.append('ident_envelope_x_bu')
    elif r['env_ident'][1:3] != (im, iz):
        flags.append('ident_envelope_cont_x_bu')
    ic = r['ident_carga']
    if ic[0] == 'secao' and (ic[1], ic[2], ic[4]) != (im, iz, isec):
        flags.append('carga_secao_outra')
    row['carga_tipo'] = ic[0]
    if r['cab'][1] != (2, PLEITO[t]) or r['env_cab'][1] != (2, PLEITO[t]):
        flags.append('pleito_bu')
    if r['env_tipo'] != 1:
        flags.append('tipo_envelope')
    if r['fase'] != 2 or r['env_fase'] != 2:
        flags.append('fase_nao_oficial')
    if r['env_urna']:
        flags.append('urna_no_envelope')
    for k in ('tipo_urna', 'versao', 'num_urna', 'dt_carga', 'cod_carga', 'tipo_arquivo',
              'motivo_sa', 'emissao', 'abertura', 'encerramento', 'comparecimento', 'hist_impresso'):
        row[k] = r[k]
    row['geracao'] = r['cab'][0]
    # The apuration system (SA) leaves the header turnout at 0: use the office turnout
    if r['dados_sa'] is not None:
        if r['comparecimento'] != 0:
            flags.append('sa_comparecimento_nao_zero')
        r['comparecimento'] = row['comparecimento'] = max(
            (c[2] for el in r['eleicoes'] for c in el['cargos']), default=0)
    row['n_cargas'] = len(r['hist_cargas'])
    if r['cod_carga'] not in r['hist_cargas']:
        flags.append('carga_fora_do_historico')
    if len(set(r['hist_cargas'])) != len(r['hist_cargas']):
        flags.append('historico_carga_repetido')
    if r['hist_impresso'] or r['deslig_impr']:
        flags.append('voto_impresso')
    for k in ('abertura', 'encerramento', 'emissao', 'geracao'):
        if row[k] is not None:
            if not re.fullmatch(r'\d{8}T\d{6}', row[k]):
                flags.append('formato_' + k)
            elif row[k][:8] != DIA[t]:
                flags.append('dia_' + k)
    if r['abertura'] and not r['abertura'] <= r['encerramento'] <= r['emissao'] <= row['geracao']:
        flags.append('ordem_horarios')
    if r['detalhe'] is not None:
        row['sem_bio'], row['bio'], row['biogr'] = r['detalhe']
        if sum(r['detalhe']) != r['comparecimento']:
            flags.append('detalhe_x_comparecimento')
    row['cargos'] = ','.join(f"{el['id']}:" + '+'.join(str(c[0]) for c in el['cargos']) for el in r['eleicoes'])
    seen = [c[0] for el in r['eleicoes'] for c in el['cargos']]
    if len(set(seen)) != len(seen):
        flags.append('cargo_repetido')
    pres, cargos, tupla = [], [], []
    for el in r['eleicoes']:
        a = el['aptos']
        if a[0] != a[1] + a[2]:
            flags.append('aptos_soma')
        bad = chain(r, el)
        if bad:
            flags.append('cadeia_hash')
        for cargo, tipo_cargo, comp, _, vs in el['cargos']:
            tot = sum(v[1] for v in vs)
            vagas = 2 if cargo == 5 else 1
            if tot != comp * vagas:
                flags.append(f'soma_votos_{cargo}')
            if comp > a[0]:
                flags.append(f'comp_cargo_maior_aptos_{cargo}')
            if comp > r['comparecimento']:
                flags.append(f'comp_cargo_maior_{cargo}')
            elif comp < r['comparecimento']:
                # Expected for voters in transit, who vote only in the national election:
                # the gap may not exceed the gap in eligible voters between the elections
                gap = max(x['aptos'][0] for x in r['eleicoes']) - a[0]
                flags.append(f'comp_cargo_menor_{cargo}_'
                             + ('transito' if r['comparecimento'] - comp <= gap else 'inexplicado'))
            if (tipo_cargo == 2) != (cargo in (6, 7, 8, 13)):
                flags.append(f'tipo_cargo_{cargo}')
            keys = [(v[0], v[2], v[3]) for v in vs]
            if len(set(keys)) != len(keys):
                flags.append(f'votavel_repetido_{cargo}')
            cods = [(v[0], v[3]) for v in vs if v[3] is not None]
            if len(set(cods)) != len(cods):
                flags.append(f'numero_em_dois_partidos_{cargo}')
            if sorted(v[4] for v in vs) != list(range(1, len(vs) + 1)):
                flags.append(f'ordem_hash_{cargo}')
            for tipo, q, part, cod, _, _ in vs:
                if (cod is None) != (tipo in (2, 3, 5)):
                    flags.append(f'ident_votavel_{cargo}')
                if tipo == 1 and cargo < 1000 and int(str(cod)[:2]) != part:
                    flags.append(f'prefixo_partido_{cargo}')
                if q <= 0 or tipo not in (1, 2, 3, 4):
                    flags.append(f'votavel_atipico_{cargo}:tipo{tipo}:q{min(q, 1)}')
            canon = sorted((v[0], v[2] or 0, v[3] or 0, v[1]) for v in vs)
            tupla.append((cargo, canon))
            fp = hashlib.blake2b(repr(canon).encode(), digest_size=12).hexdigest()
            lb = log_mode_pmf([v[1] for v in vs if v[1]]) if tot and cargo != 5 else None
            cargos.append((nome, t, uf, cargo, comp, tot, fp, lb))
            if cargo == 1:
                if el['id'] != ELEICAO_PR[t]:
                    flags.append('eleicao_presidente')
                row['aptos'], row['aptos_secao'], row['aptos_tte'] = a
                pres += [(t, uf, row['mun'], row['zona'], row['secao'], v[0], v[3], v[2], v[1]) for v in vs]
    row['fp_total'] = hashlib.blake2b(repr(sorted(tupla)).encode(), digest_size=16).hexdigest()
    lbs = [c[7] for c in cargos if c[7] is not None]
    row['log_bound'] = min(lbs) if lbs else None
    row['flags'] = sorted(set(flags))
    return row, pres, cargos


ROW_SCHEMA = pa.schema(
    [(k, pa.string()) for k in ('arquivo', 'uf', 'sha512', 'tipo', 'versao', 'dt_carga', 'cod_carga', 'motivo_sa',
                                'emissao', 'abertura', 'encerramento', 'geracao', 'cargos', 'carga_tipo',
                                'fp_total', 'flags')]
    + [(k, pa.int64()) for k in ('turno', 'bytes', 'mun', 'zona', 'secao', 'bu_local', 'tipo_urna', 'num_urna',
                                 'tipo_arquivo', 'comparecimento', 'hist_impresso', 'n_cargas', 'sem_bio', 'bio',
                                 'biogr', 'aptos', 'aptos_secao', 'aptos_tte')]
    + [('log_bound', pa.float64())])
PRES = ('turno', 'uf', 'mun', 'zona', 'secao', 'tipo', 'codigo', 'partido', 'votos')
CARGOS = ('arquivo', 'turno', 'uf', 'cargo', 'comp', 'total', 'fp', 'lb')


def shard(kind, tag, names, rows):
    types = {'uf': pa.string(), 'arquivo': pa.string(), 'fp': pa.string(), 'lb': pa.float64()}
    cols = {n: pa.array(v, types.get(n, pa.int64())) for n, v in zip(names, zip(*rows, strict=True), strict=False)}
    pq.write_table(pa.table(cols), f'{TMP}/{kind}_{tag}.parquet')


def selftest(nome, b, uf, t):
    """Corruption control: a changed vote count or an extra byte must be caught."""
    i = b.index(b'\x81\x01\x01\x82') + 4
    i += b[i]  # last octet of quantidadeVotos of the first nominal entry
    return {'intacto': check(nome, b, uf, t)[0]['flags'],
            'byte_extra': check(nome, b + b'\0', uf, t)[0]['flags'],
            'voto_alterado': check(nome, b[:i] + bytes([b[i] ^ 1]) + b[i + 1:], uf, t)[0]['flags']}


def control_ok(c):
    """True when both corruptions raised a flag that the intact file does not have."""
    return c is not None and all(set(c[k]) - set(c['intacto']) for k in ('byte_extra', 'voto_alterado'))


def work(path):
    """Stream one tar.zst, decode every member, write parquet shards, drop the tar."""
    t, uf = re.search(r'_(\d)t_(\w\w)\.tar\.zst$', path).groups()
    t, tag, uf = int(t), f'{t}{uf}', uf.lower()
    rows, pres, cargos, control = [], [], [], None
    with open(path, 'rb') as fh:
        rd = zstandard.ZstdDecompressor(max_window_size=1 << 27).stream_reader(fh)
        with tarfile.open(fileobj=rd, mode='r|') as tf:
            for m in tf:
                assert m.isfile(), m.name
                b = tf.extractfile(m).read()
                control = control or selftest(m.name, b, uf, t)
                a, p, c = check(m.name, b, uf, t)
                a['flags'] = '|'.join(a['flags'])
                rows.append(a)
                pres += p
                cargos += c
    pq.write_table(pa.Table.from_pylist(rows, schema=ROW_SCHEMA), f'{TMP}/bus_{tag}.parquet')
    shard('pres', tag, PRES, pres)
    shard('cargos', tag, CARGOS, cargos)
    os.unlink(path)
    return tag, len(rows), control


if __name__ == '__main__':
    paths = sorted(glob.glob(f'{TMP}/acervo_bu_2026_*.tar.zst'), key=os.path.getsize, reverse=True)
    assert len(paths) == int(os.environ.get('N_TARS', 56)), len(paths)
    S = {}
    with Pool(min(60, len(os.sched_getaffinity(0)))) as pool:
        for tag, n, control in pool.imap_unordered(work, paths):
            S[tag] = {'arquivos': n, 'controle': control}
            print(tag, n, flush=True)
    print('total', sum(x['arquivos'] for x in S.values()))
    json.dump(S, open(f'{OUT}/etapa1.json', 'w'), indent=1, ensure_ascii=False)
    missed = sorted(tag for tag, x in S.items() if not x['arquivos'] or not control_ok(x['controle']))
    if missed:
        sys.exit(f'empty package or corruption control not caught: {missed}')
