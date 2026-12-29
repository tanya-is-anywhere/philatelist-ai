"""Audit CVAT YOLO archives without extracting them."""
import hashlib
from io import BytesIO
from pathlib import Path
import sys
import zipfile
from PIL import Image, ImageDraw

seen = {}
for path in sorted(sys.argv[1:]):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        names = z.namelist()
        assert len(names) == len(set(names))
        images = {Path(n).stem:n for n in names if n.endswith('.jpg')}
        labels = {Path(n).stem:n for n in names if n.startswith('labels/') and n.endswith('.txt')}
        train = [Path(n).stem for n in z.read('train.txt').decode().splitlines()]
        assert sorted(train) == sorted(images) == sorted(labels)
        assert z.read('obj.names').strip() == b'stamp'
        total = 0
        sheet = Image.new("RGB",(900,120*((len(images)+5)//6)))
        for i,key in enumerate(sorted(images)):
            raw = z.read(images[key])
            digest = hashlib.sha256(raw).hexdigest()
            if digest in seen:
                print('repeat',key,seen[digest])
            seen[digest] = key
            im = Image.open(BytesIO(raw)).convert('RGB')
            im.thumbnail((149,102))
            draw = ImageDraw.Draw(im)
            rows = z.read(labels[key]).decode().splitlines()
            if not rows or len(set(rows)) != len(rows):
                print('empty or repeated',key)
            total += len(rows)
            for line in rows:
                c,x,y,w,h = map(float,line.split())
                a,b,r,d = x-w/2,y-h/2,x+w/2,y+h/2
                if not (c==0 and -1e-6<=a<r<=1.000001 and -1e-6<=b<d<=1.000001):
                    print('invalid',key,line)
                draw.rectangle((a*im.width,b*im.height,r*im.width,d*im.height),outline='lime')
            pos = i%6*150,i//6*120
            sheet.paste(im,pos)
            ImageDraw.Draw(sheet).text((pos[0],pos[1]+102),key)
        sheet.save(Path(path).stem+'.png')
        print(path,len(images),total)
print('unique photos',len(seen))
