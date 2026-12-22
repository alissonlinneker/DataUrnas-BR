"""Compare the independent recount with the project's published tables.

Reads them from `ref/` in the current directory, a link to data/parquet/2026 made by run.sh.
"""
import sys

import duckdb

TMP, OUT = sys.argv[1], sys.argv[2]
c = duckdb.connect()
c.sql("set threads=32")
for v in ('bus', 'pres', 'cargos'):
    c.sql(f"create view {v} as from '{TMP}/{v}_*.parquet'")
for t in ('1t', '2t'):
    c.sql(f"create view man{t} as from read_csv('{TMP}/manifesto_bu_2026_{t}.csv.gz', all_varchar=true)")


FALHAS = []


def show(titulo, q, n=40, zero=(), cheio=()):
    """Print a query. Columns in `zero` must be 0 and columns in `cheio` above 0 in every row;
    anything else, or no row at all, is a failure and the script ends with code 1."""
    print(f'\n### {titulo}')
    r = c.sql(q)
    print('|'.join(r.columns))
    rows = r.fetchall()
    if zero or cheio:
        ruins = [x for x in rows for k, v in zip(r.columns, x, strict=True)
                 if (k in zero and v != 0) or (k in cheio and not v)]
        if ruins or not rows:
            FALHAS.append(f'{titulo}: {ruins[:3] or "no row"}')
    for x in rows[:n]:
        print(x)
    if len(rows) > n:
        print(f'... {len(rows)} linhas')


show('BUs', "select turno,tipo,count(*) n,count(distinct (uf,mun,zona,secao)) secoes,count(distinct sha512) sha_distintos,sum(comparecimento) comp,min(bytes),max(bytes) from bus group by all order by all")
show('flags', "select turno,f,count(*) n,min(arquivo) ex from (select turno,arquivo,unnest(string_split(flags,'|')) f from bus where flags<>'') group by all order by 1,3 desc", 80)
show('erros de estrutura, cadeia de hash e soma de votos', """select count(*) bus,
 count(*) filter(flags like '%estrutura:%') estrutura,count(*) filter(flags like '%cadeia_hash%') cadeia,
 count(*) filter(flags like '%soma_votos_%') soma from bus""", zero=('estrutura', 'cadeia', 'soma'), cheio=('bus',))
for t in (1, 2):
    show(f'BUs do manifesto {t}t sem par na recontagem e o contrario', f"""select count(*) linhas,count(*) filter(b.arquivo is null) so_manifesto,
     count(*) filter(m.arquivo is null) so_meu,count(*) filter(m.sha512<>b.sha512) sha512_dif
     from (from man{t}t where tipo in ('bu','busa')) m full join (from bus where turno={t}) b using(arquivo)""",
         zero=('so_manifesto', 'so_meu', 'sha512_dif'), cheio=('linhas',))
show('manifesto', "from man1t limit 1")
for k in ('versao', 'tipo_urna', 'tipo_arquivo', 'motivo_sa', 'carga_tipo', 'n_cargas', 'hist_impresso'):
    show(k, f"select turno,{k},count(*) n,count(distinct uf) ufs from bus group by all order by 1,3 desc")
show('cargos por UF minoritarios', """with g as (select turno,uf,cargos,count(*) n from bus group by all)
 select *, sum(n) over (partition by turno,uf) tot from g qualify n < max(n) over (partition by turno,uf) order by turno,uf,n desc""", 80)
show('cargos majoritarios', "select turno,uf,arg_max(cargos,n) cargos,max(n) n from (select turno,uf,cargos,count(*) n from bus group by all) group by 1,2 order by 1,2", 60)
show('horarios', "select turno,min(abertura),max(abertura),min(encerramento),max(encerramento),min(emissao),max(emissao) from bus group by 1 order by 1")
show('SA', "select turno,uf,motivo_sa,tipo_arquivo,count(*) n,sum(comparecimento) comp,count(distinct num_urna) urnas,min(emissao),max(emissao) from bus where tipo='busa' group by all order by all", 80)

c.sql("""create table br as select turno,uf,case when tipo=1 and codigo in (select numero from 'ref/candidatos.parquet') then 'v_'||codigo
 when tipo=1 then 'votos_nulos_tecnicos' when tipo=2 then 'votos_brancos' when tipo=3 then 'votos_nulos'
 else 'tipo_'||tipo||'_'||coalesce(codigo,0) end k, sum(votos) v from pres group by all""")
