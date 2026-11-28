# Gera as imagens do site a partir das extraidas do PDF (raw/). Saida: site/img/<nome>-<hash>.webp + img_map.json
import json, hashlib, glob, sys
from pathlib import Path
from PIL import Image
base = Path(__file__).resolve().parent.parent
raw, out = base/'raw', base/'site'/'img'
out.mkdir(parents=True, exist_ok=True)
for f in list(out.glob('*.webp')) + list(out.glob('*.jpg')): f.unlink()
def src(n): return Image.open(glob.glob(str(raw/f'img-{n}.*'))[0]).convert('RGB')
jobs = {}
TARJA = {'039':(170,395,560,455),'040':(170,362,560,442),'041':(170,370,520,435)}
# antes/depois: colagens de print (barra preta em cima/embaixo), metade de cima = antes
for i, n in enumerate(['028','029','030'], 1):
    im = src(n).crop((0,103,532,1049)); h = im.height//2
    jobs[f'caso{i}-antes'] = im.crop((0,0,532,h)); jobs[f'caso{i}-depois'] = im.crop((0,h,532,im.height))
from PIL import ImageDraw
def tarja(im, box):
    # cobre os olhos (no PDF a tarja era um objeto separado e nao vem na imagem extraida)
    ImageDraw.Draw(im).rectangle(box, fill=(0,0,0)); return im
def foto(nome, box, olhos, lado=640):
    # recorta, redimensiona e cobre os olhos (olhos em fração do recorte: x0, y0, x1, y1)
    im = Image.open(raw/nome).convert('RGB').crop(box)
    im = im.resize((lado, round(lado*im.height/im.width)), Image.LANCZOS)
    w, h = im.size
    ImageDraw.Draw(im).rectangle((int(olhos[0]*w), int(olhos[1]*h), int(olhos[2]*w), int(olhos[3]*h)), fill=(0,0,0))
    return im
# antes e depois do caso 3: mesmo enquadramento (olhos a 40% e mesma escala de rosto)
jobs['caso4-antes'] = foto('caso5-antes.jpg', (40,280,800,1040), (.19,.355,.80,.455))
jobs['caso4-depois'] = foto('caso5-depois.jpg', (189,468,1553,1832), (.19,.355,.80,.455))
jobs['paciente-5'] = foto('sorriso-1.jpg', (0,250,720,1150), (.15,.29,.86,.37)); jobs['paciente-6'] = foto('sorriso-2.jpg', (170,470,570,970), (.24,.32,.74,.405))
jobs['vinicius-lab'] = Image.open(raw/'vinicius-lab2.jpg').convert('RGB').crop((40, 110, 1186, 1890))  # ele + maçarico + chama, sem teto e sem bancada sobrando  # foto nova no laboratório (já desespelhada)
jobs['vinicius'] = src('001')
pick = {'hero':'084','protocolo':'063','total':'085','ppr':'129','placa':'140',
 'g1':'061','g2':'073','g3':'193','g4':'195','g5':'302','g6':'182','g7':'279','g8':'301','g9':'074','g10':'162','g11':'173','g12':'083'}
for k,n in pick.items(): jobs[k] = src(n)
jobs['retrato'] = Image.open(raw/'retrato-recorte.png').convert('RGBA')
for k,f,h in [('logo-dr','logo-dr-escuro.png',96),('logo-maestria','logo-maestria.png',120)]:
    im = Image.open(raw/f).convert('RGBA'); jobs[k] = im.resize((round(im.width*h/im.height), h), Image.LANCZOS)
jobs['lentes'] = Image.open(raw/'capa-lentes.jpg').convert('RGB')  # capa do card de lentes
jobs['protese-capa'] = Image.open(raw/'capa-protese.jpg').convert('RGB').crop((85, 242, 1045, 1058))  # capa do card de próteses
jobs['clareamento'] = Image.open(raw/'capa-clareamento.png').convert('RGB').crop((250, 190, 1230, 1023))  # capa do card de clareamento
# galeria "Feito sob medida": fotos do laboratório recortadas em quadrado, centradas na peça
LAB = {1:(100,480,780,1160),2:(50,650,810,1410),3:(115,440,815,1140),4:(130,320,890,1080),5:(80,420,800,1140),
       6:(240,35,1000,795),7:(120,320,1080,1280),8:(650,170,1950,1470),9:(20,440,720,1140)}
for i, box in LAB.items():
    jobs[f'lab{i}'] = Image.open(raw/'lab'/f'lab{i}.jpg').convert('RGB').crop(box)
jobs['fachada'] = Image.open(raw/'fachada.jpg').convert('RGB').crop((450, 340, 2350, 2240))  # placa do consultório
jobs['consultorio'] = Image.open(raw/'consultorio.jpg').convert('RGB').crop((0, 541, 1449, 2357))  # sala de atendimento, 4:5
jobs['retrato-m'] = jobs['retrato'].resize((520, round(jobs['retrato'].height*520/jobs['retrato'].width)), Image.LANCZOS)
og = raw/'og.png'
m = {}
for k, im in jobs.items():
    if k == 'retrato': im = im.resize((780, 1040), Image.LANCZOS)
    elif im.width > 640 and not k.startswith(('logo', 'retrato')):  # nenhuma foto aparece maior que ~400px na página
        im = im.resize((640, round(im.height*640/im.width)), Image.LANCZOS)
    tmp = out/'_tmp.webp'; im.save(tmp, 'WEBP', quality=78, method=6)
    h = hashlib.md5(tmp.read_bytes()).hexdigest()[:8]
    name = f'{k}-{h}.webp'; tmp.rename(out/name)
    m[k] = {'file': f'img/{name}', 'w': im.width, 'h': im.height}
if og.exists():  # imagem de compartilhamento (WhatsApp/Facebook) em JPG
    im = Image.open(og).convert('RGB'); tmp = out/'_og.jpg'; im.save(tmp, 'JPEG', quality=86, optimize=True, progressive=True)
    h = hashlib.md5(tmp.read_bytes()).hexdigest()[:8]; tmp.rename(out/f'og-{h}.jpg')
    m['og'] = {'file': f'img/og-{h}.jpg', 'w': im.width, 'h': im.height}
(base/'img_map.json').write_text(json.dumps(m, indent=1))
print(len(m), 'imagens', sum((out/v['file'][4:]).stat().st_size for v in m.values())//1024, 'KB')
