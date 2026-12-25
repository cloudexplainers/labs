# makes the example files that stand for "a folder from your old PC". Photos and video are NASA's (public domain).
import csv
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
import subprocess
T='/tmp/lab/files/trip/'
d=Document(); s=d.sections[0]; s.left_margin=s.right_margin=Inches(1); s.top_margin=s.bottom_margin=Inches(.75)
def font(st,name,size,color=None,bold=None):
    f=d.styles[st].font; f.name=name; f.size=Pt(size)
    rf=d.styles[st].element.get_or_add_rPr().get_or_add_rFonts()
    for k in ('w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme','w:cstheme'):
        if rf.get(qn(k)) is not None: del rf.attrib[qn(k)]
    for k in ('w:ascii','w:hAnsi','w:cs'): rf.set(qn(k),name)
    if color: f.color.rgb=RGBColor(*color)
    if bold is not None: f.bold=bold
font('Normal','Calibri',11); font('Title','Calibri',30,(0x1f,0x3a,0x5f),True); font('Heading 1','Calibri',15,(0x1f,0x6f,0xb2),True); font('List Bullet','Calibri',11)
d.styles['Normal'].paragraph_format.space_after=Pt(5)
d.add_paragraph('Launch day plan',style='Title')
d.add_paragraph('Everything for the big day, on one page. Print this and keep it in the car, because nobody will have phone signal once the crowds arrive.')
subprocess.run(['convert','/tmp/lab/raw/land.jpg','-resize','1500x','-gravity','north','-crop','1500x540+0+90','+repage','/tmp/lab/raw/band.jpg'],check=True)
d.add_picture('/tmp/lab/raw/band.jpg',width=Inches(6.5))
d.add_paragraph('Where we are going',style='Heading 1')
d.add_paragraph('We are watching from the A. Max Brewer Bridge in Titusville. The launch pad is across the water, so there is nothing in the way. The bridge closes to cars before the launch, so we walk the last part. Wear proper shoes.')
d.add_paragraph('The day, hour by hour',style='Heading 1')
t=d.add_table(rows=0,cols=3); t.style='Light Grid Accent 1'; t.autofit=False
for r in [('Time','What happens','Who has it'),('10:00 AM','Leave home, tank already full','Driver'),('12:30 PM','Lunch before the roads fill up','Everyone'),('2:00 PM','Park, then walk to the bridge','Map person'),('3:00 PM','Pick a spot by the railing and stay there','Chair person'),('6:35 PM','Launch','NASA'),('6:45 PM','Wait for the traffic. There will be a lot of traffic.','Snack person')]:
    c=t.add_row().cells
    for i,x in enumerate(r): c[i].text=x
for i,w in enumerate((1.1,3.9,1.5)): t.columns[i].width=Inches(w)
for row in t.rows:
    for i,w in enumerate((1.1,3.9,1.5)): row.cells[i].width=Inches(w)
d.add_paragraph('Bring',style='Heading 1')
for x in ['Folding chairs, sunscreen, and more water than seems reasonable','A printed copy of the parking form, signed','A phone with an empty camera roll, and a charger that works in the car','Binoculars, and a jacket for after sunset']: d.add_paragraph(x,style='List Bullet')
p=d.add_paragraph('If the launch moves to another day, so do we. Check before you leave the house.'); p.paragraph_format.space_before=Pt(6)
d.save(T+'Launch day plan.docx'); subprocess.run(['zip','-q','-d',T+'Launch day plan.docx','docProps/thumbnail.jpeg'])
w=Workbook(); a=w.active; a.title='Trip'; rows=[('What','Cost'),('Gas',64),('Parking',30),('Lunch',52.5),('Snacks',38.25),('More snacks',21.75),('Folding chairs',45)]
for r in rows: a.append(r)
a.append(('Total','=SUM(B2:B7)'))
for c in a[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F6FB2')
for c in a[8]: c.font=Font(bold=True)
a.column_dimensions['A'].width=24
w.save(T+'Trip budget.xlsx')
with open(T+'Chrome passwords.csv','w',newline='') as f:
    k=csv.writer(f); k.writerow(['name','url','username','password','note'])
    for r in [('Bank','https://bank.example/login','you@mail.example','Rocket2019!'),('Email','https://mail.example/','you@mail.example','Rocket2019!'),('Shop','https://shop.example/account','you@mail.example','Rocket2019!'),('Photos','https://photos.example/','you@mail.example','gull-Banana-7tides'),('Streaming','https://stream.example/','you@mail.example','password123'),('Forum','https://forum.example/','launchfan','qwerty12'),('Electric bill','https://power.example/','you@mail.example','Vq7#mTz2pLk9')]: k.writerow([*r,''])
from reportlab.pdfgen import canvas
c=canvas.Canvas(T+'Parking form.pdf',pagesize=(612,792)); 
c.setFillColorRGB(.12,.23,.37); c.rect(0,712,612,80,fill=1,stroke=0); c.setFillColorRGB(1,1,1); c.setFont('Helvetica-Bold',26); c.drawString(48,742,'Launch Day Parking Form')
c.setFillColorRGB(.1,.1,.1); c.setFont('Helvetica',13); y=668
for l in ['Field B, by the river. One car per form.','Bring this form with you, signed. No signature, no parking.']: c.drawString(48,y,l); y-=20
y-=18
for l in ['Name','Car','Arriving at']: c.setFont('Helvetica-Bold',13); c.drawString(48,y,l); c.setLineWidth(1); c.line(150,y-3,540,y-3); y-=46
c.setFont('Helvetica-Bold',15); c.drawString(48,y-6,'The rules'); y-=34; c.setFont('Helvetica',13)
for l in ['1.  Park where the person in the orange vest tells you to park.','2.  No tents, no fires, no drones.','3.  Take your rubbish home.','4.  Nobody leaves until the road opens again.']: c.drawString(60,y,l); y-=24
y-=60; c.setFont('Helvetica-Bold',13); c.drawString(48,y,'Signature'); c.line(150,y-3,400,y-3); c.drawString(420,y,'Date'); c.line(455,y-3,560,y-3)
c.save()
