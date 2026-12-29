"""Filter rendered PNG sequences with the official Open Image Denoise CPU library."""
import argparse
import ctypes as c
from pathlib import Path

import numpy as np
from PIL import Image


class Denoiser:
    def __init__(self, path):
        self.lib=c.CDLL(str(path.resolve()))
        pointer, integer, size=c.c_void_p,c.c_int,c.c_size_t
        self.new_device=self.function('oidnNewDevice',pointer,integer)
        self.device_int=self.function('oidnSetDeviceInt',None,pointer,c.c_char_p,integer)
        self.commit_device=self.function('oidnCommitDevice',None,pointer)
        self.release_device=self.function('oidnReleaseDevice',None,pointer)
        self.error=self.function('oidnGetDeviceError',integer,pointer,c.POINTER(c.c_char_p))
        self.new_filter=self.function('oidnNewFilter',pointer,pointer,c.c_char_p)
        self.set_image=self.function('oidnSetSharedFilterImage',None,pointer,c.c_char_p,
                                     pointer,integer,size,size,size,size,size)
        self.set_bool=self.function('oidnSetFilterBool',None,pointer,c.c_char_p,c.c_bool)
        self.commit_filter=self.function('oidnCommitFilter',None,pointer)
        self.execute_filter=self.function('oidnExecuteFilter',None,pointer)
        self.release_filter=self.function('oidnReleaseFilter',None,pointer)
        self.device=self.new_device(1)  # OIDN_DEVICE_TYPE_CPU
        self.device_int(self.device,b'numThreads',2)
        self.commit_device(self.device)
        self.check()

    def function(self,name,result,*args):
        f=getattr(self.lib,name)
        f.argtypes=args
        f.restype=result
        return f

    def check(self):
        message=c.c_char_p()
        if self.error(self.device,c.byref(message)):
            raise RuntimeError(message.value.decode() if message.value else 'Open Image Denoise failed')

    def frame(self,source,destination):
        with Image.open(source) as image:
            color=np.asarray(image.convert('RGB'),dtype=np.float32)/255
        height,width,_=color.shape
        output=np.empty_like(color)
        filt=self.new_filter(self.device,b'RT')
        try:
            for name,array in ((b'color',color),(b'output',output)):
                self.set_image(filt,name,array.ctypes.data,3,width,height,0,0,0)
            self.set_bool(filt,b'hdr',False)
            self.set_bool(filt,b'srgb',True)
            self.commit_filter(filt)
            self.execute_filter(filt)
            self.check()
        finally:
            self.release_filter(filt)
        Image.fromarray((np.clip(output,0,1)*255+.5).astype(np.uint8)).save(destination)

    def close(self):
        self.release_device(self.device)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('images',type=Path,nargs='+')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    denoiser=Denoiser(args.library)
    try:
        for i,path in enumerate(args.images,1):
            denoiser.frame(path,args.output/path.name)
            if i%10==0 or i==len(args.images):
                print(f'Denoised {i}/{len(args.images)}',flush=True)
    finally:
        denoiser.close()


if __name__=='__main__':
    main()
