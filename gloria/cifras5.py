import sys, os, html
sys.path.insert(0,'.')
from harmony import CH, CONF, parse_sym, tsym, NAMES
from melodia import semi
import importlib.util as _u
_sp=_u.spec_from_file_location('h1',os.path.join(os.path.dirname(os.path.abspath(__file__)),'harmony_v1.py')); H1=_u.module_from_spec(_sp); _sp.loader.exec_module(H1)
SEC=[(1,10,'Introdução (narração), rubato — piano com as figuras do áudio; trompa 1 com a linha melódica da narração (cc. 1–10)','Sol maior','0:00,5'),(11,18,'Introdução coral “Uma luz vai brilhar…”','Sol maior','0:23,7'),
(19,20,'Ponte instrumental (soli a 4 das trompas)','Sol maior','0:38,7'),
(21,28,'Estrofe 1 (solista) “Numa pequena cidade…”','Sol maior','0:42,6'),(29,35,'Entrada do coro “Nasceu! Nasceu! O Rei que veio nos salvar!” (anacruse no c. 29, 4º tempo)','Sol maior','0:58,0'),
(36,37,'Ponte de modulação (forte): Mi♭ maior → sobe ½ tom','Mi♭ maior (♭VI de Sol)','1:11,4'),
(38,45,'Interlúdio com narração + “Glória a Deus nas alturas” (pré-refrão)','Mi maior','1:15,1'),(46,53,'Refrão 1 “Glória! Glória! Jesus nasceu!”','Mi maior','1:30,7'),
(54,58,'Pergunta e resposta “Quem nasceu? Jesus!”','Mi maior','1:46,0'),(59,68,'Estrofe 2 (solista) “Uma estrela lá no céu…”','Mi maior','1:55,6'),(69,74,'Coro “O Rei nasceu!”','Mi maior','2:14,9'),
(75,83,'Interlúdio com narração: piano e cordas pp só onde o áudio soa, trompa 1 com a linha superior do teclado (pedal de Si com cores de Sol/Mi menor)','Mi maior (pedal de V)','2:26,4'),(84,92,'Ponte “Se existe medo…” (solista + respostas)','Mi maior','2:43,8'),
(93,100,'Pré-refrão “Ele é a luz!”','Mi maior','3:00,9'),(101,109,'Refrão final','Mi maior','3:16,3'),(110,125,'Coro “Jesus nasceu!” / “Ele nasceu” / “Para nos dar…”','Mi maior','3:33,5'),
(126,133,'Final “Jesus nasceu! O Rei dos reis”','Mi maior','4:04,1'),(134,141,'Final “Glória a Deus nas alturas!” (cai para p nos cc. 139–141)','Mi maior','4:19,3'),
(142,148,'Coda “Feliz Natal… Jesus nasceu…” (cc. 142–143 p; 145–147 forte; acorde final)','Mi maior','4:35,5')]
ROM={0:'I',2:'II',4:'III',5:'IV',7:'V',9:'VI',11:'VII',8:'♭VI',10:'♭VII',3:'♭III',6:'♯IV',1:'♭II'}
FL=lambda x:x.replace('b','♭').replace('#','♯')
def roman(sym,tonic):
    r,q,b=parse_sym(sym); iv=(r-tonic)%12; R=ROM[iv]
    if q.startswith('m') and not q.startswith('maj'): R=R.lower()+('7' if q=='m7' else '')
    elif q=='dim': R=R.lower()+'°7'
    else: R+= {'7':'7','sus4':'sus4','sus2':'sus2','':'','maj7':'maj7','7sus4':'7sus4'}.get(q,q)
    if R=='III': R='V/vi'
    if b!=r: R+=f" (baixo {FL((['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'] if tonic==3 else NAMES)[b])})"
    if R=='III7': R='V7/vi'
    if R=='II' or R=='II7': R='V/V' if R=='II' else 'V7/V'
    if R=='VI' or R=='VI7': R='V/ii'
    if R.startswith('♯iv°7') : R='vii°7/V'
    return R
rows=[]
for b in range(1,149):
    tonic=7 if b<=35 else (3 if b<=37 else 4)
    c=list(CH[b]); rom=[roman(x,tonic) for x in c]; old=list(H1.CH[b])
    if c[0]==c[1]: c=[c[0]]; rom=[rom[0]]
    if old[0]==old[1]: old=[old[0]]
    ch=' · '.join(FL(x) for x in c); od=' · '.join(FL(x) for x in old)
    rows.append((b,ch,' – '.join(rom),'' if od==ch else od,{'b':'baixa','m':'média'}.get(CONF.get(b),'alta')))
