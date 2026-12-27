#!/usr/bin/env python3
"""Gera a amostra em um ou mais modelos: PDF em cor (CMYK) e em preto e branco.

Uso: python3 gerar.py --icc perfil-cmyk.icc [--cor "#0B6E4F"] [modelo ...]
Requer: npm install; Ghostscript; pip install pikepdf lxml pyphen segno
"""
import argparse, colorsys, datetime, os, re, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pikepdf, pyphen, segno
from lxml import html
from pikepdf import Array, Dictionary, Name, Operator, String

AQUI = Path(__file__).resolve().parent
MODELOS = ['essencial', 'impacto', 'classico', 'pratico']
FONTES = {'Montserrat': ('montserrat', [500, 600, 700, 800, 900], ['normal']),
          'Source Serif 4': ('source-serif-4', [400, 700], ['normal', 'italic']),
          'Source Sans 3': ('source-sans-3', [400, 600, 700], ['normal', 'italic']),
          'EB Garamond': ('eb-garamond', [400, 500, 700], ['normal', 'italic'])}
PALETA_PADRAO = {'principal': '#373B83', 'secundaria': '#F5007E', 'viva': '#FFD000', 'claro': '#EEF0F7', 'claro-viva': '#FFF3BF'}
HIFEN = pyphen.Pyphen(lang='pt_BR', left=2, right=3)


def luminancia(cor):
    canais = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in canais)
    return .2126 * r + .7152 * g + .0722 * b


def contraste(a, b):
    x, y = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (x + .05) / (y + .05)