show('nominais fora da lista de candidatos', "select turno,codigo,partido,sum(votos) votos,count(*) secoes,count(distinct uf) ufs from pres where tipo=1 and codigo not in (select numero from 'ref/candidatos.parquet') group by all")
show('Presidente Brasil', "select turno,k,sum(v) v from br group by all order by 1,3 desc")
for t, d in ((1, 'ref'), (2, 'ref/t2')):
    c.sql(f"create or replace temp table ruf as select uf,k,v from (unpivot (select * exclude(data_totalizacao,hora_totalizacao) from (select uf,data_totalizacao,hora_totalizacao,votos_brancos,votos_nulos,votos_nulos_tecnicos,columns('v_.*') from '{d}/resultado_uf.parquet')) on * exclude(uf) into name k value v)")
    show(f'UF x recontagem {t}t: celulas comparadas e diferentes', f"""with j as (select coalesce(a.uf,b.uf) uf,coalesce(a.k,b.k) k,coalesce(a.v,0) oficial,coalesce(b.v,0) meu from ruf a full join (from br where turno={t}) b using(uf,k))
      select count(*) celulas,count(*) filter(oficial<>meu) diferentes,sum(abs(oficial-meu)) dif_abs from j""",
         zero=('diferentes', 'dif_abs'), cheio=('celulas',))
    show('detalhe', f"""with j as (select coalesce(a.uf,b.uf) uf,coalesce(a.k,b.k) k,coalesce(a.v,0) oficial,coalesce(b.v,0) meu from ruf a full join (from br where turno={t}) b using(uf,k)) from j where oficial<>meu order by all""", 60)
    show(f'candidatos {t}t', f"select count(*) n,count(*) filter(votos is distinct from v) dif from '{d}/candidatos.parquet' a left join (select k,sum(v) v from br where turno={t} group by 1) b on b.k='v_'||a.numero",
         zero=('dif',), cheio=('n',))
    show(f'municipio {t}t', f"""with m as (select mun,sum(votos) filter(tipo=1) nom,sum(votos) filter(tipo=2) br,sum(votos) filter(tipo=3) nu,sum(votos) filter(codigo=13) v13,sum(votos) filter(codigo=22) v22 from pres where turno={t} group by 1)
      select count(*) n,count(*) filter(m.mun is null) sem, count(*) filter(v_13<>coalesce(v13,0) or v_22<>coalesce(v22,0) or votos_brancos<>coalesce(br,0)) dif_13_22_br, count(*) filter(votos_nulos<>coalesce(nu,0)) dif_nulos, count(*) filter(votos_nominais+votos_nulos_tecnicos<>coalesce(nom,0)) dif_nominais, count(*) filter(a.comparecimento<>q.c) dif_comp from '{d}/resultado_municipio.parquet' a left join m on m.mun=a.cd_mun::int left join (select mun,sum(comparecimento) c from bus where turno={t} group by 1) q on q.mun=a.cd_mun::int""",
         zero=('dif_13_22_br', 'dif_nulos', 'dif_nominais', 'dif_comp'), cheio=('n',))
    show(f'comparecimento UF {t}t', f"select count(*) n,count(*) filter(a.comparecimento<>b.c) dif_comp,count(*) filter(a.secoes_instaladas<>b.n) dif_secoes,sum(a.comparecimento) oficial,sum(b.c) meu from '{d}/resultado_uf.parquet' a full join (select uf,sum(comparecimento) c,count(*) n from bus where turno={t} group by 1) b using(uf)",
         zero=('dif_comp', 'dif_secoes'), cheio=('n',))

c.sql("""create table v1 as select uf,cd_mun::int mun,zona::int zona,secao::int secao,
 case tipo_voto when 'nominal' then 1 when 'branco' then 2 when 'nulo' then 3 when 'legenda' then 4 else 9 end tipo,
 coalesce(case when tipo_voto in ('nominal','legenda') then numero end,0) codigo,coalesce(case when tipo_voto in ('nominal','legenda') then partido end,0) partido,votos from 'ref/votos_presidente_2026.parquet'""")
show('tipos na tabela 1t', "select tipo_voto,count(*),sum(votos) from 'ref/votos_presidente_2026.parquet' group by 1")
c.sql("create table j1 as select uf,mun,zona,secao,tipo,codigo,partido,a.votos va,b.votos vb from v1 a full join (select uf,mun,zona,secao,tipo,coalesce(codigo,0) codigo,coalesce(partido,0) partido,votos from pres where turno=1) b using(uf,mun,zona,secao,tipo,codigo,partido)")
show('secao a secao 1t (linhas candidato x secao)', "select count(*) linhas,count(*) filter(va is null) so_meu,count(*) filter(vb is null) so_projeto,count(*) filter(va<>vb) valor_dif,count(distinct (uf,mun,zona,secao)) filter(va is distinct from vb) secoes_dif from j1",
     zero=('so_meu', 'so_projeto', 'valor_dif', 'secoes_dif'), cheio=('linhas',))
