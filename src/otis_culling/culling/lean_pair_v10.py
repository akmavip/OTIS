"""V10 direct, directional evidence. Unknown is not equivalent or different."""
from collections import OrderedDict
import os
from math import atan2,degrees,hypot,isfinite
import sqlite3
from time import perf_counter
import cv2
import numpy as np

from ..models.lean_subject_v10 import observed_view,compare_observed
from ..models.shoot_subject_v3 import SubjectProof
from ..models.face_identity import valid_box
from ..otis_profiles import raw_quality_nearby, raw_quality_revision_enabled
from ..sources.capture_timeline import clock_for
from ..workflows.reclassification_evidence import source_matches_saved, source_stat_matches_saved
from ..diagnostics import timing
from ..storage.v10_preview_store import V10PreviewStore,preview_key
from .shoot_background_v3 import BackgroundProof,SAME,extract_background,masked_agreement,_spread,_mask_center
from .shoot_selector_v3 import EditorialProof,_focus
from .shoot_selector_v2 import _base
from .scenes import has_deliverable_source
from .variants import family_digest,_vector_distance
from .lean_retrieval_v10 import canonical,check
from .table_toast import looks_like_table_toast


def valid_source(row):
    return (has_deliverable_source(row) and family_digest(row) is not None
            and not row.quality_evidence.get("merge_protected") and row.decision.override is None)


def _positive(agreement):
    return (agreement is not None and agreement["median"]>=.85 and agreement["p12"]>=.65
            and agreement["color"]<=24 and not agreement["unexplained"])


def near_capture(a, b):
    first, second = clock_for(a.asset), clock_for(b.asset)
    return (first is not None and second is not None and first[0] == second[0]
            and abs(first[1] - second[1]) <= 20)


def _table_surface_agrees(src, dst, transform):
    """Check texture and arrangement on the same visible lower-center surface."""
    h, w = src.mask.shape
    region = np.zeros((h, w), dtype=bool)
    region[int(.50*h):int(.89*h), int(.16*w):int(.84*w)] = True
    warped = cv2.warpAffine((dst.mask > 0).astype(np.float32), transform, (w, h)) >= 1.-1e-6
    support = region & (src.mask > 0) & warped
    if support.sum() < .45 * region.sum():
        return False
    aligned = cv2.warpAffine(dst.preview, transform, (w, h))
    agreement = _dense_agreement(src.preview, aligned, support)
    return (_positive(agreement) and agreement["median"] >= .94
            and agreement["p12"] >= .82 and agreement["color"] <= 15)


def _dense_agreement(a,b,support):
    """Independent smaller tiles when R3's 20px fully masked tiles abstain."""
    h,w=a.shape[:2]
    size=(round(200*w/max(h,w)),round(200*h/max(h,w)))
    a,b=(cv2.resize(im,size,interpolation=cv2.INTER_AREA) for im in (a,b))
    mask=cv2.resize(support.astype(np.float32),size,interpolation=cv2.INTER_AREA)>=1.-1e-6
    center = _mask_center(mask)
    if center is None:return None
    gray=[cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype(np.float32) for im in (a,b)]
    scores=[];bins=set();conflicts=0
    xmid, ymid = center
    for y in range(0,size[1]-11,12):
        for x in range(0,size[0]-11,12):
            roi=np.s_[y:y+12,x:x+12]
            if not mask[roi].all():continue
            p,q=gray[0][roi].ravel(),gray[1][roi].ravel()
            if min(p.std(),q.std())<7:continue
            c=float(np.corrcoef(p,q)[0,1])
            if not isfinite(c):continue
            scores.append(c)
            bins.add((x+6>xmid,y+6>ymid))
            if c<.53 and np.quantile(np.abs(p-q),.85)>55:conflicts+=1
    if len(scores)<8 or len(bins)<3:return None
    return dict(median=float(np.median(scores)),p12=float(np.quantile(scores,.12)),
                color=float(np.abs(a[mask].mean(axis=0)-b[mask].mean(axis=0)).max()),
                tiles=len(scores),spread=len(bins),unexplained=bool(conflicts),conflict=bool(conflicts))


