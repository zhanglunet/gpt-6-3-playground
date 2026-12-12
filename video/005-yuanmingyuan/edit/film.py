from PIL import Image,ImageDraw,ImageFont,ImageOps
import json,math,subprocess,functools,sys
import numpy as np
from pathlib import Path
W,H=1280,720
dark='#112729';paper='#fff0cd';gold='#f5bf77'
blank=Image.new('RGB',(W,H),dark)
@functools.lru_cache(None)
def font(n,b):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+('Serif' if b else 'Sans')+'CJK-Regular.ttc',n,index=2)
def txt(a,x,y,s,n=23,c=paper,b=False,anchor='lm',outline=0):
 ImageDraw.Draw(a).text((x,y),s,font=font(n,b),fill=c,anchor=anchor,stroke_width=outline,stroke_fill=dark)
def photo(s):return ImageOps.exif_transpose(Image.open(s)).convert('RGB')
def hist(k):return photo('archive/'+str(k)+'.jpg')
def label(a,s):
 d=ImageDraw.Draw(a);w=int(font(20,False).getlength(s))
 d.rectangle((48,40,84+w,83),dark);d.rectangle((48,40,53,83),'#c25d38');txt(a,68,60,s,20)
def gradient(a):
 a.paste(blank,(0,0),shade)
