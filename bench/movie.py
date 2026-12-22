from PIL import Image,ImageDraw,ImageFont
import subprocess,json
from pathlib import Path
import sys
revision='--revision' in sys.argv
editing=revision or '--edits' in sys.argv
output=Path('out/revision' if revision else 'out/edit' if editing else 'out')
report=Path('report/revision' if revision else 'report/edit' if editing else 'report')
keys=list(json.loads((report/'score.json').read_text()))
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',17)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','984x336','-r','12','-i','-','-pix_fmt','yuv420p','-vcodec','libx264','-crf','15','-movflags','+faststart',str(report/'comparison.mp4')],stdin=subprocess.PIPE)
sheet=Image.new('RGB',(984,336*5),(20,27,36))
for n,k in enumerate(keys):
 for f in range(24):
    im=Image.new('RGB',(984,336),(20,27,36))
    d=ImageDraw.Draw(im)
    for j,(s,label) in enumerate([('dsl','Shotlab    /    DSL'),('blender','Blender    /    Workbench')]):
        x=8+j*488
        im.paste(Image.open(f'{output}/{s}/{k}_{f:02}.png'),(x,46))
        d.text((x+3,12),label,fill=('#7fead9','#ffc488')[j],font=font)
        d.text((x+375,12),f'{k}    {f+1:02}/24',fill='#eaf1f8',font=font)
        d.rectangle((x,323,x+20*(f+1)-1,325),fill=('#7fead9','#ffc488')[j])
    p.stdin.write(im.tobytes())
    if f==15:
        im.save(report/(k+'.jpg'),quality=93)
        if n in [0,1,4,6,9]:sheet.paste(im,(0,[0,1,4,6,9].index(n)*336))
p.stdin.close()
assert p.wait()==0
sheet.resize((492,840)).save('/tmp/check.jpg')