@timing.timed("SHOOT_BACKGROUND_ORB")
def direct_geometry(first,second,cancel=None,*,nearby_people=False):
    """Ratio-filtered affine on the cached masked ORB features; same R3 bounds."""
    ids=(first.asset_id,second.asset_id)
    m={}
    def unknown(reason):return BackgroundProof(reason=reason,measurements=m,witness_ids=ids)
    check(cancel)
    try:
        neighbors=cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(first.descriptors,second.descriptors,k=2)
        best={}
        for pair in neighbors:
            if len(pair)!=2 or pair[0].distance>=.75*pair[1].distance:continue
            hit=pair[0]
            if hit.trainIdx not in best or hit.distance<best[hit.trainIdx].distance:best[hit.trainIdx]=hit
        matches=list(best.values())
        m["matches"]=len(matches)
        if len(matches)<(24 if nearby_people else 60):return unknown("FEATURE_SUPPORT")
        pa=np.float32([first.keypoints[x.queryIdx].pt for x in matches])
        pb=np.float32([second.keypoints[x.trainIdx].pt for x in matches])
        matrix,inliers=cv2.estimateAffinePartial2D(pa,pb,method=cv2.RANSAC,ransacReprojThreshold=3.)
        if matrix is None or inliers is None or not np.isfinite(matrix).all():return unknown("TRANSFORM_UNKNOWN")
        good=inliers.ravel().astype(bool);count=int(good.sum())
        scale=hypot(*matrix[:,0]);angle=degrees(atan2(matrix[1,0],matrix[0,0]))
        m.update(inliers=count,ratio=count/len(matches),scale=scale,angle=angle)
        near_support = (nearby_people and 24 <= count < 60 and m["ratio"] >= .70
                        and .80 <= scale <= 1.25 and abs(angle) <= 6)
        if (not near_support and count<60) or m["ratio"]<.35 or not .4<=scale<=2.5 or abs(angle)>30:
            return unknown("TRANSFORM_SUPPORT")
        delta=pa[good]@matrix[:,:2].T+matrix[:,2]-pb[good]
        rms=float(np.sqrt(np.mean(np.sum(delta**2,axis=1))))
        m["rms"]=rms
        if not isfinite(rms) or rms>3:return unknown("TRANSFORM_RESIDUAL")
        metrics=[]
        for src,dst,mat,points in ((first,second,matrix,pb[good]),
                                   (second,first,cv2.invertAffineTransform(matrix),pa[good])):
            check(cancel)
            size=(dst.preview.shape[1],dst.preview.shape[0])
            support=cv2.warpAffine(np.ones(src.mask.shape,np.float32),mat,size)>=1.-1e-6
            overlap=(cv2.warpAffine((src.mask>0).astype(np.float32),mat,size)>=1.-1e-6)&(dst.mask>0)
            ratio=float(overlap.sum()/np.count_nonzero(dst.mask))
            aligned=cv2.warpAffine(src.preview,mat,size)
            agreement=masked_agreement(aligned,dst.preview,overlap)
            dense=_dense_agreement(aligned,dst.preview,overlap) if agreement is None else None
            metrics.append(dict(overlap=ratio,frame_support=float(support.mean()),
                                point_spread=_spread(points,overlap),agreement=agreement,
                                dense_agreement=dense))
        m["directions"]=metrics
        if (min(v["overlap"] for v in metrics)<.20 or max(v["overlap"] for v in metrics)<.45
                or min(v["point_spread"] for v in metrics)<3):
            return unknown("OVERLAP_SUPPORT")
        # Missing texture is not contradictory. A replacement still requires
        # independent positive local support, not just geometry or DINO.
        if any(v["agreement"] is not None and not _positive(v["agreement"]) for v in metrics):
            return unknown("BACKGROUND_CONFLICT_OR_WEAK")
        both=all(_positive(v["agreement"]) for v in metrics)
        if near_support and (not both or rms>2 or any(v["overlap"]<.50 for v in metrics)):
            return unknown("NEARBY_GROUP_SUPPORT_WEAK")
        recovered=(count>=120 and m["ratio"]>=.40 and all(
            _positive(v["agreement"]) or (v["agreement"] is None and _positive(v["dense_agreement"]))
            for v in metrics))
        if not both and not recovered:return unknown("BACKGROUND_AGREEMENT_UNKNOWN")
        route = "V11_3_NEARBY" if near_support else "V10_MASKED" if both else "V10_DENSE_RECOVERY"
        return BackgroundProof(SAME,"DIRECT_MASKED_GEOMETRY",route,
                               m,tuple(tuple(float(x) for x in row) for row in matrix),ids)
    except (cv2.error,ValueError,TypeError,OverflowError,ZeroDivisionError):
        return unknown("GEOMETRY_UNAVAILABLE")


