from pathlib import Path
from PIL import Image,ImageDraw
from reportlab.pdfgen import canvas
from pypdf import PdfReader
root=Path(__file__).resolve().parent
images=sorted((root/'preview').glob('slide-??.png'));assert len(images)==11
pdf=root/'UPHO_PINN_Presentation.pdf'
c=canvas.Canvas(str(pdf),pagesize=(960,540));c.setTitle('UPHO × PINN')
for image in images:
    c.drawImage(str(image),0,0,width=960,height=540);c.showPage()
c.save();assert len(PdfReader(pdf).pages)==11
out=Image.new('RGB',(1280,2160),'#e8edf1');d=ImageDraw.Draw(out)
for i,p in enumerate(images):
    im=Image.open(p);im.thumbnail((640,360));out.paste(im,((i%2)*640,(i//2)*360))
out.save(root/'preview/contact-sheet.png')
print('Validated 11 PDF pages; PDF is image-based, with no animations or selectable text.')
