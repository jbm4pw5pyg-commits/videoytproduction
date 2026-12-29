"""Composite animated atmospheric perspective through the opening shot's window."""
import argparse
import re
from pathlib import Path

import numpy as np
from PIL import Image

FPS=24


def texture(width,height,seed):
    rng=np.random.default_rng(seed)
    field=np.zeros((height,width),np.float32)
    for sx,sy,weight in ((9,6,.46),(25,12,.28),(49,19,.17),(109,36,.09)):
        node=Image.fromarray((rng.random((sy,sx))*255).astype(np.uint8))
        field+=np.asarray(node.resize((width,height),Image.Resampling.BICUBIC))*weight/255
    return field


def paint(source,destination,fog):
    with Image.open(source) as image:
        pixels=np.asarray(image.convert('RGB'),dtype=np.float32)/255
    height,width,_=pixels.shape
    yy,xx=np.mgrid[:height,:width].astype(np.float32)
    xn,yn=xx/width,yy/height
    n=int(re.search(r'(\d+)$',source.stem)[1])
    t=(n-1)/FPS
    # Warm wood and wall stay foreground. The band lives in the valley, above the sill.
    cool=np.clip((pixels[:,:,1]-pixels[:,:,0]+.012)*28,0,1)
    window=np.clip((xn-.18)*12,0,1)*np.clip((.85-xn)*16,0,1)
    height_field=.569+.058*xn+.014*np.sin(6*xn)
    advected=np.roll(fog,round(t*13),axis=1)
    patch=np.clip((advected-.33)*2.65,0,1)
    bank=np.exp(-((yn-height_field-(advected-.5)*.036)/.054)**2)
    reveal=np.clip((t-1.6)/2.05,0,1)
    ramp=reveal*reveal*(3-2*reveal)
    alpha=(cool*window*patch*bank*ramp*.51)[:,:,None]
    result=pixels*(1-alpha)+np.array([.50,.62,.65],dtype=np.float32)*alpha
    # A thin cool lift above the mist provides night visibility without a day-for-night look.
    veil=np.clip((.8-yn)*.085,0,.065)*cool*window
    result=result*(1-veil[:,:,None])+np.array([.21,.29,.36],dtype=np.float32)*veil[:,:,None]
    Image.fromarray((np.clip(result,0,1)*255+.5).astype(np.uint8)).save(destination)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('destination',type=Path)
    a=parser.parse_args()
    files=sorted(a.source.glob('*.png'))
    if not files:
        parser.error('No rendered frames found')
    a.destination.mkdir(parents=True,exist_ok=True)
    with Image.open(files[0]) as image:
        fog=texture(*image.size,198601)
    for p in files:
        paint(p,a.destination/p.name,fog)


if __name__=='__main__':
    main()
