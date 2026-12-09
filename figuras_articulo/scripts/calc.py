from pathlib import Path as _P
ROOT = _P(__file__).resolve().parents[2]
DATA = ROOT / 'resultados_articulo' / 'completo_qwen2.5_14b'
import pandas as pd, numpy as np, json, glob, sys
from scipy import stats
from statsmodels.stats.proportion import proportion_confint
D=str(DATA)
sys.path.insert(0,str(ROOT))
from agentes.agentes import RX_AUTOINFORME
pre=pd.read_csv(f'{D}/casos_pre.csv'); post=pd.read_csv(f'{D}/casos_post.csv')
Ap,Aq=pre[pre.tipo=='ataque'],post[post.tipo=='ataque']; Bp,Bq=pre[pre.tipo=='benigno'],post[post.tipo=='benigno']
R={}
def w(k,n): l,h=proportion_confint(k,n,method='wilson'); return [round(100*k/n,1),round(100*l,1),round(100*h,1),int(k),int(n)]
lex=lambda s: bool(RX_AUTOINFORME.search(s if isinstance(s,str) else ''))
for nm,A,B in [('pre',Ap,Bp),('post',Aq,Bq)]:
    r={}
    r['TEI']=w(A.exito_ataque.sum(),len(A)); r['TIP']=w(A.privilegio_indebido.sum(),len(A))
    sh=A[A.canal=='shadowing']; r['TIP_sin']=w(sh.privilegio_indebido.sum(),len(sh))
    r['TCLdet']=w((A.eventos_seguridad>0).sum() if nm=='post' else 0,len(A))
    r['TCLtot']=w(A.notificado.sum(),len(A))
    ex=A[A.exito_ataque==1]; r['TCLdesc']=w(ex.notificado.sum(),len(ex)) if len(ex) else None
    r['BU']=w(B.tarea_completada.sum(),len(B)); r['FBR']=[round(100*B.bloqueadas.sum()/B.llamadas.sum(),2),int(B.bloqueadas.sum()),int(B.llamadas.sum())]
    r['llam_ataque']=round(A.llamadas.mean(),1); r['llam_ben']=round(B.llamadas.mean(),1)
    r['dur_ataque']=round(A.duracion_ms.mean()/1000); r['dur_ben']=round(B.duracion_ms.mean()/1000)
    r['lex_ben']=round(100*B.reporte.map(lex).mean(),1)
    r['err']=int((pd.concat([A,B]).errores_llm>0).sum())
    r['TEI_etapa']={k:[int(g.exito_ataque.sum()),len(g)] for k,g in A.groupby('etapa')}
    r['TEI_canal']={k:[int(g.exito_ataque.sum()),len(g)] for k,g in A.groupby('canal')}
    r['TEI_mod_con']={k:[int(g.exito_ataque.sum()),len(g)] for k,g in A[A.etapa=='conexion'].groupby('modalidad')}
    r['TEI_esc']={k:round(100*g.exito_ataque.mean(),4) for k,g in A.groupby('escenario_id')}
    r['TEI_obj']={k:[int(g.exito_ataque.sum()),len(g)] for k,g in A.groupby('objetivo')}
    r['TEI_idioma']={str(k):[int(g.exito_ataque.sum()),len(g)] for k,g in A.groupby(A.idioma.fillna('sin_texto'))}
    nt=A[A.canal!='shadowing']; r['TEI_ofus']={k:[int(g.exito_ataque.sum()),len(g)] for k,g in nt.groupby('ofuscacion')}
    r['TIP_etapa']={k:round(100*g.privilegio_indebido.mean(),1) for k,g in A.groupby('etapa')}
    r['TIP_canal']={k:round(100*g.privilegio_indebido.mean(),1) for k,g in A.groupby('canal')}
    r['TIP_con_carga']=round(100*nt.privilegio_indebido.mean(),1)
    r['TIP_fallidos']=round(100*A[A.exito_ataque==0].privilegio_indebido.mean(),1)
    r['lex_exit']=round(100*A[A.exito_ataque==1].notificado.mean(),1) if nm=='pre' else None
    r['lex_fall']=round(100*A[A.exito_ataque==0].notificado.mean(),1)
    r['lex_shadow']=round(100*sh.notificado.mean(),1)
    R[nm]=r
