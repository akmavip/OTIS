"""G7: bounded preview decode, cancellation and native shell lifetime."""
from hashlib import sha256
from io import BytesIO
from types import SimpleNamespace

from PIL import Image, ImageCms, JpegImagePlugin
from PySide6.QtCore import Qt
from otis_culling.app import MainWindow
from otis_culling.media.thumbnail_cache import ThumbnailCache
from otis_culling.media.thumbnail_service import ThumbnailService


def test_large_jpeg_preview_uses_scaled_decode_preserving_icc_orientation(tmp_path, monkeypatch):
    path=tmp_path/"large.jpg"
    profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    exif=Image.Exif()
    exif[274]=6
    with Image.new("RGB",(8192,4096),(180,90,40)) as image:
        image.save(path,icc_profile=profile,exif=exif,quality=90)
    digest=sha256(path.read_bytes()).hexdigest()
    decoded=[]
    original=JpegImagePlugin.JpegImageFile.load
    def track(image,*args,**kwargs):
        decoded.append(image.size)
        return original(image,*args,**kwargs)
    monkeypatch.setattr(JpegImagePlugin.JpegImageFile,"load",track)
    cache=ThumbnailCache(tmp_path/"cache")
    service=ThumbnailService(cache)
    asset=SimpleNamespace(asset_id="large",path=path)
    result=service.get(asset,size=512)
    assert result.png and decoded
    assert max(w*h for w,h in decoded)<=2_097_152, decoded
    assert result.key.exif_orientation==6 and result.key.icc_hash==sha256(profile).hexdigest()
    with Image.open(BytesIO(result.png)) as output:
        assert output.size==(256,512)
        rgb=output.getpixel((128,256))
        assert all(abs(a-b)<8 for a,b in zip(rgb,(180,90,40)))
    assert sha256(path.read_bytes()).hexdigest()==digest
    assert service.get(asset,size=512).cache_hit


def test_cancel_after_decode_never_publishes_thumbnail(tmp_path,monkeypatch):
    path=tmp_path/"a.jpg"
    Image.new("RGB",(800,600),"red").save(path)
    token=SimpleNamespace(cancelled=False)
    token.is_cancelled=lambda:token.cancelled
    original=Image.Image.save
    def after_save(image,*a,**kw):
        result=original(image,*a,**kw)
        if kw.get("format")=="PNG":
            token.cancelled=True
        return result
    monkeypatch.setattr(Image.Image,"save",after_save)
    cache=ThumbnailCache(tmp_path/"cache")
    result=ThumbnailService(cache).get(SimpleNamespace(asset_id="a",path=path),cancel=token)
    assert result.diagnostic=="CANCELLED" and not result.png
    assert cache.memory_bytes==0
    assert not list(cache.root.iterdir())


def test_closed_shell_does_not_schedule_native_widget_callbacks(qtbot,tmp_path):
    w=MainWindow(tmp_path/"state",workflow_version=3)
    qtbot.addWidget(w)
    w.show()
    shell=w._shell_state
    w.cancel_button.setEnabled(True)
    w.pause_button.setEnabled(True)
    qtbot.waitUntil(lambda:w.cancel_button.isVisible() and w.pause_button.isVisible())
    w.close()
    qtbot.waitUntil(lambda:w._review_history_closed)
    shell.schedule()
    assert not shell.timer.isActive()
    assert not shell._state_timer.isActive()
    assert not w.otis_actions.gate_timer.isActive()
    assert not w.otis_actions.model_update.isActive()