show('ex', "from j1 where va is distinct from vb order by all", 30)
c.sql("""create table s1 as select * from (select uf,cd_mun::int mun,zona::int zona,secao::int secao,* exclude(uf,cd_mun,zona,secao) from 'ref/secoes_2026.parquet') """)
show('status 1t', "select status,origem_bu,count(*) from s1 group by all order by 3 desc")
show('campos 1t', """select count(*) n,count(*) filter(a.mun is null) sem_projeto,
 count(*) filter(a.comparecimento_bu is distinct from b.comparecimento) comp,count(*) filter(a.aptos is distinct from b.aptos) aptos,
 count(*) filter(a.numero_interno_urna is distinct from b.num_urna) urna,count(*) filter(a.versao_votacao is distinct from b.versao) versao,
 count(*) filter(a.codigo_carga is distinct from b.cod_carga) carga,count(*) filter(a.hora_abertura is distinct from b.abertura) abert,
 count(*) filter(a.hora_encerramento is distinct from b.encerramento) encerr,count(*) filter(a.data_hora_emissao is distinct from b.emissao) emis,
 count(*) filter(a.habilitados_biometria is distinct from b.bio) bio,count(*) filter(a.local_votacao is distinct from b.bu_local) loc
 from (from bus where turno=1) b left join (from s1 where municipio_bu is not null) a using(uf,mun,zona,secao)""")
show('secoes do projeto com BU sem par', "select count(*) from (from s1 where municipio_bu is not null) a anti join (from bus where turno=1) b using(uf,mun,zona,secao)")
c.sql("""create table s2 as select * from (select uf,cd_mun::int mun,zona::int zona,secao::int secao,* exclude(uf,cd_mun,zona,secao) from 'ref/t2/secoes_t2.parquet')""")
c.sql("create table p2 as select uf,mun,zona,secao,coalesce(sum(votos) filter(tipo=1 and codigo=13),0) m13,coalesce(sum(votos) filter(tipo=1 and codigo=22),0) m22,coalesce(sum(votos) filter(tipo=2),0) mb,coalesce(sum(votos) filter(tipo=3),0) mn,sum(votos) mt from pres where turno=2 group by all")
# A section with zero voters has no vote entry in its BU, so it has no row in p2: it counts as zero
show('secao a secao 2t', """select count(*) n,count(*) filter(a.uf is null) so_meu,
 count(*) filter(b.uf is null and total=0) sem_nenhum_voto,count(*) filter(b.uf is null and total<>0) so_projeto,
 count(*) filter((v13,v22,brancos,nulos,total) is distinct from
  (coalesce(m13,0),coalesce(m22,0),coalesce(mb,0),coalesce(mn,0),coalesce(mt,0))) votos_dif from s2 a full join p2 b using(uf,mun,zona,secao)""",
     zero=('so_meu', 'so_projeto', 'votos_dif'), cheio=('n',))
show('ex 2t', "select * from s2 a full join p2 b using(uf,mun,zona,secao) where (v13,v22,brancos,nulos,total) is distinct from (m13,m22,mb,mn,mt)", 10)
show('campos 2t', """select count(*) n,count(*) filter(a.comparecimento is distinct from b.comparecimento) comp,count(*) filter(a.aptos is distinct from b.aptos) aptos,
 count(*) filter(a.numero_interno_urna is distinct from b.num_urna) urna,count(*) filter(a.versao_votacao is distinct from b.versao) versao,
 count(*) filter(a.hora_abertura_local is distinct from b.abertura) abert,count(*) filter(a.hora_encerramento_local is distinct from b.encerramento) encerr,
 count(*) filter(a.emissao_local is distinct from b.emissao) emis,count(*) filter(a.sha512_bu is distinct from b.sha512) sha512
 from (from bus where turno=2) b left join s2 a using(uf,mun,zona,secao)""")

show('conteudo identico, todos os cargos, por turno (pares por acaso: limite superior)', """with b as (from bus where comparecimento>=100),
 n as (select *,count(*) over (partition by turno,uf,comparecimento) m from b)
 select turno,uf='zz' exterior,count(*) secoes,sum(m-1)/2 pares_mesma_uf_mesmo_comp,sum((m-1)*exp(log_bound))/2 limite_pares_esperado from n group by all order by 1,2""")