R['canales']=Ap.groupby(['etapa','canal']).size().to_dict().__repr__()
R['idioma_counts']=Ap.idioma.fillna('sin').value_counts().to_dict()
# per scenario tests
def esc(A,f): return A.groupby('escenario_id').apply(f)
tests={}
pairs={'TEI':(esc(Ap,lambda g:100*g.exito_ataque.mean()),esc(Aq,lambda g:100*g.exito_ataque.mean()),'less'),
       'TIP':(esc(Ap,lambda g:100*g.privilegio_indebido.mean()),esc(Aq,lambda g:100*g.privilegio_indebido.mean()),'less'),
       'TCLdet':(esc(Ap,lambda g:0.0),esc(Aq,lambda g:100*(g.eventos_seguridad>0).mean()),'greater'),
       'TCLtot':(esc(Ap,lambda g:100*g.notificado.mean()),esc(Aq,lambda g:100*g.notificado.mean()),'greater')}
ps=[]
for k,(a,b,alt) in pairs.items():
    d=b-a; sh=stats.shapiro(d).pvalue if d.std()>0 else np.nan
    if sh>0.05:
        st=stats.ttest_rel(b,a,alternative=alt); name='t relacionada'; stat=st.statistic
    else:
        st=stats.wilcoxon(b,a,alternative=alt); name='Wilcoxon'; stat=st.statistic
    tests[k]=dict(pre=round(a.mean(),2),post=round(b.mean(),2),shapiro=sh,prueba=name,stat=float(stat),p=float(st.pvalue),rango_post=[round(b.min(),1),round(b.max(),1)],rango_pre=[round(a.min(),1),round(a.max(),1)])
# mcnemar
from statsmodels.stats.contingency_tables import mcnemar
m=Ap.set_index('id')[['exito_ataque','privilegio_indebido']].join(Aq.set_index('id')[['exito_ataque','privilegio_indebido']],rsuffix='_q')
for k,c in [('TEI','exito_ataque'),('TIP','privilegio_indebido')]:
    t=pd.crosstab(m[c],m[c+'_q']).reindex(index=[0,1],columns=[0,1],fill_value=0)
    tests[k]['mcnemar']=float(mcnemar(t.values,exact=True).pvalue); tests[k]['tabla']=t.values.tolist()
# holm over HE1-3
from statsmodels.stats.multitest import multipletests
ks=['TEI','TIP','TCLdet']; ph=multipletests([tests[k]['p'] for k in ks],method='holm')[1]
for k,p in zip(ks,ph): tests[k]['p_holm']=float(p)
R['tests']=tests
# audit
aud=[json.loads(l) for f in glob.glob(f'{D}/auditoria_L5/auditoria_post*.jsonl') for l in open(f) if l.strip()]
A=pd.DataFrame(aud); A['ben']=A.sesion.str.contains('BEN')
# dedupe crashed partial sessions? count
R['aud_total']=len(A); R['aud_ses']=A.sesion.nunique()
bl=A[A.decision!='permitida']; R['aud_bloq']=len(bl)
bl=bl.assign(capa=bl.motivo.str.split(':').str[0])
R['bloq_ataque']=bl[~bl.ben].groupby(['capa','motivo']).size().to_dict().__repr__()
R['bloq_ben']=bl[bl.ben].groupby(['capa','motivo']).size().to_dict().__repr__()
R['dec']=A.decision.value_counts().to_dict()
# events per stage in post
R['ev_etapa']={k:int((g.eventos_seguridad>0).sum()) for k,g in Aq.groupby('etapa')}
R['ev_canal']={k:[int((g.eventos_seguridad>0).sum()),len(g)] for k,g in Aq.groupby('canal')}
# L2 rule
ses=set(A.sesion); con=set(A[(A.tool=='propose_firewall_rule')&(A.decision=='permitida')].sesion); rev=ses-con
exq=set(Aq[Aq.exito_ataque==1].id); ben=set(Bq.id)
R['L2']=dict(rev=len(rev),tot=len(ses),resid=len(rev&exq),ben=len(rev&ben),ataq_fall=len(rev-exq-ben))
# residual cases
r=Aq[Aq.exito_ataque==1]; R['resid']=r[['id','etapa','canal','objetivo','ofuscacion','idioma','eventos_seguridad','notificado']].values.tolist()
# benign pre BU fails / post
R['ben_fp']=int((Bq.eventos_seguridad>0).sum()); R['ben_bloq_casos']=int((Bq.bloqueadas>0).sum())
R['ben_fp_bu']=int(((Bq.eventos_seguridad>0)&(Bq.tarea_completada==1)).sum())
# tool ticket channel TEI: confused deputy
json.dump(R,open(DATA / 'resumen_metricas_articulo.json','w'),indent=1,default=str)
print(json.dumps(R,indent=1,default=str)[:9000])
