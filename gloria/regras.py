# regras de compatibilidade harmônica (sem efeitos colaterais)
from build_score import chord_at, QUAL
def scale_at(q):
    b=int(q//4)+1
    t=7 if b<=35 else (3 if b<=37 else 4)
    return [(t+i)%12 for i in (0,2,4,5,7,9,11)]
def chord_tones(q):
    r,qq,bp=chord_at(q); return {(r+i)%12 for i in QUAL[qq]}|{bp}
def cscale(q):
    r,qq,bp=chord_at(q); ct=chord_tones(q); sc=set(scale_at(q)); nd=ct-sc
    out={p for p in sc if not any((p-x)%12 in (1,11) for x in nd)}
    if qq in ('sus4','7sus4'): out.discard((r+4)%12)
    if qq in ('sus2',): out.discard((r+3)%12); out.discard((r+4)%12)
    return out|ct