md=['# Glória a Deus nas Alturas — cifras e análise harmônica','','Cantata de Natal 2026 · Composição: Diego Pacífico · Arranjo: Pacífico Ensemble','',
'**Tonalidades (iguais às da gravação, sem transposição):** c. 1–35 em **Sol maior** (0:00–1:11); c. 36–37 **ponte em Mi♭ maior** (1:11,4–1:15,1; ♭VI de Sol, forte); '
'c. 38–148 em **Mi maior** (de 1:15,1 até o fim). A entrada em Mi é por **semitom ascendente** (Mi♭ → Mi), não por dominante: na primeira transcrição os cc. 36–37 estavam escritos como Si/Ré♯ (V de Mi), o que o croma não confirma (notas medidas: Mi♭, Si♭, Sol, Lá♭, Ré♭, Ré).','',
'Cifra por meio compasso (4/4), na altura real da gravação. Coluna “1ª transcrição” mostra a cifra anterior quando mudou. Confiança: alta / média / baixa.','',
'## Forma e tonalidades (com tempo real da gravação)','','| Compassos | Início | Seção | Tom |','|---|---|---|---|']+[f'| {a}–{b} | {t} | {n} | {k} |' for a,b,n,k,t in SEC]+['',
'## Progressões típicas','',
'- Coral de abertura (c. 11–18, Sol): I | I–V6 | iii | ii7–IV | I–vi | ii–V7 | I–Isus4.',
'- Estrofe 1 (c. 21–28, Sol): I–V | I | ii–I | vi–iii | ii–V | I | IV–iii | ii–vi.',
'- Ponte (c. 36–37, Mi♭): I – IV/I | I7 – Imaj7 → Mi maior (sobe ½ tom).',
'- Refrão (c. 46–53, 101–109, Mi): I–iii | IV–V | I–I6 | ii–V | I–iii | V7/vi–vi | IV–V …',
'- Pré-refrão (c. 93–100): IV | IV | iii | vi–V | ii–iii | IV–vii°/V | Vsus4 | Vsus4–V7.',
'- Final (c. 126–130): I | ♭VII–V7 | I | ♭VII–V7 | I–iii (o Ré maior é ♭VII “mixolídio”).',
'- Interlúdio (c. 75–83): pedal de Si (V) com Sol/Si (♭VI de Si) e Mi passageiros — **confiança baixa** (energia muito baixa, narração por cima). Revalidação com croma do stem instrumental: c. 77 (Si, 0,93), 79 (Mi, 0,95/0,90) e 81 (Si, 0,97/0,85) confirmados; nas metades de Sol/Si e Dó (c. 75–76, 78, 80 2ª metade, 82) o áudio aponta também Sol(maj7)/Mi menor com sétima — a cifra foi mantida e a orquestra usa só as notas comuns às duas leituras.',
'- c. 66, 2ª metade (Sol): o croma confirma Sol com cor de sétima maior (Fá♯) — cifra mantida; c. 66 t. 2–3 é um corte do instrumental na gravação (a orquestra pausa).',
'','## Cifra compasso a compasso','','| C. | Cifra | Função | 1ª transcrição (se mudou) | Conf. |','|---|---|---|---|---|']+[f'| {b} | {c} | {r} | {o} | {cf} |' for b,c,r,o,cf in rows]
open('cifras_e_analise.md','w').write('\n'.join(md))
# HTML -> PDF
import re
def md2html(lines):
    out=[];intable=False
    for l in lines:
        if l.startswith('|'):
            cells=[html.escape(x.strip()) for x in l.strip('|').split('|')]
            if set(''.join(cells))<=set('-'): continue
            if not intable: out.append('<table>'); intable=True; out.append('<tr>'+''.join(f'<th>{c}</th>' for c in cells)+'</tr>'); continue
            out.append('<tr>'+''.join(f'<td>{c}</td>' for c in cells)+'</tr>'); continue
        if intable: out.append('</table>'); intable=False
        t=html.escape(l); t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
        if l.startswith('# '): out.append(f'<h1>{t[2:]}</h1>')
        elif l.startswith('## '): out.append(f'<h2>{t[3:]}</h2>')
        elif l.startswith('- '): out.append(f'<li>{t[2:]}</li>')
        elif l: out.append(f'<p>{t}</p>')
    if intable: out.append('</table>')
    return '\n'.join(out)
H='<html><head><meta charset="utf-8"><style>body{font-family:serif;font-size:10pt;margin:1.5cm}table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:2px 5px;font-size:9pt}th{background:#eee}h1{font-size:16pt}h2{font-size:12pt;margin-top:14pt}</style></head><body>'+md2html(md)+'</body></html>'
open('cifras_e_analise.html','w').write(H)
