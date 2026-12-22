import json
from grade import measure, report, root
from calibrate import calibration

row=measure(root/'blender/matched','blender','matched')
row['wall']=calibration('matched','blender')
(report/'blender-matched.json').write_text(json.dumps(row,indent=2))