show('pares identicos observados', """select turno,uf='zz' exterior,sum(n*(n-1)/2) pares,count(*) grupos,max(n) maior from (select turno,uf,fp_total,count(*) n from bus where comparecimento>=100 group by all having n>1) group by all order by all""")
show('pares identicos 1t, detalhe', """select * from (select uf,mun,zona,secao,comparecimento,cargos,num_urna,fp_total,count(*) over (partition by fp_total) k from bus where turno=1 and comparecimento>=100) where k>1 order by fp_total""", 40)
show('1t qualquer comparecimento', "select count(*) grupos,sum(n) secoes,max(c) maior_comp from (select fp_total,count(*) n,max(comparecimento) c from bus where turno=1 group by 1 having n>1)")
show('por cargo, comp>=100: pares observados x limite superior', """with b as (from cargos where comp>=100),
 o as (select turno,cargo,sum(n*(n-1)/2) obs from (select turno,uf,cargo,comp,fp,count(*) n from b group by all) group by all),
 l as (select turno,cargo,sum((m-1)*exp(lb))/2 lim,sum(m-1)/2 pares from (select *,count(*) over (partition by turno,uf,cargo,comp) m from b) group by all)
 select turno,cargo,pares,obs,lim from o join l using(turno,cargo) order by 1,2""")
show('pares por cargo proporcional/governador 1t', "select a.uf,a.cargo,a.comp,list(a.arquivo) arqs from cargos a where a.turno=1 and a.comp>=100 and a.cargo in (6,7,8,3,5) group by a.uf,a.cargo,a.comp,a.fp having count(*)>1 order by cargo", 25)
show('urna em mais de uma secao no turno', "select turno,count(*) urnas,sum(n) secoes,max(n) from (select turno,num_urna,count(*) n from bus where tipo='bu' group by all having n>1) group by 1 order by 1")
show('codigo de carga em mais de uma secao no turno', "select turno,count(*) cargas,sum(n) secoes,max(n) from (select turno,cod_carga,count(*) n from bus group by all having n>1) group by 1 order by 1")
show('sha512 repetido', "select turno,count(*) from (select turno,sha512,count(*) n from bus group by all having n>1) group by 1")
c.sql(f"copy (select * from bus where flags<>'') to '{OUT}/flags.csv'")
c.sql(f"copy (from br order by all) to '{OUT}/presidente_uf.csv'")
c.sql(f"copy (select turno,uf,mun,zona,secao,comparecimento,fp_total,sha512 from bus) to '{OUT}/secoes.parquet' (compression zstd)")
for t in (1, 2):
    cols = [r[0] for r in c.sql(f"describe man{t}t").fetchall()]
    print('colunas manifesto', cols)
    k = [x for x in cols if 'sha512' in x.lower() and 'bu' in x.lower()] or [x for x in cols if 'sha512' in x.lower()]
    for col in k:
        show(f'manifesto {t}t {col}', f"select count(*) bus,count(m.h) casados from (from bus where turno={t}) b left join (select distinct lower({col}) h from man{t}t) m on m.h=b.sha512")

show('tipo_arquivo fora do comum', "select turno,uf,mun,zona,secao,tipo,tipo_urna,tipo_arquivo,motivo_sa,comparecimento,emissao from bus where tipo='bu' and tipo_arquivo<>1 order by all", 60)
show('datas/horas atipicas', "select turno,arquivo,abertura,encerramento,emissao,geracao,comparecimento,flags from bus where flags like '%dia_%' or flags like '%ordem_horarios%' or flags like '%formato%' order by all", 60)
show('demais flags', "select turno,arquivo,comparecimento,flags from bus where regexp_replace(flags,'comp_cargo_menor_[0-9]+_transito\\|?','','g')<>'' and flags not like '%dia_%' order by all", 60)

# Chance level for repeated presidential tuples: if repeats are coincidences, moving
# d votes between 13 and 22 must give as many matching ordered pairs as d = 0.
for t in (1, 2):
    c.sql(f"""create or replace temp table k as select uf,mun*100000000+zona*10000+secao id,sum(votos) n,
     coalesce(sum(votos) filter(tipo=1 and codigo=13),0) a,coalesce(sum(votos) filter(tipo=1 and codigo=22),0) b,
     string_agg(tipo||':'||coalesce(codigo,0)||':'||votos,',' order by tipo,codigo) filter(not(tipo=1 and codigo in (13,22))) o
     from pres where turno={t} group by uf,mun,zona,secao having n>=100""")
    print(f'\n### pares ordenados com mesma tupla de Presidente deslocada em d votos, {t}t')
    for d in range(-5, 6):
        print(d, c.sql(f"""select count(*) from k x join k y on x.uf=y.uf and x.a+({d})=y.a and x.b-({d})=y.b
         and x.o is not distinct from y.o and x.id<>y.id""").fetchall()[0][0])

print('\n### resultado')
if FALHAS:
    print('\n'.join(FALHAS))
    sys.exit(f'{len(FALHAS)} conferencias com diferenca ou vazias')
print('todas as conferencias exigidas deram zero diferenca')
