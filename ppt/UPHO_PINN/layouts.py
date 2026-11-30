"""Native, editable slide layouts; content and palette live in JSON."""
from pathlib import Path
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from PIL import Image

class Layouts:
    def __init__(self, prs, theme, content, root):
        self.prs,self.theme,self.content,self.root=prs,theme,content,root
        self.assets_used={};self.missing=[];self.text_boxes=[]
    def color(self,key): return RGBColor.from_string(self.theme['colors'][key])
    def text(self,slide,text,x,y,w,h,size=None,bold=False,color='text',fill=None):
        shape=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
        shape.name='text-'+str(len(slide.shapes))
        if fill:shape.fill.solid();shape.fill.fore_color.rgb=self.color(fill)
        tf=shape.text_frame;tf.clear();tf.word_wrap=True
        tf.margin_left=tf.margin_right=Inches(.06);tf.margin_top=tf.margin_bottom=Inches(.03)
        for i,line in enumerate(text.split('\n')):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.space_after=Pt(8);p.line_spacing=1.12
            r=p.add_run();r.text=line;r.font.name=self.theme['font'];r.font.size=Pt(size or self.theme['body_pt']);r.font.bold=bold;r.font.color.rgb=self.color(color)
            for tag in ['a:ea','a:cs']:
                el=OxmlElement(tag);el.set('typeface',self.theme['font']);r._r.get_or_add_rPr().append(el)
        self.text_boxes.append((len(self.prs.slides),shape,text,size or self.theme['body_pt']))
        return shape
    def rect(self,slide,x,y,w,h,color):
        sh=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=self.color(color);sh.line.fill.background();sh._element.spPr.append(OxmlElement('a:effectLst'));sh.name='decoration';return sh
    def image(self,slide,key,x,y,w,h):
        p=(self.root/self.content['assets'][key]).resolve()
        if not p.exists():
            self.missing.append(str(p));return self.text(slide,'素材缺失：'+key,x,y,w,h,20,color='muted',fill='pale')
        iw,ih=Image.open(p).size;scale=min(w/iw,h/ih);ww,hh=iw*scale,ih*scale
        sh=slide.shapes.add_picture(str(p),Inches(x+(w-ww)/2),Inches(y+(h-hh)/2),width=Inches(ww),height=Inches(hh));sh.name='original-image-'+key
        self.assets_used[key]=p;return sh
    def base(self,item,index):
        s=self.prs.slides.add_slide(self.prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=self.color('white')
        self.rect(s,.48,.46,.07,.45,'teal')
        if item['layout']!='cover':self.text(s,item['title'],.7,.37,11.95,.65,32,True,'navy')
        self.rect(s,.55,7.06,12.2,.012,'line');self.text(s,'UPHO × PINN  /  研究進度',.6,7.12,9,.24,10,color='muted');self.text(s,f'{index+1:02d} / 08',11.8,7.12,.95,.24,10,color='muted')
        return s
    def flow(self,s,steps,y,h=1.8):
        n=len(steps);gap=.38;w=(12.1-gap*(n-1))/n
        for i,(title,subtitle) in enumerate(steps):
            x=.62+i*(w+gap)
            self.text(s,f'{i+1:02d}',x,y,w,.4,20,True,'teal')
            self.text(s,title,x,y+.55,w,.85,22,True,'navy')
            self.text(s,subtitle,x,y+1.45,w,.8,18,color='muted')
            if i<n-1:
                sh=s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,Inches(x+w+.04),Inches(y+.85),Inches(.26),Inches(.2));sh.fill.solid();sh.fill.fore_color.rgb=self.color('teal');sh.line.fill.background();sh._element.spPr.append(OxmlElement('a:effectLst'))
    def equation(self,s,value,x,y,w,h,size=26):
        sh=self.text(s,value,x,y,w,h,size,color='navy')
        for p in sh.text_frame.paragraphs:
            for run in p.runs:
                run.font.name='Cambria Math'
                for element in run._r.get_or_add_rPr():
                    if element.tag.endswith('}ea') or element.tag.endswith('}cs'):element.set('typeface','Cambria Math')
        if 'physics' in value:
            p=sh.text_frame.paragraphs[0];p.clear()
            for val,baseline in [('ℒ',0),('physics',-25000),(value.split('physics',1)[1],0)]:
                r=p.add_run();r.text=val;r.font.name='Cambria Math';r.font.size=Pt(size if baseline==0 else size*.65);r.font.color.rgb=self.color('navy');r._r.get_or_add_rPr().set('baseline',str(baseline))
        return sh
    def cover(self,s,d):
        self.text(s,d['title'],.72,2.05,11.8,.75,34,True,'navy')
        self.text(s,d['subtitle'],.74,3.08,11.65,.75,24)
        self.rect(s,.8,4.25,1.1,.045,'teal')
        self.text(s,'講者：'+self.content['presenter'],.74,4.7,11.6,.5,22)
        self.text(s,'指導老師：'+self.content['advisors'],.74,5.38,11.6,1.1,20)
    def motivation(self,s,d):
        self.text(s,d['lead'],.7,1.3,11.9,.6,24,True)
        self.flow(s,d['steps'],2.35)
        self.text(s,'\n'.join(d['body']),.75,5.05,11.8,1.1,21)
        self.text(s,d['takeaway'],.75,6.4,11.8,.5,20,True,'teal')
    def basics(self,s,d):
        for i,label in enumerate(d['labels']):self.text(s,label,.65+i*6.2,1.2,5.95,.48,22,True,'navy')
        self.image(s,'crystals',.65,1.98,5.8,2.55)
        self.image(s,'chain',6.9,1.88,5.75,1.15)
        self.image(s,'dispersion',6.9,3.12,5.75,1.65)
        for i,c in enumerate(d['captions']):self.text(s,c,.65+i*6.2,4.91,5.95,.8,18,color='muted')
        self.text(s,'\n'.join(d['body']),.7,5.94,11.9,.98,20)
    def workflow(self,s,d):
        self.flow(s,d['steps'],1.45)
        self.equation(s,d['equation'],3.73,3.74,8.9,.52,27)
        self.text(s,d['relation'],.75,4.42,11.8,.45,20)
        self.text(s,d['units'],.75,5.0,11.8,.43,20,color='teal')
        self.text(s,d['takeaway'],.75,5.58,11.8,.5,22,True,'navy')
        self.text(s,d['body'],.75,6.25,11.8,.5,19,color='muted')
    def cases(self,s,d):
        shape=s.shapes.add_table(3,3,Inches(.65),Inches(1.25),Inches(12.0),Inches(1.6));table=shape.table
        for col,width in zip(table.columns,[3.6,3.8,4.6]):col.width=Inches(width)
        for r,row in enumerate(d['table']):
            for c,value in enumerate(row):
                cell=table.cell(r,c);cell.text=value;cell.margin_left=cell.margin_right=Inches(.12);cell.margin_top=Inches(.06);cell.vertical_anchor=MSO_ANCHOR.MIDDLE
                cell.fill.solid();cell.fill.fore_color.rgb=self.color('navy' if r==0 else 'pale' if r==1 else 'white')
                for p in cell.text_frame.paragraphs:
                    for run in p.runs:
                        run.font.name=self.theme['font'];run.font.size=Pt(18);run.font.bold=r==0;run.font.color.rgb=self.color('white' if r==0 else 'text')
                        ea=OxmlElement('a:ea');ea.set('typeface',self.theme['font']);run._r.get_or_add_rPr().append(ea)
        for i,key in enumerate(['ordered','disordered']):
            self.text(s,d['labels'][i],.72+i*6.15,3.04,5.9,.4,20,True,'navy')
            self.image(s,key,.65+i*6.15,3.52,5.9,2.95)
        self.text(s,d['takeaway'],.65,6.59,12.05,.42,18,color='teal')
    def spectrum(self,s,d):
        self.image(s,'disordered',.52,1.24,8.2,5.25)
        for i,line in enumerate(d['body']):
            self.text(s,f'0{i+1}',9.05,1.65+i*1.55,3.5,.4,19,True,'teal')
            self.text(s,line,9.05,2.12+i*1.55,3.55,.95,21,bold=i==2)
        self.text(s,d['takeaway'],.68,6.58,11.97,.4,18,color='muted')
    def pinn(self,s,d):
        self.text(s,d['definition'],.7,1.06,11.9,.36,18,color='muted')
        self.image(s,'pinn',.62,1.55,12.05,3.0)
        self.equation(s,d['equation'],3.2,4.72,9,.48,26)
        for i,(title,body) in enumerate(d['columns']):
            x=.65+i*4.13
            self.text(s,title,x,5.35,3.95,.4,21,True,'teal')
            self.text(s,body,x,5.88,3.93,1.03,18)
    def conclusion(self,s,d):
        self.text(s,'已完成',.73,1.38,5.5,.5,24,True,'navy');self.text(s,'下一步構想（待驗證）',6.9,1.38,5.7,.5,24,True,'teal')
        self.text(s,'\n\n'.join(d['left']),.73,2.18,5.4,1.9,20)
        self.text(s,'\n\n'.join(d['right']),6.9,2.18,5.65,1.9,20)
        self.equation(s,d['equation'],.75,4.28,11.8,.62,27)
        self.text(s,d['caveat'],.75,5.1,11.8,1.0,20)
        self.text(s,d['takeaway'],.75,6.37,11.9,.5,20,True,'navy')
    def add(self,item,index):
        s=self.base(item,index);getattr(self,item['layout'])(s,item);return s