def ajustar(cor, fundo, minimo, passo):
    """Escurece (passo < 0) ou clareia (passo > 0) até o contraste mínimo, sem mudar o matiz."""
    h, l, s = colorsys.rgb_to_hls(*(int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    while contraste(cor, fundo) < minimo and (l > 0 if passo < 0 else l < 1):
        l = min(1, max(0, l + passo))
        cor = '#' + ''.join(f'{round(c * 255):02X}' for c in colorsys.hls_to_rgb(h, l, s))
    return cor


def clarear(cor, parte):
    return '#' + ''.join(f'{round(int(cor[i:i + 2], 16) * parte + 255 * (1 - parte)):02X}' for i in (1, 3, 5))


def criar_paleta(cor=None):
    """Da cor do livro saem tons legíveis: branco sobre principal e secundária, preto sobre viva."""
    if not cor: return dict(PALETA_PADRAO)
    if not re.fullmatch(r'#[0-9A-Fa-f]{6}', cor): raise ValueError('use a cor no formato #RRGGBB')
    cor = cor.upper()
    principal = ajustar(cor, '#FFFFFF', 7, -.01)
    viva = ajustar(ajustar(cor, '#000000', 9, .01), principal, 4.5, .01)
    return {'principal': principal, 'secundaria': ajustar(cor, '#FFFFFF', 4.5, -.01), 'viva': viva,
            'claro': clarear(cor, .09), 'claro-viva': clarear(viva, .3)}


def css_fontes():
    return '\n'.join(
        f'@font-face{{font-family:"{f}";font-weight:{p};font-style:{e};src:url(fontes/{pasta}-latin-{p}-{e}.woff2)}}'
        for f, (pasta, pesos, estilos) in FONTES.items() for p in pesos for e in estilos)


def copiar_recursos(saida):
    # O Vivliostyle só enxerga arquivos dentro da pasta de trabalho.
    (saida / 'fontes').mkdir(exist_ok=True)
    (saida / 'fontes.css').write_text(css_fontes())
    for pasta, pesos, estilos in FONTES.values():
        for p in pesos:
            for e in estilos: shutil.copy(AQUI / f'node_modules/@fontsource/{pasta}/files/{pasta}-latin-{p}-{e}.woff2', saida / 'fontes')


def conferir_fontes(pdf):
    """Fonte substituta no PDF indica que o modelo não carregou."""
    with pikepdf.open(pdf) as p:
        nomes = {str(o.FontName).split('+')[-1] for o in p.objects if isinstance(o, Dictionary) and o.get('/Type') == '/FontDescriptor'}
    aceitas = tuple(f.replace(' ', '') for f in FONTES)
    estranhas = [n for n in nomes if not n.lstrip('/').replace(' ', '').startswith(aceitas)]
    if not nomes or estranhas: raise RuntimeError(f'{pdf.name}: fontes inesperadas {estranhas or "(nenhuma)"}')


def preparar(modelo, saida, paleta):
    doc = html.parse(str(AQUI / 'amostra.html')).getroot()
    titulo = doc.findtext('.//title').replace('\\', '\\\\').replace('"', '\\"')
    valores = {**paleta, 'titulo': titulo}
    # aba.svg só é usada pelo modelo Prático; cada modelo grava os próprios arquivos.
    for arq in ('base.css', f'{modelo}.css') + (('aba.svg',) if modelo == 'pratico' else ()):
        texto = re.sub(r'\{\{([\w-]+)\}\}', lambda m: valores[m[1]], (AQUI / 'modelos' / arq).read_text(encoding='utf-8'))
        (saida / (f'{modelo}-base.css' if arq == 'base.css' else arq)).write_text(texto, encoding='utf-8')
    # A última palavra do parágrafo fica inteira; aberturas, citações e listas não são hifenizadas.
    hifenizar = lambda t: re.sub(r'[A-Za-zÀ-ú]{6,}(?=[^.!?]*\s)', lambda m: HIFEN.inserted(m[0], '\u00ad'), t)
    for p in doc.xpath('//main/p'):
        for e in p.iter():
            if e.text: e.text = hifenizar(e.text)
            if e is not p and e.tail: e.tail = hifenizar(e.tail)
    for t in doc.xpath('//table[count(tbody/tr) <= 6]'): t.set('class', 'curta')
    for n, q in enumerate(doc.xpath('//div[@data-url]')):
        nome = f'qr-{modelo}-{n}.svg'
        segno.make(q.get('data-url'), error='m').save(str(saida / nome), border=0, xmldecl=False, omitsize=True)
        q.insert(0, html.fragment_fromstring(f'<img alt="QR code" src="{nome}">'))
    for arq in ('fontes.css', f'{modelo}-base.css', f'{modelo}.css'):
        doc.head.append(html.fragment_fromstring(f'<link rel="stylesheet" href="{arq}">'))
    destino = saida / f'{modelo}.html'
    destino.write_text('<!doctype html>\n' + html.tostring(doc, encoding='unicode'), encoding='utf-8')
    return destino


def neutros_para_preto(origem, destino):
    """Cinzas e pretos RGB viram só tinta preta, em vez de mistura de quatro tintas."""
    with pikepdf.open(origem) as pdf:
        def trocar(conteudo):
            saida = []
            for args, op in pikepdf.parse_content_stream(conteudo):
                if str(op) in ('rg', 'RG'):
                    v = [float(a) for a in args]
                    if max(v) - min(v) < .004: args, op = [args[0]], Operator('g' if str(op) == 'rg' else 'G')
                saida.append((args, op))
            return pikepdf.unparse_content_stream(saida)
        for pagina in pdf.pages: pagina.Contents = pdf.make_stream(trocar(pagina))
        for o in pdf.objects:
            if isinstance(o, pikepdf.Stream) and o.get('/Subtype') == '/Form': o.write(trocar(o))
        pdf.save(destino)


def converter(origem, destino, icc, cor):
    args = ['gs', '-q', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.3', f'--permit-file-read={icc}',
            '-dAutoFilterColorImages=false', '-dColorImageFilter=/FlateEncode', '-dAutoFilterGrayImages=false', '-dGrayImageFilter=/FlateEncode',
            '-dDownsampleColorImages=false', '-dDownsampleGrayImages=false', f'-sOutputFile={destino}']
    args += ['-sColorConversionStrategy=CMYK', '-sProcessColorModel=DeviceCMYK', f'-sOutputICCProfile={icc}'] if cor else ['-sColorConversionStrategy=Gray', '-sProcessColorModel=DeviceGray']
    subprocess.run(args + [str(origem)], check=True)


def marcar_x1a(arquivo, referencia, destino, icc, titulo, condicao):
    """Grava os metadados X-1a. Não substitui o Preflight."""
    with pikepdf.open(arquivo) as p, pikepdf.open(referencia) as r:
        for k in list(p.docinfo.keys()): del p.docinfo[k]
        agora = String(datetime.datetime.now(datetime.timezone.utc).strftime('D:%Y%m%d%H%M%SZ'))
        for k, v in {'GTS_PDFXVersion': String('PDF/X-1:2001'), 'GTS_PDFXConformance': String('PDF/X-1a:2001'), 'Trapped': Name('/False'),
                     'Title': String(titulo), 'Creator': String('Editora NPE'), 'Producer': String('Vivliostyle e Ghostscript'), 'CreationDate': agora, 'ModDate': agora}.items():
            p.docinfo['/' + k] = v
        perfil = p.make_stream(Path(icc).read_bytes(), N=4)
        p.Root.OutputIntents = Array([p.make_indirect(Dictionary(Type=Name.OutputIntent, S=Name.GTS_PDFX, OutputConditionIdentifier=String(condicao),
                                      RegistryName=String('http://www.color.org'), Info=String(condicao), DestOutputProfile=perfil))])
        for k in ('/Metadata', '/Outlines', '/StructTreeRoot', '/MarkInfo', '/Names'):
            if k in p.Root: del p.Root[k]
        for pag, ref in zip(p.pages, r.pages, strict=True):
            base = float(ref.MediaBox[1])
            for caixa in ('/BleedBox', '/TrimBox'):
                x0, y0, x1, y1 = (float(v) for v in ref[Name(caixa)])
                pag[Name(caixa)] = Array([round(v, 3) for v in (x0, y0 - base, x1, y1 - base)])
            for k in ('/Annots', '/Group', '/ArtBox', '/CropBox'):
                if k in pag: del pag[k]
        p.save(destino, force_version='1.3', object_stream_mode=pikepdf.ObjectStreamMode.disable)


def gerar(modelo, saida, icc, condicao, navegador, paleta):
    pagina = preparar(modelo, saida, paleta)
    rgb, neutro = saida / f'{modelo}-rgb.pdf', saida / f'{modelo}-neutro.pdf'
    comando = [str(AQUI / 'node_modules/.bin/vivliostyle'), 'build', pagina.name, '-o', rgb.name, '--bleed', '5mm', '--crop-marks', '--crop-offset', '10mm']
    if navegador: comando += ['--executable-browser', navegador]
    r = subprocess.run(comando, cwd=saida, capture_output=True, text=True)
    if r.returncode or not rgb.exists(): raise RuntimeError(r.stdout + r.stderr)
    conferir_fontes(rgb)
    neutros_para_preto(rgb, neutro)
    for sufixo, cor in (('cor', True), ('pb', False)):
        tmp = saida / f'{modelo}-{sufixo}-tmp.pdf'
        converter(neutro, tmp, icc, cor)
        marcar_x1a(tmp, rgb, saida / f'{modelo}-{sufixo}.pdf', icc, f'Modelo {modelo}', condicao)
        tmp.unlink()
    neutro.unlink()
    return modelo


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('modelos', nargs='*'); a.add_argument('--icc', required=True); a.add_argument('--cor', help='cor de destaque do livro, #RRGGBB'); a.add_argument('--saida', default=str(AQUI / 'saida')); a.add_argument('--condicao', default='FOGRA39')
    a.add_argument('--navegador', default='/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None)
    o = a.parse_args(); escolhidos = o.modelos or MODELOS
    if set(escolhidos) - set(MODELOS): a.error('modelos disponíveis: ' + ', '.join(MODELOS))
    if not shutil.which('gs'): a.error('Ghostscript não encontrado')
    try: paleta = criar_paleta(o.cor)
    except ValueError as e: a.error(str(e))
    if o.cor: print('tons:', ', '.join(f'{k} {v}' for k, v in paleta.items()))
    saida = Path(o.saida).resolve(); saida.mkdir(parents=True, exist_ok=True); copiar_recursos(saida)
    with ThreadPoolExecutor(2) as ex:
        for m in ex.map(lambda m: gerar(m, saida, str(Path(o.icc).resolve()), o.condicao, o.navegador, paleta), escolhidos): print('pronto:', m)
