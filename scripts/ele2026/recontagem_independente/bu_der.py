"""Minimal strict DER decoder for the Brazilian ballot-box report (BU).

Written from scratch from spec/v2/bu.asn1 only. It shares no code with the
project's own parser and uses no ASN.1 library. Every SEQUENCE is walked field
by field; an unexpected tag, a non-minimal length or any byte left over inside
or after a structure raises BuError or is recorded as a flag.
"""
import hashlib
import math

CARGO = {1: 'presidente', 3: 'governador', 5: 'senador', 6: 'dep_federal',
         7: 'dep_estadual', 8: 'dep_distrital'}
# Expected tag bytes (module uses IMPLICIT TAGS)
INT, OCT, ENUM, SEQ, GSTR = 0x02, 0x04, 0x0A, 0x30, 0x1B


class BuError(Exception):
    pass


def tlv(b, i, end):
    """Return (tag byte, content start, content end) of the TLV at i."""
    if i + 2 > end:
        raise BuError(f'truncated header at {i}')
    tag = b[i]
    if tag & 0x1F == 0x1F:
        raise BuError(f'multi-byte tag at {i}')
    n = b[i + 1]
    i += 2
    if n & 0x80:
        k = n & 0x7F
        if k == 0 or k > 4 or i + k > end:
            raise BuError(f'bad length form at {i}')
        n = int.from_bytes(b[i:i + k], 'big')
        if n < 0x80 or b[i] == 0:
            raise BuError(f'non-minimal length at {i}')
        i += k
    if i + n > end:
        raise BuError(f'length overruns parent at {i}')
    return tag, i, i + n


class Cur:
    """Cursor over the content octets of one constructed value."""
    __slots__ = ('b', 'i', 'end')

    def __init__(self, b, i, end):
        self.b, self.i, self.end = b, i, end

    def peek(self):
        return self.b[self.i] if self.i < self.end else None

    def take(self, want):
        tag, s, e = tlv(self.b, self.i, self.end)
        if tag != want:
            raise BuError(f'tag {tag:#x} where {want:#x} expected at {self.i}')
        self.i = e
        return s, e

    def sub(self, want=SEQ):
        s, e = self.take(want)
        return Cur(self.b, s, e)

    def int(self, want=INT):
        s, e = self.take(want)
        if e == s:
            raise BuError(f'empty integer at {s}')
        if e - s > 1 and ((self.b[s] == 0 and self.b[s + 1] < 0x80)
                          or (self.b[s] == 0xFF and self.b[s + 1] >= 0x80)):
            raise BuError(f'non-minimal integer at {s}')
        return int.from_bytes(self.b[s:e], 'big', signed=True)

    def str(self):
        s, e = self.take(GSTR)
        return self.b[s:e].decode('latin-1')

    def raw(self):
        s, e = self.take(OCT)
        return self.b[s:e]

    def done(self, what):
        if self.i != self.end:
            raise BuError(f'{self.end - self.i} extra bytes in {what}')


def cabecalho(c):
    h = c.sub()
    data = h.str()
    t = h.peek()
    if t not in (0x81, 0x82, 0x83):
        raise BuError(f'IDEleitoral tag {t}')
    ident = (t & 0x1F, h.int(t))
    h.done('CabecalhoEntidade')
    return data, ident


def municipio_zona(c):
    m = c.sub()
    r = m.int(), m.int()
    m.done('MunicipioZona')
    return r


def ident_secao(s):
    r = (*municipio_zona(s), s.int(), s.int())
    s.done('IdentificacaoSecaoEleitoral')
    return r


def ident_urna(c):
    """IdentificacaoUrna: ('secao', mun, zona, local, secao) or ('cont', mun, zona)."""
    if c.peek() == 0xA0:
        return ('secao', *ident_secao(c.sub(0xA0)))
    s = c.sub(0xA1)
    r = ('cont', *municipio_zona(s))
    s.done('IdentificacaoContingencia')
    return r


def urna(c):
    u = c.sub()
    r = {'tipo_urna': u.int(ENUM), 'versao': u.str()}
    cr = u.sub()
    r['ident_carga'] = ident_urna(cr)
    cg = cr.sub()
    r['num_urna'] = cg.int()
    r['serie_fc'] = cg.raw().hex()
    g = cg.sub()
    r['gerador'] = (g.str(), g.str(), g.str())
    g.done('IdentificadorGeradorMidia')
    r['dt_carga'] = cg.str()
    r['cod_carga'] = cg.str()
    cg.done('Carga')
    cr.done('CorrespondenciaResultado')
    r['tipo_arquivo'] = u.int(ENUM)
    r['serie_fv'] = u.raw().hex()
    r['motivo_sa'] = None
    if u.peek() is not None:
        t = u.peek()
        if t not in (0xA0, 0xA1, 0xA2, 0xA3):
            raise BuError(f'TipoApuracaoSA tag {t:#x}')
        a = u.sub(t)
        r['motivo_sa'] = f'{t & 0x1F}:{a.int(ENUM)}:{a.int(ENUM)}'
        a.done('TipoApuracaoSA')
    u.done('Urna')
    return r