def _face_map(row):
    return {f.get("face_id"):f for f in row.face_evidence.get("face_observations",())}


def _mapped_box(box,first,second,matrix):
    x,y,w,h=box;sh,sw=first.preview.shape[:2];th,tw=second.preview.shape[:2]
    corners=np.array([[x*sw,y*sh],[(x+w)*sw,y*sh],[x*sw,(y+h)*sh],[(x+w)*sw,(y+h)*sh]])
    mapped=corners@matrix[:,:2].T+matrix[:,2]
    lo,hi=mapped.min(axis=0),mapped.max(axis=0)
    return (lo[0]/tw,lo[1]/th,(hi[0]-lo[0])/tw,(hi[1]-lo[1])/th)


def _roi_same(src,dst,mat,box):
    """Unmatched background/print detector region must actually match pixels."""
    if not valid_box(box):return False
    h,w=src.preview.shape[:2]
    x,y,bw,bh=box
    xa,ya=max(0,int(x*w)),max(0,int(y*h))
    xb,yb=min(w,int((x+bw)*w)),min(h,int((y+bh)*h))
    if min(xb-xa,yb-ya)<8:return False
    inv=cv2.invertAffineTransform(mat)
    aligned=cv2.warpAffine(dst.preview,inv,(w,h))
    support=cv2.warpAffine(np.ones(dst.mask.shape,np.float32),inv,(w,h))>=1.-1e-6
    region=np.s_[ya:yb,xa:xb]
    if not support[region].all():return False
    p,q=(cv2.cvtColor(im[region],cv2.COLOR_RGB2GRAY).astype(np.float32).ravel()
         for im in (src.preview,aligned))
    if min(p.std(),q.std())<7:return False
    return bool(np.corrcoef(p,q)[0,1]>=.90 and np.mean(np.abs(p-q))<=18)