shade=Image.fromarray(np.repeat(np.interp(np.arange(H),[0,340,530,660,720],[0,0,90,199,225]).astype('uint8')[:,None],W,1))
def atlas():
 a=Image.new('RGB',(2400,1500),dark)
 for j,s in enumerate(Path('archive/names.txt').read_text().splitlines()):
  x=25+296*(j%8);y=17+294*(j//8)
  a.paste(ImageOps.contain(hist(f'{j+1:02}'),(252,248)),(x,y))
  txt(a,x,y+265,f'{j+1:02}    {s}',22,gold,True)
 a.save('release/atlas.jpg',quality=93)
 return a.resize((1160,725),Image.Resampling.LANCZOS)
def carto():
 a=blank.copy();d=ImageDraw.Draw(a)
 data=json.load(open('archive/map.json'))
 def xy(lon,lat):return round(440+(lon-116.2856)*43300),round(64+(40.0128-lat)*56600)
 for role in ['outer','inner']:
  for r,p in data['water']:
   if r==role:d.polygon([xy(*q) for q in p],'#50858a' if r=='outer' else dark)
 d.rectangle((0,0,418,720),dark)
 txt(a,44,80,'北京 · 海淀',22,gold);txt(a,42,149,'后湖与福海',47,paper,True)
 txt(a,44,234,'沿着水岸找回三处旧景',24)
 pts=[]
 for j,(name,dx,dy) in enumerate([('上下天光',-95,-42),('碧桐书院',42,-64),('方壶胜境',-164,-25)]):
  x,y=xy(*data['points'][name]);pts.append((x,y))
  d.line((x,y,x+dx,y+dy),gold,2)
  txt(a,x+dx,y+dy-18,name,23,paper,True,'mm',3)
  txt(a,44,337+62*j,'0'+str(j+1),19,gold)
  txt(a,98,337+62*j,name,28,paper,True)
 for x,y in pts:
  d.ellipse((x-7,y-7,x+7,y+7),'#c55336',paper,2)
 txt(a,645,544,'后湖',19,paper,False,'mm',2);txt(a,983,310,'福 海',25,paper,True,'mm',1)
 txt(a,1210,45,'北 ↑',19,paper,False,'mm',2)
 d.rectangle((0,665,1280,720),dark)
 txt(a,44,581,'现代水系示意，岸线已有变化。',19)
 d.line((44,631,171,631),gold,3);txt(a,185,631,'250 m',17)
 txt(a,44,690,'© OpenStreetMap contributors   /   openstreetmap.org/copyright     ·     今址参照',16)
 a.save('release/map.png');return a,pts
m,pts=carto();at=atlas()
gd=photo('art/gardens.png');lake=photo('art/lake.png')
frames=[hist('2013'),hist('08'),lake,m,hist('01'),hist('06'),gd.crop((0,0,1254,624)),hist('29'),gd.crop((0,630,1254,1254)),at,hist('08'),hist('xieqiqu'),hist('1870s'),hist('2013'),lake,blank]
times=[0,5,10,16,24,30,35,41,46,52,58,64,70,78,85,91,97]
lines=[
('2013 年 3 月 18 日   /   遗址照片','后湖北岸','湖边的石阶，曾经通向哪里？'),
('清宫绘画   /   第八景','上下天光','乾隆九年，画师在这里画下了一座临水的楼。'),
('1744 年   /   AI 复原推想','圆明园','乾隆九年   ·   从《圆明园四十景图咏》走进御园'),
None,
('清宫绘画   /   第一景','正大光明','穿过大宫门，皇帝在这座正殿接见大臣。'),
('清宫绘画   /   第六景','碧桐书院','后湖东北角，几重院落藏在树丛里。'),
('1744 年   /   AI 复原推想','碧桐书院','“月转风回翠影翻，雨窗尤不厌清喧。”   —— 乾隆'),
('清宫绘画   /   第二十九景','方壶胜境','福海东北岸，三座亭子呈“山”字形探入湖中。'),
('1744 年   /   AI 复原推想','方壶胜境','从水面向里望，亭台之后，又是一重重殿阁。'),
None,
('1744 年画面局部   /   上下天光','道光七年  ·  1827','据书格所载，这一年改建楼阁，拆去了画中的曲桥和水亭。'),
('约 1781–1787 年   /   伊兰泰铜版画','长春园  ·  谐奇趣','1747 年起，乾隆在长春园兴建西洋楼。这是谐奇趣的南面。'),
('约 1872–1873 年   /   奥尔末摄 · 长春园谐奇趣','咸丰十年  ·  1860','十月，英法联军劫掠圆明园。18 日至 19 日，英军纵火焚园。'),
('2013 年   /   颐园新居摄','再回后湖','隔水望去，岸边还留着石阶。'),
('据 1744 年古画   /   AI 复原推想','上下天光，一碧万顷。','范仲淹《岳阳楼记》'),
None]
def frame(i,u):
 s=frames[i];v=u*u*(3-2*u)
 if i==3:
  a=m.copy();j=min(2,int(u*3));x,y=pts[j];r=13+int((u*3-j)*16)
  d=ImageDraw.Draw(a);d.ellipse((x-r,y-r,x+r,y+r),outline=gold,width=2);d.line((43,359+j*62,264,359+j*62),gold,2)
  return a
 if i==9:
  a=blank.copy();a.paste(at,(60,-2));gradient(a)
  txt(a,640,595,'四十景，一景一诗',41,paper,True,'mm');txt(a,640,661,'唐岱、沈源绘    /    乾隆题诗    /    汪由敦书',23,gold,False,'mm')
  return a
 if i==15:
  a=blank.copy()
  for y,t,n in [(130,'圆 明 园   ·   乾 隆 九 年',39),(240,'清宫画册    /    唐岱、沈源    ·    法国国家图书馆藏       铜版画    /    伊兰泰',23),(300,'摄影    /    Ernst Ohlmer、颐园新居      ·      图片来源  Wikimedia Commons',21),(360,'考证    /    圆明园遗址公园、书格、MIT Visualizing Cultures',21),(446,'复原画面含推想。建筑尺度、设色与植被未逐项考定。',23),(550,'CC BY-SA 3.0     ·     图像来源与改动见项目图录 ATLAS.md',18),(600,'github.com/zhanglunet/gpt-6-3-playground   /   video   /   005-yuanmingyuan',17)]:txt(a,640,y,t,n,gold if y in [130,446] else paper,y==130,'mm')
  return a
 z=1+.095*(v if i in [0,1,4,6,8,11,12] else 1-v)
 if i==10:z=1.46+v*.21
 w=min(s.width,s.height*16/9)/z;h=w*9/16
 fy={0:.41,1:.78,4:.73,5:.75,7:.66,10:.89,12:.38,13:.4}.get(i,.5)
 x=(s.width-w)*(.43+.14*v);y=(s.height-h)*fy
 a=s.resize((W,H),Image.Resampling.BICUBIC,box=(x,y,x+w,y+h))
 gradient(a);tag,title,sub=lines[i];label(a,tag)
 txt(a,58,556,title,68 if i==2 else 48,paper,True)
 ImageDraw.Draw(a).line((62,606,125,606),gold,3)
 txt(a,60,654,sub,26)
 return a
if 'check' in sys.argv:
 sheet=Image.new('RGB',(1600,900))
 for i in range(16):sheet.paste(frame(i,.5).resize((400,225)),(i%4*400,i//4*225))
 sheet.save('work.jpg');sys.exit()
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 1280x720 -framerate 24 -i - -i track.wav -c:v libx264 -threads 6 -preset veryfast -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart release/garden.mp4'.split(),stdin=subprocess.PIPE)
prev=blank
for i,(l,r) in enumerate(zip(times,times[1:])):
 for j in range(24*(r-l)):
  a=frame(i,j/(24*(r-l)-1))
  if j<19:a=Image.blend(prev,a,j/19)
  if i==15 and j>119:a=Image.blend(a,blank,(j-119)/24)
  p.stdin.write(a.tobytes())
 prev=a
p.stdin.close()
assert p.wait()==0
