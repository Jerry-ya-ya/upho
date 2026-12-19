"""Build editable slides from content.json, theme.json, and Markdown notes."""
import argparse,hashlib,json,re,subprocess,os,zipfile
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
from PIL import ImageFont
from layouts import Layouts
ROOT=Path(__file__).resolve().parent

def build():
    content=json.loads((ROOT/'content.json').read_text(encoding='utf-8'))
    theme=json.loads((ROOT/'theme.json').read_text(encoding='utf-8'))
    draft=(ROOT/content['draft']).read_text(encoding='utf-8')
    notes=re.findall(r'<!--\s*([\s\S]*?)\s*-->',draft)
    assert len(notes)==len(content['slides'])==9,'Exactly nine notes and slides required'
    assert sum(s['seconds'] for s in content['slides'])==600
    prs=Presentation();prs.slide_width=Inches(theme['width']);prs.slide_height=Inches(theme['height'])
    prs.core_properties.title='從聲子展開到物理約束學習';prs.core_properties.author=content['presenter']
    layouts=Layouts(prs,theme,content,ROOT)
    for i,item in enumerate(content['slides']):
        slide=layouts.add(item,i)
        seconds=item['seconds']
        slide.notes_slide.notes_text_frame.text=notes[i]+f'\n\n簡報建議配時：{seconds} 秒（總計 600 秒）。'
    output=ROOT/'UPHO_PINN_Presentation.pptx';prs.save(output)
    check=Presentation(output);assert len(check.slides)==9
    issues=[]
    for i,slide in enumerate(check.slides):
        assert slide.notes_slide.notes_text_frame.text.startswith(notes[i]),f'Notes changed: {i+1}'
        for sh in slide.shapes:
            if sh.left<0 or sh.top<0 or sh.left+sh.width>prs.slide_width+10 or sh.top+sh.height>prs.slide_height+10:issues.append(f'Outside slide {i+1}: {sh.name}')
        # Native shapes are separate; intended backgrounds/slide accent excluded.
        shapes=[sh for sh in slide.shapes if sh.name!='decoration']
        for j,a in enumerate(shapes):
            for b in shapes[j+1:]:
                if min(a.left+a.width,b.left+b.width)-max(a.left,b.left)>Inches(.025) and min(a.top+a.height,b.top+b.height)-max(a.top,b.top)>Inches(.025):issues.append(f'Overlap slide {i+1}: {a.name} / {b.name}')
    # Conservative wrap check using the installed Chinese font, plus actual render review.
    font_path=Path(os.environ.get('CJK_FONT_PATH','C:/Windows/Fonts/msjh.ttc'))
    if font_path.exists():
        for page,shape,text,size in layouts.text_boxes:
            font=ImageFont.truetype(str(font_path),round(size*96/72));width=shape.width/914400*96-.12*96
            lines=0
            for paragraph in text.split('\n'):
                line='';count=1
                for char in paragraph:
                    if font.getlength(line+char)>width:count+=1;line=char
                    else:line+=char
                lines+=count
            needed=lines*size*1.12+max(0,len(text.split('\n'))-1)*8
            available=shape.height/914400*72-.06*72
            if needed>available+3:issues.append(f'Potential text overflow slide {page}: {text[:28]} ({needed:.1f}>{available:.1f} pt)')
    assets={key:{'path':str(path.relative_to(ROOT.parent.parent.parent)), 'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for key,path in layouts.assets_used.items()}
    with zipfile.ZipFile(output) as package:
        media=[package.read(n) for n in package.namelist() if n.startswith('ppt/media/')]
        assert all(path.read_bytes() in media for path in layouts.assets_used.values()),'Original image bytes must remain intact'
    report={'slides':9,'duration_seconds':600,'notes_preserved':True,'aspect_ratio':'16:9','font':theme['font'],'assets':assets,'missing_assets':layouts.missing,'geometry_and_text_issues':issues,'rendering':'Run render_preview.mjs and inspect preview/ before delivery.'}
    from append_la import append
    append()
    report['slides']=11
    report['appendix']='Mode 3 and ablation, slides 9-10, outside the main talk'
    (ROOT/'quality_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Built 11 slides; {len(issues)} QC issues; {len(layouts.missing)} missing assets.')
    for issue in issues:print(issue)
    if issues:raise SystemExit(1)
    return output

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--render',action='store_true',help='Render via Node Artifact Tool and create raster PDF')
    args=parser.parse_args();build()
    if args.render:subprocess.run(['node',str(ROOT/'render_preview.mjs')],check=True)