def votavel(v):
    tipo, qtd = v.int(0x81), v.int(0x82)
    part = cod = None
    if v.peek() == 0xA3:
        iv = v.sub(0xA3)
        part, cod = iv.int(), iv.int()
        iv.done('IdentificacaoVotavel')
    ordem, h = v.int(), v.raw()
    v.done('TotalVotosVotavel')
    return tipo, qtd, part, cod, ordem, h


def decode(b):
    """Decode one BU file into a dict; raises BuError on any structural surprise."""
    top = Cur(b, 0, len(b))
    env = top.sub()
    top.done('file (trailing bytes)')
    r = {'env_cab': cabecalho(env), 'env_fase': env.int(ENUM), 'env_urna': env.peek() == SEQ}
    if r['env_urna']:
        urna(env)
    r['env_ident'] = ident_urna(env)
    r['env_tipo'] = env.int(ENUM)
    if env.peek() == SEQ:
        raise BuError('Seguranca present (encrypted BU)')
    inner = env.raw()
    env.done('EntidadeEnvelopeGenerico')

    top = Cur(inner, 0, len(inner))
    e = top.sub()
    top.done('conteudo (trailing bytes)')
    r['cab'] = cabecalho(e)
    r['fase'] = e.int(ENUM)
    r.update(urna(e))
    r['ident'] = ident_secao(e.sub())
    r['emissao'] = e.str()
    r['abertura'] = r['encerramento'] = r['deslig_impr'] = r['dados_sa'] = None
    if e.peek() == 0xA0:
        d = e.sub(0xA0)
        r['abertura'], r['encerramento'] = d.str(), d.str()
        if d.peek() is not None:
            r['deslig_impr'] = d.str()
        d.done('DadosSecao')
    else:
        d = e.sub(0xA1)
        sa = [d.int(), d.int()]
        if d.peek() is not None:
            sa.append(d.int())
        d.done('DadosSA')
        r['dados_sa'] = sa
    r['comparecimento'] = e.int()
    r['detalhe'] = None
    if e.peek() == 0xA1:
        d = e.sub(0xA1)
        r['detalhe'] = (d.int(), d.int(), d.int())
        d.done('DetalhamentoComparecimento')
    r['eleicoes'] = els = []
    res = e.sub()
    while res.peek() is not None:
        x = res.sub()
        el = {'id': x.int(), 'aptos': (x.int(), x.int(), x.int()), 'cargos': []}
        rv = x.sub()
        while rv.peek() is not None:
            y = rv.sub()
            tipo_cargo, comp = y.int(ENUM), y.int()
            tv = y.sub()
            while tv.peek() is not None:
                z = tv.sub()
                t = z.peek()
                if t not in (0x81, 0x82):
                    raise BuError(f'CodigoCargoConsulta tag {t:#x}')
                cargo = z.int(t) if t == 0x81 else 1000 + z.int(t)
                ordem = z.int()
                vs = []
                q = z.sub()
                while q.peek() is not None:
                    vs.append(votavel(q.sub()))
                z.done('TotalVotosCargo')
                el['cargos'].append((cargo, tipo_cargo, comp, ordem, vs))
            y.done('ResultadoVotacao')
        el['ult_hash'], el['assin'] = x.raw(), x.raw()
        x.done('ResultadoVotacaoPorEleicao')
        els.append(el)
    h = e.sub()
    r['hist_cargas'] = []
    while h.peek() is not None:
        r['hist_cargas'].append(h.str())
    r['hist_impresso'] = 0
    if e.peek() is not None:
        h = e.sub()
        while h.peek() is not None:
            k = h.sub()
            k.int(), k.int(), k.str()
            k.done('HistoricoVotoImpresso')
            r['hist_impresso'] += 1
    e.done('EntidadeBoletimUrna')
    return r


def chain(r, el):
    """Recompute the vote hash chain described in the TotalVotosVotavel comment.

    Returns the number of stored hashes that differ from the recomputed ones,
    plus one if the final hash differs.
    """
    m, z, _, s = r['ident']
    head = f"{r['cab'][1][1]:05d}|{el['id']:05d}|{m:05d}|{z:04d}|{s:04d}|{r['cod_carga']:0>24}"
    last = hashlib.sha512(head.encode()).digest()
    prev = last.hex().upper()
    bad = 0
    for cargo, _, _, _ordem, vs in sorted(el['cargos'], key=lambda c: c[3]):
        for tipo, qtd, part, cod, og, h in sorted(vs, key=lambda v: v[4]):
            txt = f'{prev}|{og}|{cargo % 1000}|{tipo}|{qtd}'
            if cod is not None:
                txt += f'|{cod}|{part}'
            last = hashlib.sha512(txt.encode()).digest()
            prev = last.hex().upper()
            bad += last != h
    return bad + (last != el['ult_hash'])


def log_mode_pmf(xs):
    """log of the multinomial pmf of counts xs at their own MLE.

    This is the largest probability any set of vote shares can give to xs, hence
    a strict upper bound for the chance that another box repeats it.
    """
    n = sum(xs)
    return math.lgamma(n + 1) + sum(x * math.log(x / n) - math.lgamma(x + 1) for x in xs if x)
