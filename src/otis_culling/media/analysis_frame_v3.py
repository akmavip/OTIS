"""One asset's lazy, compatible upright full JPEG. Never persisted."""
from __future__ import annotations

from PIL import Image

from ..sources.fingerprints import FingerprintCancelled, capture_source_fingerprints
from ..diagnostics import timing


class FrameLease:
    def __init__(self,source_key,preview,full_loader,*,should_cancel=None):
        self.path,self.fingerprint=source_key
        self.preview=preview
        self.loader=full_loader
        self.cancel=should_cancel
        self.full=None
        self.attempted=False
        self.closed=False
        self.reused=0

    def get(self,path):
        if self.closed or path!=self.path or path.suffix.lower() not in {".jpg",".jpeg"}:
            return None
        if self.cancel and self.cancel():
            raise FingerprintCancelled()
        if self.attempted:
            if self.full is not None:
                self.reused+=1
            return self.full
        self.attempted=True
        try:
            with Image.open(path) as im:
                if im.format!="JPEG" or im.width*im.height>80_000_000:
                    return None
            before=capture_source_fingerprints((path,),self.cancel).get(str(path))
            if before!=self.fingerprint:
                return None
            full=self.loader(path,max_side=0)
            after=capture_source_fingerprints((path,),self.cancel).get(str(path))
            if before!=after:
                return None
            full.setflags(write=False)
            self.full=full
            return self.full
        except (OSError,ValueError,RuntimeError,MemoryError,Image.DecompressionBombError):
            return None

    def face_source(self,path,preview):
        try:
            with Image.open(path) as im:
                if im.format!="JPEG":
                    return None,False
                if im.width*im.height>80_000_000 or max(im.size)<=max(preview.shape[:2]):
                    return None,True
            full=self.get(path)
            return (Image.fromarray(full),True) if full is not None else (None,False)
        except (OSError,ValueError,RuntimeError,MemoryError,Image.DecompressionBombError):
            return None,False

    def close(self):
        if not self.closed:
            timing.mark("R3_FULL_DECODE",attempted=self.attempted,reuse=self.reused,
                        bytes=self.full.nbytes if self.full is not None else 0)
            self.full=None
            self.preview=None
            self.closed=True
