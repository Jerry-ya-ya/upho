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
        if item['layout']!='cover':self.text(s,item['title'],.7,.37,7.4 if item['layout']=='pinn' else 11.95,.65,32,True,'navy')
        self.rect(s,.55,7.06,12.2,.012,'line');self.text(s,'UPHO × PINN  /  研究進度',.6,7.12,9,.24,10,color='muted');self.text(s,f'{index+1:02d} / {len(self.content["slides"]):02d}',11.8,7.12,.95,.24,10,color='muted')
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
        self.text(s,d['title'],.72,.52,11.8,.75,34,True,'navy')
        self.text(s,d['expanded_name'],.74,1.55,11.65,.42,22,color='navy')
        self.text(s,d['subtitle'],.74,2.32,11.65,.55,24)
        self.rect(s,.8,3.33,1.1,.045,'teal')
        self.text(s,'講者：'+self.content['presenter'],.74,3.91,11.6,.5,22)
        self.text(s,self.content['affiliation'],.74,4.48,11.6,.4,18)
        self.text(s,'指導老師：',.74,5.2,1.55,.4,18)
        self.text(s,self.content['advisors'],2.29,5.2,10.1,.95,18)
    def motivation(self,s,d):
        self.image(s,'lab_steps',.38,1.15,8.75,2.14)
        self.image(s,'lab_parameters',.38,3.37,8.75,3.38)
        self.text(s,'陶瓷製程與量測',9.32,1.4,3.8,.52,23,True,'navy')
        self.text(s,d['lead'],9.32,2.18,3.65,1.5,21)
        self.text(s,'先用計算縮小候選範圍，再以實驗驗證。',9.32,3.98,3.65,1.5,21,True,'teal')
        self.text(s,'圖片來源：杜繼舜陶瓷實驗室',.55,6.76,12,.28,12,color='muted')
    def basics(self,s,d):
        self.text(s,d['labels'][0],.65,1.2,5.95,.48,22,True,'navy')
        self.text(s,d['labels'][1],6.85,1.2,5.95,.48,22,True,'navy')
        self.image(s,'crystals',.12,1.82,6.62,2.95)
        self.text(s,d['captions'][0],.65,4.91,5.95,.8,18,color='muted')
        for i,(key,label) in enumerate([('acoustic_sim','聲學模態'),('optical_sim','光學模態')]):
            x=6.9+(1-i)*2.95
            self.text(s,label,x,1.78,2.8,.38,19,True,'teal')
            pic=self.image(s,key,x,2.21,2.8,3.45)
            pic.width=Inches(2.8)
            pic.left=Inches(x)
            pic.crop_top=pic.crop_bottom=(1-3.45*383/(2.8*711))/2
        self.text(s,'選取色散圖上的 (q, j)，觀察對應振動。',6.85,5.71,6,.4,17)
        self.text(s,'來源：Henrique Miranda Phonon Visualization',6.85,6.18,6,.28,12,color='muted')
        sh=self.text(s,d['source'],6.85,6.51,6,.28,12,color='muted')
        sh.text_frame.paragraphs[0].runs[0].hyperlink.address=d['source']
        self.text(s,'第一性原理計算提供晶格動力學資訊。',.65,5.94,5.95,.4,18)
        self.text(s,'UPHO 分析超晶胞的振動與展開頻譜。',.65,6.45,5.95,.4,18)
    def workflow(self,s,d):
        self.flow(s,d['steps'],1.18)
        self.equation(s,d['equation'],3.73,3.44,8.9,.52,27)
        self.text(s,d['wavevector'],.75,3.99,11.8,.45,20)
        self.text(s,d['relation'],.75,4.48,11.8,.45,20)
        self.text(s,d['units'],.75,5.0,11.8,.43,20,color='teal')
        self.text(s,d['takeaway'],.75,5.58,11.8,.5,22,True,'navy')
        self.text(s,d['body'],.75,6.25,11.8,.5,19,color='muted')
    def cases(self,s,d):
        shape=s.shapes.add_table(3,3,Inches(.65),Inches(1.08),Inches(12.0),Inches(1.08));table=shape.table
        for col,width in zip(table.columns,[3.6,3.8,4.6]):col.width=Inches(width)
        for r,row in enumerate(d['table']):
            for c,value in enumerate(row):
                cell=table.cell(r,c);cell.text=value;cell.margin_left=cell.margin_right=Inches(.12);cell.margin_top=cell.margin_bottom=Inches(.01);cell.vertical_anchor=MSO_ANCHOR.MIDDLE
                cell.fill.solid();cell.fill.fore_color.rgb=self.color('navy' if r==0 else 'pale' if r==1 else 'white')
                for p in cell.text_frame.paragraphs:
                    for run in p.runs:
                        run.font.name=self.theme['font'];run.font.size=Pt(18);run.font.bold=r==0;run.font.color.rgb=self.color('white' if r==0 else 'text')
                        ea=OxmlElement('a:ea');ea.set('typeface',self.theme['font']);run._r.get_or_add_rPr().append(ea)
        for i,key in enumerate(['ordered','disordered']):
            self.text(s,d['labels'][i],.57+i*6.3,2.22,5.9,.4,20,True,'navy')
            self.image(s,key,.23+i*6.47,2.64,6.4,3.94)
        self.text(s,d['takeaway'],.65,6.59,12.05,.42,18,color='teal')
    def spectrum(self,s,d):
        self.image(s,'disordered',.52,1.24,8.2,5.25)
        for i,line in enumerate(d['body']):
            self.text(s,f'0{i+1}',9.05,1.65+i*1.55,3.5,.4,19,True,'teal')
            self.text(s,line,9.05,2.12+i*1.55,3.55,.95,21,bold=i==2)
        self.text(s,d['takeaway'],.68,6.58,11.97,.4,18,color='muted')
    def pinn(self,s,d):
        self.equation(s,d['equation'],8.14,.45,4.9,.5,22)
        pic=self.image(s,'pinn',.55,1.1,12.23,4.65)
        pic.left=Inches(.55)
        pic.width=Inches(12.23)
        pic.crop_bottom=1-4.65*2240/(12.23*960)
        for i,line in enumerate(d['training']):
            self.text(s,line,.62,5.86+i*.52,12.25,.44,18,i==0,'navy' if i==0 else 'text')
    def conclusion(self,s,d):
        self.text(s,'已完成',.73,1.38,5.5,.5,24,True,'navy');self.text(s,d['right_title'],6.9,1.38,5.7,.5,24,True,'teal')
        self.text(s,'\n\n'.join(d['left']),.73,2.18,5.4,1.9,20)
        self.text(s,'\n\n'.join(d['right']),6.9,2.18,5.65,1.9,20)
        self.equation(s,d['equation'],.75,4.28,11.8,.62,27)
        self.text(s,d['caveat'],.75,5.1,11.8,1.0,20)
        self.text(s,d['takeaway'],.75,6.37,11.9,.5,20,True,'navy')
    def references(self,s,d):
        for i,(name,description,url) in enumerate(d['items']):
            y=1.4+i*1.72
            self.text(s,name,.75,y,11.8,.5,23,True,'navy')
            self.text(s,description,.75,y+.58,11.8,.4,19)
            if url:
                sh=self.text(s,url,.75,y+1.03,11.8,.65,15,color='teal')
                for paragraph in sh.text_frame.paragraphs:
                    paragraph.runs[0].hyperlink.address=paragraph.text
    def add(self,item,index):
        s=self.base(item,index);getattr(self,item['layout'])(s,item);return s
