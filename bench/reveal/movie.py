from PIL import Image,ImageDraw,ImageFont
from layouts import cases
import subprocess
from pathlib import Path
import sys
sample='--holdout' in sys.argv
if sample:
    sys.path.insert(0,str(Path.cwd()))
    from bench.holdout.run import layouts
    key=next(iter(layouts))
    cases={key:layouts[key]}
folder='holdout' if sample else 'reveal'
out=Path('report',folder)
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',19)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1304x820','-r','24','-i','-','-pix_fmt','yuv420p','-vcodec','libx264','-crf','15','-movflags','+faststart',str(out/'comparison.mp4')],stdin=subprocess.PIPE)
for name,layout in cases.items():
 for i in range(144):
    im=Image.new('RGB',(1304,820),(20,27,36))
    draw=ImageDraw.Draw(im)
    for j,side in enumerate(['dsl','blender']):
        x=8+j*648
        for n,shot in enumerate('AB'):
            y=8+n*406
            goal=layout['F']+n*24
            label='Shotlab' if not j else 'Blender'
            draw.text((x+5,y),f'{label}    /    {name.upper()}    {shot}       F {i:03}    ·    target {goal}',font=font,fill=['#7fead9','#ffc488'][j])
            draw.rectangle((x,y+28,x+639,y+30),fill='#374451')
            draw.rectangle((x,y+28,x+639*i/143,y+30),fill=['#7fead9','#ffc488'][j])
            draw.rectangle((x+639*goal/143,y+24,x+639*goal/143+2,y+34),fill='white')
            with Image.open(f'out/{folder}/{side}/{name}{shot}_{i:03}.png') as pic:
                im.paste(pic.resize((640,360),Image.Resampling.LANCZOS),(x,y+37))
    p.stdin.write(im.tobytes())
    if i==layout['F']+12: im.save(out/(name+'.jpg'),quality=94)
p.stdin.close()
assert p.wait()==0
