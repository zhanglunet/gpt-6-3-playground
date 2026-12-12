import subprocess as sp
from PIL import Image,ImageFont,ImageDraw
import numpy as np
from pathlib import Path
def run(cmd):sp.run(['ffmpeg','-y','-loglevel','error']+cmd,check=True)
def font(size,lang='cn'):
 if lang=='en':return ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',size)
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',size,index=2)
shots=[(36323347,1,5,'牛 津 大 学','O X F O R D',''),(36323345,.4,6,'万灵学院','ALL SOULS COLLEGE','双塔从屋顶之间升起。'),(33371586,.2,6,'石窗与拱门','GOTHIC DETAILS','顺着窗棂，抬头看。'),(36323346,4,9,'赫特福德桥','HERTFORD BRIDGE','桥上连着学院，桥下是街道。'),(35565514,.5,8,'拉德克利夫图书馆','RADCLIFFE CAMERA','穹顶下，是牛津大学的阅览室。')]
for j,(k,start,d,title,en,desc) in enumerate(shots):
 a=Image.new('RGBA',(1080,1920),(4,21,38,0))
 a.putalpha(Image.fromarray(np.repeat(np.interp(np.arange(1920),[0,240,980,1500,1920],[92,0,0,191,230]).astype('uint8')[:,None],1080,1)))
 b=ImageDraw.Draw(a);white='#fff9eb';gold='#ffdb95'
 def txt(x,y,s,f,c=white,anchor='lm'):b.text((x,y),s,font=f,anchor=anchor,fill=c)
 if j==0:
  txt(540,1340,en,font(116,'en'),white,'mm')
  b.line((485,1440,595,1440),gold,4)
  txt(540,1548,title,font(66),white,'mm')
 else:
  txt(84,1370,'0%d    /    %s'%(j,en),font(38,'en'),gold)
  b.line((84,1432,165,1432),gold,4)
  txt(80,1530,title,font(76))
  txt(84,1653,desc,font(42))
 a.save(f'work/{j}.png')
 v='fps=30,setsar=1,eq=contrast=1.04:saturation=1.08:brightness=0.012'
 if not j:v+=',fade=in:d=0.5'
 end=',fade=out:st=6.7:d=1.3' if j==4 else ''
 graph=f'[0:v]{v}[bg];[1:v]format=rgba,fade=in:st=0.2:d=0.55:alpha=1,fade=out:st={d-.65}:d=0.6:alpha=1[fg];[bg][fg]overlay=shortest=1{end},format=yuv420p'
 run(['-ss',str(start),'-i',f'work/{k}.mp4','-loop','1','-framerate','30','-i',f'work/{j}.png','-filter_complex_threads','3','-filter_complex',graph,'-frames:v',str(d*30),'-an','-c:v','libx264','-threads','6','-preset','veryfast','-crf','17',f'work/{j}.mp4'])
Path('work/list').write_text(''.join(f"file '{j}.mp4'\n" for j in range(5)))
run(['-f','concat','-safe','0','-i','work/list','-i','work/score.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','release/oxford.mp4'])
run(['-i','release/oxford.mp4','-vf',"select='eq(n,75)+eq(n,235)+eq(n,402)+eq(n,700)+eq(n,907)',scale=270:480,tile=5x1",'-frames:v','1','-q:v','2','release/preview.jpg'])