class LeanPairEvidence:
    """One run ledger. Bounded feature cache, expensive pair budget, source checks."""
    def __init__(self,rows,settings,identity,budget,should_cancel=None,trace=None):
        self.rows={r.asset.asset_id:r for r in rows}
        self.settings=settings;self.identity=identity;self.budget=max(0,budget)
        self.cancel=should_cancel;self.trace=trace
        self.features=OrderedDict();self.geometry={};self.rosters={};self.views={}
        self.vectors={};self.sources={};self.editorial={};self.attempts=0
        # v11.13: a cache-only refilter replays the previews the fresh run measured (PD-01..PD-05).
        self.cached=identity is not None and bool(getattr(identity,"cached_only",False))
        self.validated=frozenset(getattr(identity,"validated_ids",()) or ()) if self.cached else frozenset()
        self.connection=getattr(identity,"connection",None) if identity is not None else None
        self.previews=V10PreviewStore(self.connection,create=False) if self.cached and self.connection is not None else None
        self.stored={};self.pending={};self.preview_stats=dict(hits=0,misses=0)
        # Round2 2A (default since owner gate-exception 2026-12-26):
        # ORB feature cache byte budget, auto min(384MiB, 5% available RAM);
        # low-RAM machines fall back to legacy 64 entries (0). Env overrides.
        # 2C: SFace collect prefetch futures.
        _orb_env=os.environ.get("OTIS_ORB_CACHE_BYTES")
        if _orb_env is None:
            try:
                import psutil as _psutil
                _avail=_psutil.virtual_memory().available
                self.orb_cache_bytes=min(384*1024*1024,_avail//20) if _avail>=512*1024*1024 else 0
            except Exception:
                self.orb_cache_bytes=0
        else:
            try:self.orb_cache_bytes=max(0,int(_orb_env))
            except ValueError:self.orb_cache_bytes=0
        self._prepared_features = {}
        self._prepared_geometry = {}
        self._window_stop = None
        self._feature_bytes={};self._feature_bytes_total=0
        self.orb_stats=dict(extracts=0,hits=0,evictions=0,peak_bytes=0,peak_entries=0)

    def source(self,row,*,refresh=False):
        k=row.asset.asset_id
        if self.cached:
            # Refilter trusts the sources it hashed itself this run; it never re-reads them.
            return bool(valid_source(row) and k in self.validated)
        if refresh or k not in self.sources:
            # Sources were full-hashed earlier this run (lane pre/post + final
            # pass); size+mtime catches a mid-run change without re-reading
            # every file again in the serial tail (owner 2026-12-25).
            self.sources[k]=valid_source(row) and source_stat_matches_saved(row)
        return self.sources[k]

    def stored_preview(self,row):
        k=row.asset.asset_id
        if k not in self.stored:
            def recover():
                load = getattr(self.identity, "analysis_preview", None)
                if load is None or not self.source(row):
                    return None
                png = load(row)
                metrics = getattr(self.identity, "replay_metrics", None)
                if png and metrics is not None:
                    metrics["v10_recovered"] = metrics.get("v10_recovered", 0) + 1
                return png

            data = self.previews.get(preview_key(row), on_absent=recover) if self.previews is not None else None
            self.preview_stats["hits" if data is not None else "misses"]+=1
            audit = getattr(self.identity, "replay_metrics", None)
            if audit is not None:
                counter = "v10_hits" if data is not None else "missing_v10"
                audit[counter] = audit.get(counter, 0) + 1
            self.stored[k]=data
        return self.stored[k]

    def replayable(self,row):
        return self.source(row) and self.stored_preview(row) is not None

    @staticmethod
    def _feature_size(feature):
        if feature is None:return 64
        total=1024+len(getattr(feature,"keypoints",()) or ())*64
        for name in ("preview","mask","descriptors"):
            array=getattr(feature,name,None)
            total+=int(getattr(array,"nbytes",0) or 0)
        return total

    def _nearby_people(self, first, second):
        return (raw_quality_nearby(self.settings)
                and 0 < first.face_count == second.face_count and near_capture(first, second))

    def _wait_prepared(self, future):
        from concurrent.futures import wait
        while not future.done():
            check(self.cancel)
            wait((future,), timeout=.05)
        check(self.cancel)
        return future.result()

    def prepare_backgrounds(self, pool, keys):
        """Prepare only pixels and geometry. All admissions and source checks stay serial."""
        from contextvars import copy_context
        from threading import Event

        # Only the coordinator may invoke the desktop cancellation/pause callback.
        stop = self._window_stop = Event()
        features = self._prepared_features

        def measure(key):
            a, b = key
            first, second = features[a], features[b]
            if first is None or second is None or stop.is_set():
                return None
            return direct_geometry(first, second, stop.is_set, nearby_people=nearby[key])

        pending = {}
        available = True
        try:
            for aid in dict.fromkeys(aid for key in keys for aid in key):
                if aid in self.features:
                    features[aid] = self.features[aid]
                else:
                    try:
                        pending[aid] = pool.submit(copy_context().run, extract_background, self.rows[aid])
                    except (RuntimeError, OSError):
                        available = False
                        break
            for aid, future in pending.items():
                features[aid] = self._wait_prepared(future)
        finally:
            for future in pending.values():
                future.cancel()
        if not available:
            return False

        nearby = {k: self._nearby_people(self.rows[k[0]], self.rows[k[1]]) for k in keys}
        for key in keys:
            try:
                self._prepared_geometry[key] = pool.submit(copy_context().run, measure, key)
            except (RuntimeError, OSError):
                # Retain the submitted prefix. Only the missing suffix runs inline.
                return False
        return True

    def clear_prepared(self):
        if self._window_stop is not None:
            self._window_stop.set()
            self._window_stop = None
        for future in self._prepared_geometry.values():
            future.cancel()
        self._prepared_features = {}
        self._prepared_geometry = {}

    def _pair_features(self, first, second):
        # Only compute two confirmed misses. SQLite, LRU and stats stay on the caller.
        if (self.cached and first.asset.asset_id not in self.features
                and second.asset.asset_id not in self.features):
            from concurrent.futures import ThreadPoolExecutor
            from contextvars import copy_context
            png = self.stored_preview(second)
            if png is not None:
                with ThreadPoolExecutor(max_workers=1, thread_name_prefix="otis-orb") as pool:
                    future = pool.submit(copy_context().run, extract_background, second, png=png)
                    return self.feature(first), self.feature(second, prepared=future)
        return self.feature(first), self.feature(second)

    def feature(self,row,*,prepared=None):
        k=row.asset.asset_id
        if k not in self.features:
            self.orb_stats["extracts"]+=1
            if prepared is not None:
                self.features[k]=prepared.result()
            elif self.cached:
                png=self.stored_preview(row)
                self.features[k]=extract_background(row,png=png) if png is not None else None
            else:
                self.features[k] = (self._prepared_features[k] if k in self._prepared_features
                                    else extract_background(row))
                key=preview_key(row) if self.connection is not None and row.thumbnail_png else None
                if key:self.pending[key]=row.thumbnail_png
            size=self._feature_size(self.features[k])
            self._feature_bytes[k]=size;self._feature_bytes_total+=size
            if self.orb_cache_bytes>0:
                while self._feature_bytes_total>self.orb_cache_bytes and len(self.features)>1:
                    old,_=self.features.popitem(last=False)
                    self._feature_bytes_total-=self._feature_bytes.pop(old,0)
                    self.orb_stats["evictions"]+=1
            elif len(self.features)>64:
                old,_=self.features.popitem(last=False)
                self._feature_bytes_total-=self._feature_bytes.pop(old,0)
                self.orb_stats["evictions"]+=1
            self.orb_stats["peak_bytes"]=max(self.orb_stats["peak_bytes"],self._feature_bytes_total)
            self.orb_stats["peak_entries"]=max(self.orb_stats["peak_entries"],len(self.features))
        else:
            self.orb_stats["hits"]+=1
        self.features.move_to_end(k)
        return self.features[k]

    def flush_previews(self):
        """Persist the previews this fresh run measured. A failure never fails selection."""
        start=perf_counter()
        stats=dict(mode="replay" if self.cached else "write" if self.connection is not None else "off",
                   stored=0,bytes=0,evicted=0,errors=0,**self.preview_stats)
        if stats["mode"]=="write" and self.pending:
            try:
                stats.update(V10PreviewStore(self.connection,create=True).put_many(self.pending))
            except sqlite3.Error:
                stats["errors"]=1
        self.pending={}
        stats["elapsed_ms"]=round((perf_counter()-start)*1000,2)
        stats.update(orb_cache_bytes=self.orb_cache_bytes,
                     orb_extracts=self.orb_stats["extracts"],orb_hits=self.orb_stats["hits"],
                     orb_evictions=self.orb_stats["evictions"],
                     orb_peak_bytes=self.orb_stats["peak_bytes"],
                     orb_peak_entries=self.orb_stats["peak_entries"])
        return stats

    def background_pair(self,a,b):
        key=canonical(a.asset.asset_id,b.asset.asset_id)
        if key in self.geometry:return self.geometry[key]
        check(self.cancel)
        # Fresh never asks for pixels beyond its pair budget.
        if self.cached and self.attempts >= self.budget:
            return BackgroundProof(reason="ORB_BUDGET", witness_ids=key)
        if self.identity is None or (self.cached and not all(self.replayable(r) for r in (a,b))):
            p=BackgroundProof(reason="FRESH_REQUIRED",witness_ids=key)
        elif not all(valid_source(r) for r in (a,b)):
            p=BackgroundProof(reason="SOURCE_UNVERIFIED",witness_ids=key)
        elif self.attempts>=self.budget:
            return BackgroundProof(reason="ORB_BUDGET",witness_ids=key)
        else:
            self.attempts+=1
            first,second=self._pair_features(self.rows[key[0]], self.rows[key[1]])
            if first is None or second is None:
                p = BackgroundProof(reason="BACKGROUND_FEATURES_MISSING", witness_ids=key)
            elif key in self._prepared_geometry:
                p = self._wait_prepared(self._prepared_geometry[key])
            else:
                p = direct_geometry(first, second, self.cancel, nearby_people=self._nearby_people(a, b))
            if p.state==SAME and not all(self.source(r) for r in (a,b)):
                p=BackgroundProof(reason="SOURCE_UNVERIFIED",witness_ids=key)
        self.geometry[key]=p
        if self.trace:self.trace.pair_once("BACKGROUND_PAIR_EVIDENCE",key,state=p.state,reason=p.reason,route=p.route,measurements=p.measurements)
        return p

    def subject_view(self,row):
        k=row.asset.asset_id
        if k not in self.views:self.views[k]=observed_view(row)
        return self.views[k]

    def collect(self, row, future=None):
        k = row.asset.asset_id
        if k not in self.vectors:
            with timing.scoped_fields(asset_id=k):
                if future is not None:
                    self.vectors[k] = self.identity.resolve(future)
                else:
                    self.vectors[k] = self.identity.collect(
                        row, requested_face_ids=self.subject_view(row).observed_faces,
                        compatible_media=True) if self.source(row) else {}
        return self.vectors[k]

    def subject_pair(self,a,b):
        key=canonical(a.asset.asset_id,b.asset.asset_id)
        if key in self.rosters:return self.rosters[key]
        bg=self.background_pair(a,b)
        if bg.state!=SAME:return SubjectProof(witnesses=key,reason=bg.reason)
        first,second=(self.rows[k] for k in key)
        v1,v2=self.subject_view(first),self.subject_view(second)
        f1,f2=self.feature(first),self.feature(second)
        mat=np.asarray(bg.transform,dtype=np.float64)
        def same_nonmaterial(side,fid):
            src,dst,ms,record=(f1,f2,mat,first) if side==0 else (f2,f1,cv2.invertAffineTransform(mat),second)
            # An unknown region in the intended roster remains protected.
            return _roi_same(src,dst,ms,_face_map(record).get(fid,{}).get("face_region"))
        # Only overlap work required by this confirmed pair. Never queue
        # speculative decodes for rejected backgrounds or cached rosters.
        future = None
        can_overlap = getattr(self.identity, "can_overlap", None)
        if (can_overlap and not self.cached and not any(k in self.vectors for k in key)
                and v1.observed_faces and v2.observed_faces
                and can_overlap(first, second) and self.source(second)):
            with timing.scoped_fields(asset_id=key[1]):
                future = self.identity.prefetch(second, requested_face_ids=v2.observed_faces,
                                                compatible_media=True)
                if future is not None:
                    timing.mark("SFACE_PAIR_OVERLAP")
        p=compare_observed(v1,v2,self.collect(first),self.collect(second, future),same_nonmaterial=same_nonmaterial)
        self.rosters[key]=p
        if self.trace:self.trace.pair_once("ROSTER_PAIR_EVIDENCE",key,state=p.state,reason=p.reason,
            matched_count=len(p.matched_ids),observed_count=[len(v1.observed_faces),len(v2.observed_faces)],
            intended_count=[len(v1.intended_ids),len(v2.intended_ids)],count_state=p.count_state,physical_route=p.physical_route)
        return p

    def editorial_pair(self,a,b):
        check(self.cancel)
        key=(a.asset.asset_id,b.asset.asset_id)
        if key in self.editorial:return self.editorial[key]
        p=self._editorial(a,b)
        if p.reason!="ORB_BUDGET":self.editorial[key]=p
        if self.trace:self.trace.pair_once("CONTENT_EVIDENCE",key,directional=True,state=p.state,reason=p.reason,
                                          route=p.content_basis,measurements=p.measurements)
        return p

    def _editorial(self,a,b):
        key=(a.asset.asset_id,b.asset.asset_id)
        def result(reason,state="UNKNOWN",basis="UNKNOWN",measurements=None):
            return EditorialProof(state,reason,basis,key,measurements or {})
        bg=self.background_pair(a,b)
        if bg.state!=SAME:return result(bg.reason)
        subject=self.subject_pair(a,b)
        if subject.state not in {"COMPLETE_OBSERVED","STATIC_OBSERVED"}:return result(subject.reason)
        qa,qb=a.quality_evidence,b.quality_evidence
        if any(r.quality_evidence.get("edge_regions") or "EDGE_INTRUDER" in r.decision.issues
               or r.quality_evidence.get("burst_v3",{}).get("review_conflict")
               or r.quality_evidence.get("subject_context",{}).get("coordinated_motion") for r in (a,b)):
            return result("MATERIAL_CONTENT_OR_EDGE_PROTECTED")
        va,vb=self.subject_view(a),self.subject_view(b)
        if not va.static:
            if _focus(a,va) is None or _focus(b,vb) is None:return result("QUALITY_UNCOMPARABLE")
            if qa.get("effective_scene_intent")!=qb.get("effective_scene_intent"):
                return result("INTENT_CONTENT_BOUNDARY","PROTECTED_DISTINCT")
            if qa.get("effective_scene_intent") not in {"NATURAL","GROUP","PORTRAIT"}:
                return result("INTENT_UNVERIFIED")
        src,dst=self.feature(a),self.feature(b)
        mat=np.asarray(bg.transform,dtype=np.float64)
        if key!=canonical(*key):mat=cv2.invertAffineTransform(mat)
        inv=cv2.invertAffineTransform(mat)
        new_raw = raw_quality_nearby(self.settings)
        if new_raw and max(a.face_count,b.face_count) >= 8:
            toast_a, toast_b = looks_like_table_toast(a), looks_like_table_toast(b)
            if (toast_a or toast_b) and not (toast_a and toast_b and near_capture(a,b)
                    and _table_surface_agrees(src,dst,inv) and _table_surface_agrees(dst,src,mat)):
                return result("TABLE_SURFACE_UNVERIFIED")
        h,w=src.preview.shape[:2]
        support=cv2.warpAffine(np.ones(dst.mask.shape,np.uint8),inv,(w,h),flags=cv2.INTER_NEAREST)>0
        # Remove only reprojection-sized outer slivers, not whole textured tiles.
        lost=~support
        core=lost.copy()
        core[:3,:]=False;core[-3:,:]=False;core[:,:3]=False;core[:,-3:]=False
        # A wider image can substitute for a closer one if its content is
        # directly covered; never infer that an unseen material crop is safe.
        if core.any():
            gray=cv2.cvtColor(src.preview,cv2.COLOR_RGB2GRAY)
            if (core&(src.mask==0)).any() or (core.mean()>.01 and gray[core].std()>=7):
                return result("MATERIAL_SOURCE_CROP","PROTECTED_DISTINCT")
        # Background + same identity does not prove unchanged story/props.
        # Independently compare the aligned non-face content using the existing
        # local texture/conflict thresholds; unknown or unexplained content holds.
        aligned=cv2.warpAffine(dst.preview,inv,(w,h))
        content_support=support.copy()
        for row,transform,first,second in ((a,None,src,dst),(b,inv,dst,src)):
            for face in _face_map(row).values():
                box=face.get("face_region")
                if not valid_box(box):return result("CONTENT_FACE_REGION_UNKNOWN")
                if transform is not None:box=_mapped_box(box,first,second,transform)
                x,y,bw,bh=box
                content_support[max(0,int(y*h)-4):min(h,int((y+bh)*h)+4),
                                max(0,int(x*w)-4):min(w,int((x+bw)*w)+4)]=False
        content=masked_agreement(src.preview,aligned,content_support)
        if content is None:content=_dense_agreement(src.preview,aligned,content_support)
        if not _positive(content):
            return result("UNEXPLAINED_LOCAL_CONTENT")
        if va.static:
            if core.mean()>.01 or any(not _positive(v.get("agreement") or v.get("dense_agreement")) for v in bg.measurements.get("directions",())):
                return result("STATIC_CONTENT_UNVERIFIED")
            return result("DIRECT_STATIC_ALTERNATIVE","ALTERNATIVE","V10_STATIC",{"crop":float(lost.mean())})
        # Directional subject coverage: no lost intended face. Distinct
        # participant/ritual stays protected. Ordinary pose is not a veto.
        fa,fb=_face_map(a),_face_map(b)
        matches=dict(subject.matched_ids)
        if key!=canonical(*key):matches={y:x for x,y in matches.items()}
        from .shoot_evidence_v2 import _linked
        posed=qa.get("effective_scene_intent") in {"GROUP","PORTRAIT"} or all(
            any(f.get("head_direction")=="FRONT" and f.get("eye_gaze")=="CAMERA"
                for f in _face_map(r).values() if f.get("face_id") in view.intended_ids)
            for r,view in ((a,va),(b,vb)))
        for x in va.intended_ids:
            y=matches.get(x)
            if y not in vb.intended_ids:return result("SUBJECT_COVERAGE_UNKNOWN")
            box=fa[x].get("face_region")
            expected=fb[y].get("face_region")
            if not valid_box(box) or not valid_box(expected):return result("SUBJECT_REGION_UNKNOWN")
            mapped=_mapped_box(box,src,dst,mat)
            if mapped[0]+mapped[2]<=0 or mapped[1]+mapped[3]<=0 or mapped[0]>=1 or mapped[1]>=1:
                return result("SOURCE_SUBJECT_CROP","PROTECTED_DISTINCT")
            p,q=_linked(a,x),_linked(b,y)
            if len(p) == len(q) == 1 and ("hand_state" in p[0] or "hand_state" in q[0]):
                from .variants import action_conflict
                conflict = action_conflict(p[0], q[0])
                if conflict:
                    return result("ACTION_UNMEASURED" if conflict.endswith("unresolved")
                                  else "POSSIBLE_RITUAL_ACTION", "PROTECTED_DISTINCT",
                                  measurements={"region": conflict, "face_id": x})
            if not posed:
                if len(p)!=1 or len(q)!=1:return result("ACTION_UNMEASURED")
                changes=[_vector_distance(p[0].get("pose",{}).get(j),q[0].get("pose",{}).get(j))
                         for j in ("11","12","13","14","15","16","23","24")]
                if any(v is None or v>.65 for v in changes):
                    return result("POSSIBLE_RITUAL_ACTION","PROTECTED_DISTINCT")
        focus = [_focus(a,va), _focus(b,vb)]
        if bg.route == "V11_3_NEARBY" and not 0 < focus[0] < focus[1]:
            return result("REPLACEMENT_QUALITY_HOLD")
        return result("DIRECT_EDITORIAL_ALTERNATIVE","ALTERNATIVE","V10_OBSERVED",
                      {"crop":float(lost.mean()),"focus":focus})
