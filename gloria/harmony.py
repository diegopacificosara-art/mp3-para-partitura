# Cifra curada por meio compasso (altura ORIGINAL do áudio), a partir de chords.py (croma CQT do stem no_vocals + baixo),
# corrigida à mão com coerência tonal. Formato: compasso -> "acorde1 acorde2" (um por meio compasso; um só = compasso inteiro)
RAW='''
1 G Am/G | 2 G Am/G | 3 G Am | 4 G Am | 5 G | 6 G Em | 7 B/E Em | 8 A A7 | 9 G Am | 10 Am D | 11 D |
12 G | 13 G D/F# | 14 Bm | 15 Am7 C | 16 G Em | 17 Am D7 | 18 G Gsus4 | 19 G/B D7 | 20 G |
21 G D | 22 G | 23 Am G | 24 Em Bm | 25 Am D | 26 G | 27 C Bm | 28 Am Em |
29 D | 30 Em Bm | 31 C Dsus4 | 32 Em Bm | 33 Am D7 | 34 G | 35 G |
36 Eb Ab/Eb | 37 Eb7 Ebmaj7 |
38 E | 39 B | 40 E | 41 F#m/A F#m | 42 E | 43 D#m D# | 44 C | 45 Bsus4 B |
46 E G#m | 47 A B | 48 E E/G# | 49 F#m B | 50 E G#m | 51 G#7 C#m | 52 A B | 53 B E |
54 E G#7 | 55 G#7 C#m | 56 A E | 57 F#m B | 58 E |
59 E | 60 A | 61 B | 62 G#7 | 63 C#m | 64 A | 65 G#m | 66 F#m G | 67 B | 68 E Esus4 |
69 E B/D# | 70 C#m | 71 B | 72 A | 73 B | 74 B |
75 B G/B | 76 G/B B | 77 B/F# B | 78 G/B G | 79 E | 80 E C | 81 B | 82 G/B G | 83 B Bsus4 |
84 B B7 | 85 E | 86 B/D# | 87 C#m C#m/B | 88 B | 89 E | 90 B/D# | 91 C#m | 92 B |
93 A | 94 A | 95 G#m | 96 C#m B | 97 F#m G#m | 98 A A#dim | 99 Bsus4 | 100 Bsus4 B7 |
101 E B7sus4 | 102 A B | 103 E B | 104 F#m B7 | 105 E B/D# | 106 G#7 C#m | 107 A B | 108 F#m7 | 109 Bsus4 B7 |
110 E | 111 B/D# | 112 C#m | 113 Bsus4 B | 114 E | 115 B/D# | 116 C#m | 117 B | 118 A | 119 B | 120 G#7 | 121 C#m |
122 F#m | 123 F#m A | 124 Bsus4 | 125 B7 | 126 E | 127 D B7 | 128 E | 129 D B7 | 130 E D#m | 131 C#m B | 132 A | 133 B7 |
134 E | 135 D#m | 136 C#m | 137 B | 138 A | 139 Bsus4 B | 140 E | 141 F#m7 B7 | 142 E | 143 F#m7 B | 144 B | 145 E | 146 Esus2 | 147 E | 148 E
'''
# Confiança da cifra: 'b' = baixa, 'm' = média; demais = alta
CONF={7:'m',9:'m',15:'m',40:'m',54:'m',101:'m',103:'m',127:'m',129:'m',130:'m',135:'m',141:'m',66:'b',36:'m',37:'m',43:'m',44:'m',8:'m',53:'m',62:'m',66:'m',98:'m',108:'m',124:'m',127:'m',129:'m',146:'m',
      **{b:'b' for b in range(75,84)}}
NAMES=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
FLAT={'Bb':10,'Eb':3,'Ab':8,'Db':1}
QUAL={'':[0,4,7],'m':[0,3,7],'7':[0,4,7,10],'m7':[0,3,7,10],'dim':[0,3,6,9],'sus4':[0,5,7],'sus2':[0,2,7],'maj7':[0,4,7,11],'7sus4':[0,5,7,10]}
def parse_sym(s):
    s,_,bass=s.partition('/')
    r=s[:2] if len(s)>1 and s[1] in '#b' else s[:1]
    q=s[len(r):]
    rp=NAMES.index(r) if r in NAMES else FLAT[r]
    bp=(NAMES.index(bass) if bass in NAMES else FLAT[bass]) if bass else rp
    return rp,q,bp
def chart():
    d={}
    for item in RAW.replace('\n',' ').split('|'):
        it=item.split()
        if not it: continue
        b=int(it[0]); syms=it[1:]
        if len(syms)==1: syms=syms*2
        d[b]=syms
    return d
CH=chart()
def tsym(sym,semi):
    if semi==0: return sym
    rp,q,bp=parse_sym(sym)
    rp=(rp+semi)%12; bp=(bp+semi)%12
    s=NAMES[rp]+q
    if bp!=rp: s+='/'+NAMES[bp]
    return s
