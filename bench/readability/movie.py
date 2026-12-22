from PIL import Image,ImageDraw,ImageFont
import subprocess
from pathlib import Path
out=Path('report/readability')
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',18)
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1304x820','-r','6','-i','-','-pix_fmt','yuv420p','-vcodec','libx264','-crf','15','-movflags','+faststart',str(out/'comparison.mp4')],stdin=subprocess.PIPE)
for name in ['eastA','westB','deepA']:
 for f in range(0,144,4):
    im=Image.new('RGB',(1304,820),(20,27,36))
    draw=ImageDraw.Draw(im)
    for j,side in enumerate(['dsl','blender']):
        x=8+j*648
        for n,tag in enumerate(['base','final']):
            y=8+n*406
            text=['Shotlab','Blender'][j]+'    /    '+['Default','Tuned'][n]+f'     ·     {name}    /    {f:03}'
            draw.text((x+5,y+5),text,font=font,fill=['#7fead9','#ffc488'][j])
            with Image.open(f'out/readability/{side}/{tag}/{name}_{f:03}.png') as pic:
                im.paste(pic.resize((640,360),Image.Resampling.LANCZOS),(x,y+37))
    proc.stdin.write(im.tobytes())
    if f==112:im.save(out/(name+'.png'))
proc.stdin.close()
assert proc.wait()==0
