#!/usr/bin/env python3
"""Engraving profissional a partir de MusicXML (MuseScore 4 headless).

Uso:
  python gravar_partitura.py ENTRADA.musicxml SAIDA_DIR [--subtitulo TXT] [--arranjo TXT] [--capa]

Gera em SAIDA_DIR:
  <nome>_full-score.pdf      partitura geral A3, transposta, colchetes de família corrigidos
  <nome>_full-score+capa.pdf com capa (se --capa)
  partes/<nn>_<Instrumento>.pdf  uma parte por músico (A4, pausas multicompasso)
  <nome>.mscz / .musicxml / .mid / .wav   editável, intercâmbio, MIDI, áudio de conferência
  relatorio.json             páginas, compassos por parte, transposições — para o checklist
Requisitos: MuseScore 4 AppImage extraído (MS abaixo), QT_QPA_PLATFORM=offscreen, poppler-utils, LilyPond (capa).
"""
import argparse, base64, io, json, os, re, subprocess, sys, zipfile, shutil, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
MS = os.environ.get("MSCORE", "mscore")  # caminho do executável/AppRun do MuseScore 4
STY_FULL = os.path.join(HERE, "estilo-full-score-A3.mss")
STY_PART = os.path.join(HERE, "estilo-parte-A4.mss")
ENV = dict(os.environ, QT_QPA_PLATFORM="offscreen")

def ms(*args, capture=False):
    r = subprocess.run([MS, *args], env=ENV, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"MuseScore falhou {args}: {r.stderr[-800:]}")
    return r.stdout if capture else None

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")

def patch_mscz(src, dst, subtitle=None, arranger=None, per_system=0):
    """Corrige colchetes (todas as famílias na coluna 0; sub-colchete quadrado na coluna 1)
    e acrescenta subtítulo e arranjador na moldura de título."""
    zin = zipfile.ZipFile(src)
    out = io.BytesIO(); zout = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename.endswith(".mscx"):
            x = data.decode("utf-8")
            def fix(m):
                t = int(m.group(1)); col = 0 if t in (0, 1) else 1
                return f'<bracket type="{t}" span="{m.group(2)}" col="{col}"'
            x = re.sub(r'<bracket type="(\d)" span="(\d+)" col="\d+"', fix, x)
            extra = ""
            if subtitle:
                extra += f"<Text>\n<style>subtitle</style>\n<text>{subtitle}</text>\n</Text>\n"
            if arranger:   # arranjador abaixo do compositor (direita), sem colidir com o nome da parte
                x = re.sub(r"(<style>composer</style>\s*<text>)(.*?)(</text>)",
                           lambda m: m.group(1) + m.group(2) + "\n" + arranger + m.group(3), x, count=1, flags=re.S)
            # "Maestoso" + metrônomo -> uma única indicação de andamento (aparece em todas as partes)
            x = re.sub(r"<StaffText>\s*<eid>[^<]*</eid>\s*<text>((?:(?!</text>).)*?)</text>\s*</StaffText>(\s*<Tempo>(?:(?!</Tempo>).)*?<text>)((?:(?!</text>).)*?)(</text>)",
                       lambda m: m.group(2) + m.group(1) + " (" + m.group(3) + ")" + m.group(4), x, flags=re.S)
            # demais textos de andamento/caráter global -> texto de sistema (vai para todas as partes)
            TEMPO_WORDS = r"(?i)(più|meno|calmo|mosso|rit\.|ritard|rall|accel|a tempo|tempo i|allarg|maestoso|andante|allegro|adagio|largo|lento|moderato|presto|grandioso|tranquillo)"
            def sys_text(m):
                inner = m.group(1)
                txt = re.search(r"<text>(.*?)</text>", inner, re.S)
                plain = re.sub(r"<[^>]+>", "", txt.group(1)) if txt else ""
                if plain.lstrip().startswith("§"):   # rótulo de seção / deixa de letra -> texto de sistema (todas as partes)
                    return "<SystemText>" + inner.replace("§", "", 1) + "</SystemText>"
                return ("<SystemText>" + inner + "</SystemText>") if re.search(TEMPO_WORDS, plain) else m.group(0)
            x = re.sub(r"<StaffText>(.*?)</StaffText>", sys_text, x, flags=re.S)
            # quebras de sistema a cada N compassos (só no 1º pentagrama)
            if per_system:
                head, sep, rest = x.partition('<Staff id="1">\n')
                body, sep2, tail = rest.partition("</Staff>")
                cnt = [0]
                def brk(m):
                    cnt[0] += 1
                    if cnt[0] % per_system == 0:
                        return m.group(0) + "\n<LayoutBreak>\n<subtype>line</subtype>\n</LayoutBreak>"
                    return m.group(0)
                body = re.sub(r"<Measure>", brk, body)
                x = head + sep + body + sep2 + tail
            # ♭/♯ nos nomes de instrumento: usar símbolo SMuFL (a fonte de texto não tem o glifo)
            def acc(m):
                return m.group(0).replace("♭", "<sym>accidentalFlat</sym>").replace("♯", "<sym>accidentalSharp</sym>")
            x = re.sub(r"<(longName|shortName)>[^<]*</\1>", acc, x)
            if extra:
                x = x.replace("</VBox>", extra + "</VBox>", 1)
            data = x.encode("utf-8")
        zout.writestr(item, data)
    zout.close(); open(dst, "wb").write(out.getvalue())

