"""Small deterministic contracts only; no images, model inference or Qt."""
import sqlite3
import unittest
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from otis_culling.core import CullingSettings, PhotoAsset
from otis_culling.domain.settings import DELIVERY_DEFAULTS, SettingsValidationError, validate_decision_policy
from otis_culling.otis_profiles import ProfileStore, factory_snapshot, delivery_enabled, delivery_options
from otis_culling.sources.capture_timeline import capture_clock, chronological_runs
from otis_culling.storage.identity_cache import IdentityCache, identity_key, normalize_vector
from otis_culling.models.face_identity import SFaceAdapter, valid_box


class G1Contracts(unittest.TestCase):
    def test_settings(self):
        with sqlite3.connect(":memory:", isolation_level=None) as db:
            store = ProfileStore(db, CullingSettings())
            self.assertEqual(store.default(), ("otis", "automatic"))
            fresh=store.snapshot("otis", "less_review")
            self.assertEqual(delivery_options(fresh), DELIVERY_DEFAULTS)
            validate_decision_policy(fresh)
            self.assertTrue(delivery_enabled(CullingSettings(workflow_version=3,decision_policy=fresh)))
            old=deepcopy(fresh)
            old.pop("delivery_context_version"); old.pop("delivery_options")
            self.assertIsNone(delivery_options(old))
            self.assertFalse(delivery_enabled(CullingSettings(workflow_version=3,decision_policy=old)))
            self.assertIsNone(delivery_options(store.snapshot("otis","automatic")))
            bad=deepcopy(fresh); bad["delivery_options"]["duo_cap"]=5
            with self.assertRaises(SettingsValidationError):
                validate_decision_policy(bad)
            fresh["delivery_options"]["solo_cap"]=7
            fresh["delivery_options"]["enabled"]=False
            store.save_factory_delivery(fresh)
            self.assertEqual(store.snapshot("otis","less_review")["delivery_options"],fresh["delivery_options"])
            self.assertFalse(delivery_enabled(CullingSettings(workflow_version=3,decision_policy=fresh)))
            self.assertEqual(factory_snapshot("less_review")["delivery_options"], DELIVERY_DEFAULTS)
            custom=store.save(fresh,"custom",copy=True)
            self.assertIsNone(delivery_options(store.snapshot(custom,"less_review")))

    def test_clock(self):
        data={36867:"2026:01:01 10:00:00",37521:"123",42033:"camera1"}
        local=capture_clock({},data)
        self.assertEqual(local["kind"],"LOCAL")
        utc=capture_clock({},dict(data, **{} ) | {36881:"+07:00"})
        self.assertEqual(utc["kind"],"UTC")
        self.assertAlmostEqual(local["seconds"]-utc["seconds"],25200)
        self.assertIsNone(capture_clock({}, {36867:data[36867]}))
        self.assertIsNone(capture_clock({},data | {36881:"bad"}))
        def row(key, clock):
            a=PhotoAsset(key,Path("fixture")/(key+".jpg"),Path("fixture"),key,capture_clock=clock)
            return SimpleNamespace(asset=a)
        first=row("a",local | {"sequence":1})
        second=row("b",local | {"seconds":local["seconds"]+1,"sequence":2})
        third=row("c",None)
        runs=list(chronological_runs([third,second,first]))
        self.assertEqual([[r.asset.asset_id for _,r in run] for run in runs],[["a","b"],["c"]])
        self.assertEqual(len(list(chronological_runs([first,row("d",local)]))),2)

    def test_identity_cache(self):
        self.assertIsNone(normalize_vector([0]*128))
        self.assertIsNone(normalize_vector([1]*127))
        self.assertIsNone(normalize_vector([float("nan")]*128))
        box=[.1,.2,.3,.4]
        self.assertTrue(valid_box(box))
        self.assertFalse(valid_box([0,0,2,2]))
        key=identity_key("a"*64,"scope","face-0",box)
        self.assertNotEqual(key,identity_key("a"*64,"scope","face-1",box))
        self.assertNotEqual(key,identity_key("a"*64,"scope","face-0",box,preprocess="other"))
        with sqlite3.connect(":memory:",isolation_level=None) as db:
            cache=IdentityCache(db)
            cache.put_many({key:np.ones(128)})
            self.assertAlmostEqual(float(np.linalg.norm(cache.get(key))),1.,places=6)
            db.execute("UPDATE face_identity_v9_v1 SET vector=?", (b"bad",))
            self.assertIsNone(cache.get(key))
        self.assertIsNotNone(SFaceAdapter(Path("nonexistent-fixture")).failure)


if __name__ == "__main__":
    unittest.main()
