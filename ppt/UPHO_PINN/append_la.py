"""Append the data overlay using the original slide 6 layout and native DrawingML."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
import csv
from lxml import etree as ET

ROOT = Path(__file__).resolve().parent
EX = ROOT.parents[1]/'examples'
PPT = ROOT/'UPHO_PINN_Presentation.pptx'


def append():
    with ZipFile(PPT) as z:
        parts = {k:z.read(k) for k in z.namelist()}
    def xml(name):
        return ET.fromstring(parts[name])
    def save(name, node):
        parts[name] = ET.tostring(node,encoding='UTF-8',xml_declaration=True,standalone=True)
    _, md, comparison = (ROOT.parent/'UPHO_PINN_10min_draft.md').read_text(encoding='utf8').split('## 附錄　')
    comparison = comparison.split('# Reference',1)[0]
    lines = [v for v in md.splitlines() if v.strip() and v != '---' and not v.startswith('!')]
    assert len(lines)==12
    doc = xml('ppt/slides/slide6.xml')
    ns = doc.nsmap
    tree = doc.find('.//p:spTree',ns)
    templates = list(tree)
    def label(obj, value):
        runs = obj.findall('.//a:t',ns)
        runs[0].text = value
        for r in runs[1:]:
            r.text = ''
    label(tree[3],lines[0])
    label(tree[6],'09 / 11')
    for item in templates[7:]:
        tree.remove(item)

    def place(template, name, x,y,w,h, value=None, size=1800):
        obj = deepcopy(templates[template])
        info = obj.find('.//p:cNvPr',ns)
        info.set('id',str(len(tree)+10))
        info.set('name',name)
        off,ext = obj.find('.//a:xfrm',ns)
        off.attrib.update(dict(x=str(round(x*9525)),y=str(round(y*9525))))
        ext.attrib.update(dict(cx=str(round(w*9525)),cy=str(round(h*9525))))
        if value:
            label(obj,value)
            for r in obj.findall('.//a:rPr',ns):
                r.set('sz',str(size))
        tree.append(obj)
        return obj

    place(8,'Panel heading',52,110,600,41,lines[1])
    place(8,'Panel heading',662,110,565,41,lines[2])
    place(7,'UPHO',52,161,560,560/1.44)
    right = place(7,'PINN',662,161,560,392)
    right.find('.//a:blip',ns).set('{'+ns['r']+'}embed','rId3')
    place(14,'Legend',52,569,1180,43,lines[3],1700)
    place(14,'Training',52,617,1180,43,lines[4],1700)

    # Intentional data overlay. Tick coordinates in the 518.4 x 360 SVG viewBox.
    rows = list(csv.DictReader((EX/'04.L12_Cu3Au_PINN/comparison.csv').open()))
    def point(r,key):
        return (52+560*(38.742428+122.234792*float(r['s']))/518.4,
                161+560*(255.661035-21.4540795*float(r[key]))/518.4)
    pts = [point(r,'phonopy_THz') for r in rows]
    x0,y0 = pts[0][0],pts[-1][1]
    line = place(2,'LA Mode 3',x0,y0,pts[-1][0]-x0,pts[0][1]-y0)
    def node(parent,tag,**attrs):
        return ET.SubElement(parent,'{'+ns['a']+'}'+tag,**attrs)
    def geometry(shape):
        props = shape.find('p:spPr',ns)
        for child in list(props)[1:]:
            props.remove(child)
        return props
    props = geometry(line)
    geo = node(props,'custGeom')
    for tag in ('avLst','gdLst','ahLst','cxnLst'):
        node(geo,tag)
    node(geo,'rect',l='l',t='t',r='r',b='b')
    path = node(node(geo,'pathLst'),'path',w='100000',h='100000',fill='none')
    for i,(x,y) in enumerate(pts):
        node(node(path,'lnTo' if i else 'moveTo'),'pt',
             x=str(round(100000*(x-x0)/(pts[-1][0]-x0))),
             y=str(round(100000*(y-y0)/(pts[0][1]-y0))))
    node(props,'noFill')
    node(node(node(props,'ln',w='61000'),'solidFill'),'srgbClr',val='28F4FF')
    for r in rows:
        if r['train']=='0':
            x,y = point(r,'pinn_THz')
            props = geometry(place(2,'PINN s='+r['s'],x-1.9,y-1.9,3.8,3.8))
            node(node(props,'prstGeom',prst='ellipse'),'avLst')
            node(node(props,'solidFill'),'srgbClr',val='E65716')
            node(node(node(props,'ln',w='5800'),'solidFill'),'srgbClr',val='FFFFFF')
    save('ppt/slides/slide10.xml',doc)
    assert parts['ppt/media/image6.png']==(EX/'00.L12_Cu3Au/png/sf_gamma.png').read_bytes()
    parts['ppt/media/comparison.png']=(EX/'04.L12_Cu3Au_PINN/comparison.png').read_bytes()
    parts['ppt/slides/_rels/slide10.xml.rels']=parts['ppt/slides/_rels/slide5.xml.rels'].replace(b'image7.png',b'comparison.png').replace(b'notesSlide5',b'notesSlide10')
    def add_notes(number, paragraphs):
        notes = xml('ppt/notesSlides/notesSlide6.xml')
        body = notes.find(".//p:ph[@type='body']/../../../p:txBody",ns)
        for p in body.findall('a:p',ns):
            body.remove(p)
        for line in paragraphs:
            heading = line.startswith('**')
            if line=='**資料來源**':
                node(body,'p')
                node(body,'p')
            p = node(body,'p')
            if not heading:
                node(node(p,'pPr'),'buChar',char='•')
            run = node(p,'r')
            node(run,'rPr',b=str(int(heading)))
            node(run,'t').text = line.strip('*')
        save(f'ppt/notesSlides/notesSlide{number}.xml',notes)
        parts[f'ppt/notesSlides/_rels/notesSlide{number}.xml.rels']=parts['ppt/notesSlides/_rels/notesSlide6.xml.rels'].replace(b'slide6.xml',f'slide{number}.xml'.encode())

    add_notes(10, lines[5:])
    lines = [v for v in comparison.splitlines() if v.strip() and v != '---' and not v.startswith('!')]
    for obj in list(tree)[7:]:
        tree.remove(obj)
    label(tree[3], lines[0])
    label(tree[6], '10 / 11')
    place(7, 'Mode 3 method comparison', 140, 99, 1000, 470)
    place(8, 'Frequency RMSE', 54, 577, 1172, 42, lines[1], 1700)
    place(14, 'Dense sampling', 54, 625, 1172, 42, lines[2], 1650)
    save('ppt/slides/slide11.xml', doc)
    parts['ppt/media/errors.png'] = (EX/'04.L12_Cu3Au_PINN/ablation/errors.png').read_bytes()
    parts['ppt/slides/_rels/slide11.xml.rels'] = parts['ppt/slides/_rels/slide6.xml.rels'].replace(
        b'image7.png', b'errors.png').replace(b'notesSlide6', b'notesSlide11')
    add_notes(11, lines[3:])

    pres = xml('ppt/presentation.xml')
    ids = pres.find('p:sldIdLst',ns)
    assert 9 <= len(ids) <= 11
    rel = xml('ppt/_rels/presentation.xml.rels')
    ct = xml('[Content_Types].xml')
    for number in range(len(ids)+1, 12):
        rid = f'rId{number+7}'
        assert all(r.get('Id') != rid for r in rel)
        rel.append(deepcopy(next(r for r in rel if r.get('Target')=='slides/slide9.xml')))
        rel[-1].attrib.update(dict(Id=rid,Target=f'slides/slide{number}.xml'))
        ids.append(deepcopy(ids[-1]))
        ids[-1].set('id',str(255+number))
        ids[-1].set('{'+ns['r']+'}id',rid)
        for item in list(ct):
            name = item.get('PartName','')
            if name.endswith(('/slide9.xml','/notesSlide9.xml')):
                ct.append(deepcopy(item))
                ct[-1].set('PartName',name.replace('9.xml',f'{number}.xml'))
    save('ppt/_rels/presentation.xml.rels',rel)
    # Keep the reference part and its hyperlinks intact, but present it last.
    ids.append(next(el for el in ids if el.get('{'+ns['r']+'}id') == 'rId16'))
    save('ppt/presentation.xml',pres)
    save('[Content_Types].xml',ct)
    for i in range(1,10):
        k=f'ppt/slides/slide{i}.xml'
        for old in (b'09', b'10'):
            parts[k]=parts[k].replace(b' / '+old+b'</a:t>',b' / 11</a:t>')
    ref='ppt/slides/slide9.xml'
    parts[ref]=parts[ref].replace(b'09 / 11</a:t>',b'11 / 11</a:t>')
    tmp=PPT.with_suffix('.tmp')
    with ZipFile(tmp,'w',ZIP_DEFLATED) as z:
        for k,b in parts.items():
            z.writestr(k,b)
    tmp.replace(PPT)


if __name__=='__main__':
    append()

