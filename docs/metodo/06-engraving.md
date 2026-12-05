# Engraving profissional — pipeline testado (MuseScore 4.7.7 headless)

Instalação: AppImage oficial `MuseScore-Studio-4.7.7.261109195-x86_64.AppImage` (GitHub releases) extraído em
o diretório do AppImage extraído (`--appimage-extract`) (sem FUSE). Rodar com `QT_QPA_PLATFORM=offscreen` (não precisa de xvfb).

Script: `engraving/gravar_partitura.py ENTRADA.musicxml SAIDA [--subtitulo] [--arranjo] [--capa] [--compassos-por-sistema N]`
1. MuseScore importa o MusicXML → .mscz
2. Correções automáticas no .mscx: colchetes de família na mesma coluna (o import do music21 empilhava em colunas 0..5);
   ♭/♯ dos nomes de instrumento como símbolo SMuFL (a fonte Edwin não tem o glifo); "Maestoso" + metrônomo fundidos numa
   indicação só; textos de andamento viram texto de SISTEMA (aparecem em todas as partes); subtítulo e arranjador; quebras de sistema.
3. Full score A3 transposta (`estilo-full-score-A3.mss`: espaço 1,5 mm, número em todo compasso).
4. MIDI, MusicXML normalizado, WAV de conferência.
5. Partes: `--score-parts` (JSON com .mscz de cada parte em base64) → PDF A4 cada (`estilo-parte-A4.mss`: pausas multicompasso).
6. Capa A3 em LilyPond + `pdfunite`.
7. `relatorio.json`: páginas, compassos por parte, transposição e armadura escrita.

Montagem com music21 (obrigatório): escrever em altura real e `part.atSoundingPitch = True`; senão o MusicXML sai com
`<transpose>` mas notas NÃO transpostas (erro pego no teste). Família = `layout.StaffGroup(symbol="bracket")`; violinos = "square".
Tímpanos/percussão sem armadura (`key.KeySignature(0)`). Fermata `type="upright"` (o padrão sai embaixo). Letra: "Gló-" "-ria" (hífens) e elisão "‿".

Ordem usada no teste (padrão de partitura coral-sinfônica): madeiras, metais, percussão, solista, coro SATB, cordas.
(Se o pedido listar "cordas, solistas, coro"; no padrão editorial o coro fica acima das cordas — confirmar a preferência de quem pediu.)

Teste: `teste-engraving/` — peça ORIGINAL de 12 compassos (Fá maior, 4/4, Maestoso ♩=72; 20 pautas: Fl, Ob, Cl Si♭, Fg, Tpa Fá, Tpt Si♭, Tbn, Tba, Timp, Prato, S solo, SATB, Vl I-II, Vla, Vc, Cb).
Verificado nas imagens: 12 compassos em todas as partes; Cl e Tpt escritos em Sol maior (som Fá), Tpa sem armadura (Dó), Cb 8ª acima;
clave de tenor com 8; viola em clave de Dó; letras hifenizadas; colchetes; numeração; PDF vetorial com fontes embutidas (Leland/Edwin).
Pendências cosméticas: fermata final do prato cai na pausa; número do compasso 12 encosta na fermata da flauta; letras do coro bem abaixo da pauta quando há dinâmica.