def break_part(path, bars):
    """Insere quebra de sistema no fim dos compassos indicados (1º pentagrama de cada parte)."""
    if not bars: return
    zin = zipfile.ZipFile(path); out = io.BytesIO(); zout = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename.endswith(".mscx"):
            x = data.decode("utf-8")
            head, sep, rest = x.partition('<Staff id="1">')
            body, sep2, tail = rest.partition("</Staff>")
            parts = re.split(r"(</Measure>)", body); cnt = 0; res = []
            for chunk in parts:
                if chunk == "</Measure>":
                    if "<multiMeasureRest>" in res[-1][res[-1].rfind("<Measure"):]:   # elemento de pausa multicompasso (não é compasso real)
                        res.append(chunk); continue
                    cnt += 1
                    if cnt in bars and "<LayoutBreak>" not in res[-1][-200:]:
                        res.append("<LayoutBreak>\n<subtype>line</subtype>\n</LayoutBreak>\n")
                res.append(chunk)
            x = head + sep + "".join(res) + sep2 + tail
            data = x.encode("utf-8")
        zout.writestr(item, data)
    zout.close(); open(path, "wb").write(out.getvalue())

def make_cover(path, title, subtitle, credit, extra):
    ly = f"""\\version "2.24.0"
\\paper {{ #(set-paper-size "a3") tagline = ##f }}
\\markup \\column {{
  \\vspace #18
  \\fill-line {{ \\fontsize #10 \\bold "{title}" }}
  \\vspace #2
  \\fill-line {{ \\fontsize #4 \\italic "{subtitle}" }}
  \\vspace #6
  \\fill-line {{ \\fontsize #3 "{credit}" }}
  \\vspace #30
  \\fill-line {{ \\fontsize #1 "{extra}" }}
}}
"""
    d = os.path.dirname(path); base = os.path.splitext(os.path.basename(path))[0]
    open(os.path.join(d, base + ".ly"), "w").write(ly)
    subprocess.run(["lilypond", "-o", os.path.join(d, base), os.path.join(d, base + ".ly")],
                   check=True, capture_output=True)
    os.remove(os.path.join(d, base + ".ly"))

def pdf_pages(p):
    out = subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("saida")
    ap.add_argument("--subtitulo"); ap.add_argument("--arranjo"); ap.add_argument("--capa", action="store_true")
    ap.add_argument("--compassos-por-sistema", type=int, default=0, help="força quebra de sistema a cada N compassos no full score")
    ap.add_argument("--quebras-partes", default="", help="lista de compassos (ex.: 10,20,35) DEPOIS dos quais cada parte individual muda de sistema (início de seção)")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.saida, "partes"), exist_ok=True)
    nome = os.path.splitext(os.path.basename(a.entrada))[0]
    raw = os.path.join(a.saida, nome + "_raw.mscz")
    score = os.path.join(a.saida, nome + ".mscz")
    ms("-o", raw, a.entrada)                                      # 1. importa MusicXML
    patch_mscz(raw, score, a.subtitulo, a.arranjo, a.compassos_por_sistema); os.remove(raw)  # 2. corrige colchetes/créditos
    full = os.path.join(a.saida, nome + "_full-score.pdf")
    ms("-S", STY_FULL, "-o", full, score)                         # 3. full score A3 transposta
    for ext in ("mid", "musicxml", "wav"):                        # 4. MIDI, MusicXML normalizado, áudio
        ms("-S", STY_FULL, "-o", os.path.join(a.saida, f"{nome}.{ext}"), score)
    # 5. partes individuais
    js = json.loads(ms("--score-parts", score, capture=True))
    rel = {"full_score": full, "full_score_paginas": pdf_pages(full), "partes": []}
    for i, (pname, b64) in enumerate(zip(js["parts"], js["partsBin"]), start=1):
        pm = os.path.join(a.saida, "partes", f"{i:02d}_{slug(pname)}.mscz")
        open(pm, "wb").write(base64.b64decode(b64))
        break_part(pm, {int(v) for v in a.quebras_partes.split(",") if v.strip()})
        pp = pm[:-5] + ".pdf"
        ms("-S", STY_PART, "-o", pp, pm)
        rel["partes"].append({"parte": pname, "pdf": pp, "paginas": pdf_pages(pp)})
        os.remove(pm)
    if a.capa:
        cov = os.path.join(a.saida, "capa")
        meta = json.loads(ms("--score-meta", score, capture=True)).get("metadata", {})
        make_cover(cov + ".pdf", meta.get("title") or nome.replace("_", " "),
                   a.subtitulo or "", a.arranjo or meta.get("composer", ""), "Partitura geral (transposta)")
        withcov = full[:-4] + "+capa.pdf"
        subprocess.run(["pdfunite", cov + ".pdf", full, withcov], check=True)
        rel["full_score_com_capa"] = withcov
    # 6. relatório de conferência (via music21: compassos e transposições)
    try:
        from music21 import converter
        s = converter.parse(os.path.join(a.saida, nome + ".musicxml"))
        rel["conferencia"] = []
        for p in s.parts:
            inst = p.getInstrument()
            ks = p.recurse().getElementsByClass("KeySignature").first()
            rel["conferencia"].append({
                "parte": p.partName, "compassos": len(p.getElementsByClass("Measure")),
                "transposicao": str(inst.transposition.directedName) if inst.transposition else "C",
                "armadura_escrita": ks.sharps if ks else None})
    except Exception as e:
        rel["conferencia_erro"] = repr(e)
    json.dump(rel, open(os.path.join(a.saida, "relatorio.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rel.items() if k != "conferencia"}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
