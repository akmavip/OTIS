# 03 — Baseline và evidence nghiệm thu (read-only)
Nguồn: %LOCALAPPDATA%/OTIS_CULLING/sessions-v3.db, run_photo_snapshots, diagnostics/v9-<trace>.jsonl/.face.jsonl; query_only + mode=ro. Các phép tính trước đây từ snapshot và vector DB, không model inference/album replay. Fresh token chỉ liên kết run, không xóa cache. 01/12/2026 authoring xác nhận latest run + summary.
Repo HEAD 0f70186bda99ead677a6e9353620ecf11124c992; actual source R2.1 commit 11f3f0c232a36911904bb17ce8313000ba40b840; dist/dev-candidate-11f3f0c232a3-24695-16273/OTIS_CULLING.exe, SHA256 3177363285c06af54c640db6127685bef2eb7c2fe90a53a977db5eaeb012e18f. Prior build receipt build/r21-dev-11f3f0c/artifact-verification.json, exit0 167.219s, 12 shared model files, PE AMD64; source/EXE != later docs commit.

| Run | Run ID / trace ID | Build | Counts, wall / finalize |
|---|---|---|---|
| H3 V9 V1 30/11 23:46 | [private-id] / [private-id] | historical V1 | 442/0/402 auto, one manual reject sample_115 =>441/0/403; 1905.348s/258.672s; 9 automatic drops |
| H5 R2 01/12 07:17 | [private-id] / [private-id] | 03c47f69815e00f664c2f28c8795e302a74b7579 | 451/0/393; 1897.257s/314.737s; 0 drop |
| H6 R2.1 01/12 08:55 | [private-id] / [private-id] | 11f3f0c + SHA above | 451/0/393; 1875.035s/218.702s; selector 72.352s; 0 drop |

Same source -002/1 ([private-album]), 844 logical JPG+RAW, fresh true force_cold true resume_cached false, workflow3 factory less_review policy1 variant0 recipe1 NATURAL 844/844, learn false, cap1/2/1/1 gap30 span180. H5/H6 identical IDs/source families/time/phash/facecount/eye/sharpness and 844/844 final action+reason. H6 cache fresh token [private-id], raw844/DINO group vectors523/SFace571. No exact 121 pair list persisted.

| Root evidence H5→H6 | Interpretation / task |
|---|---|
| episodes110/110, singleton18/18, valid841; contexts822→772, observed41, unverified771 | Episode unchanged; H6 context more observation, no actual drop. T33/T35 |
| ORB278→272, H6 direct121/partial121/content_coverage0; budget236→167 reason calls | Same backdrop possible, exact geometry/content overstrict, 6 ORB incompatible with direct comparisons for >4 rows. T32 |
| H6 351 cheap holds; OBSERVED_ROSTER_UNRESOLVED243, COUNT_MISMATCH77, ROLE/roster resolution holds228, verified live observations4 | Counters overlap, not unique photos. Background currently skipped by face gate. T34 |
| 2,793 face obs: VALID2409, UNKNOWN384, FRONT1488/SIDE585/UNKNOWN360/None345/DOWN15; 1,256 front/clear/valid; HIGH BODY_HEAD_LINK679, 4 verified live | No stationary/side assumption. Observed complete route separate. |
| source checks558→176; SFace calls2102→756; new vectors1501→571; fallback221→88 | R2.1 performance benefit preserve; coverage not improved. |
| Selector 168.513→72.352s; finalize314.737→218.702s; overall1897.257→1875.035s | Real wall vs nested stage sums; not promise R3. |

## W01–W09 owner-confirmed pairs
Values from H6 saved DINO 4 region cosine mean and H3 SFace saved vector cosine; source identities checked in prior diagnosis. Not ORB logs. All same respective episode, 8/9 same legacy scene; all different legacy sets. H3 chose right representative; H6 keeps both. Only W02 both vectors present in H6 identity cache; no arbitrary identity assumption on missing. Existing threshold .64 margin .09; single-face cosine is not proof of liveness.

| ID | A → B (DSC...JPG) | dt s | same old scene | DINO mean | H3 SFace | frame mean/tail/peak | V1 old reason |
|---|---|---:|---|---:|---:|---|---|
| W01 | sample_097 → sample_098 | 9.343 | yes | .955 | .7382 | 24.54/159.31/190 | SMALL_POSE_VARIANT |
| W02 | sample_077 → sample_099 | 8.508 | yes | .968 | .9351 | 14.20/102.54/164 | SMALL_POSE_VARIANT |
| W03 | sample_100 → sample_099 | 23.406 | yes | .929 | .7692 | 29.95/180.54/193 | DELIVERY_BUDGET |
| W04 | sample_101 → sample_102 | 12.277 | yes | .873 | .9138 | 30.29/163.00/200 | SMALL_POSE_VARIANT |
| W05 | sample_014 → sample_103 | 10.696 | yes | .966 | .8974 | 17.86/145.00/185 | SMALL_POSE_VARIANT |
| W06 | sample_078 → sample_104 | 3.920 | yes | .967 | .8362 | 16.31/140.77/179 | SMALL_POSE_VARIANT |
| W07 | sample_105 → sample_106 | 16.149 | no | missing | .9033 | 25.08/178.00/205 | DELIVERY_BUDGET |
| W08 | sample_107 → sample_108 | 7.741 | yes | missing | .8032 | 11.59/117.31/184 | DELIVERY_BUDGET |
| W09 | sample_109 → sample_110 | 4.993 | yes | .976 | .6717 | 13.63/125.77/183 | SMALL_POSE_VARIANT |

R2.1 _strict_frame <=1.4/6/12, all 9 fail; variants.compare_variants originally for exact/near duplicate with people 4/19/42 or no people 1.4/6/12 plus source detail. Owner label = membership same background/subject for each pair, not global one group or necessarily original right survivor. W02 H6 SFace .9351 and DINO .968, no definitive pair-specific ORB evidence. W04 DINO min .713; cannot rely DINO-only. W07 crosses scene_id. Required log: exact IDs mapping, background, roster, content and selection; if fail explain exact missing stage.

## K4 and E42
K4 21 rows in existing episode #7, span144.244 max gap24.007, 7 legacy scene IDs, all facecount1:
sample_076,sample_141,sample_059,sample_053,sample_114,sample_054,sample_055,sample_117,sample_142,sample_015,sample_050,sample_143,sample_144,sample_118,sample_145,sample_119,sample_146,sample_147,sample_120,sample_148,sample_116.
H6 keeps sample_053,sample_114 (fallback),sample_117,sample_015,sample_118,sample_119,sample_120; others reject. All 7 old SFace vectors, 21/21 cos>=.64 (min .795, max .957), PRIMARY/HIGH/BODY_HEAD_LINK 7/7. Heads 4 UNKNOWN,2 SIDE,1 FRONT; complete upper joints only 1/7; 0/21 strict_frame; 4/21 _visual. sample_053–sample_114 dt1.552, SFace .9575, frame6.79/60.08/88. sample_118–sample_120 dt40.774 with intermediate rows, SFace .8442, DINO .962; separate old scene. Goal 1–2 only if safe content/representative proof; no filename special case. If fallback cannot be closed, protect.
E42 existing episode #79, 42 rows, span178.279s/max gap22.205, 22 keep/20 reject, 12 legacy scenes, facecount1–10. Members DSC...: sample_149,sample_150,sample_151,sample_152,sample_153,sample_154,sample_155,sample_156,sample_157,sample_158,sample_159,sample_160,sample_161,sample_162,sample_163,sample_164,sample_165,sample_166,sample_167,sample_168,sample_169,sample_170,sample_171,sample_172,sample_173,sample_174,sample_175,sample_176,sample_177,sample_178,sample_179,sample_180,sample_181,sample_182,sample_183,sample_184,sample_185,sample_186,sample_187,sample_079,sample_188,sample_189. Check multiple subject groups, do not assert one same background or real person count from detector.
Episode frozen: sample_138 BLUR faces9, sample_139 keep face1, sample_140 EYES_CLOSED faces8; pose UNKNOWN, _valid false. Relax-only offline sim 844/108/17 deliberately excluded. Single near pairs and reconnect E01–03 not R3 acceptance, do not implement.

## Performance and previous regression
H6 ASSET_DONE inference844 total1557.820s; thirds mean1382.52/1958.14/2195.37ms. FACE_STACK441.697s; FACE_DETAIL342.637s (127.15/410.89/678.89ms thirds); POSE_HAND_STACK210.095s, pose37.939s, hand82.038s, source high-resolution attempted633/844; DINO524 74.972s. Selector source verify1.707 + SFace verify3.429 + preview decode37.275 + full JPEG10.369 + ORB10.633 + vector6.497s; nested timings overlap. No per-pair result IDs or resource telemetry, no proof leak/CPU saturation or GPU speed. JPG dimensions 2336x3504 537 / reverse307, all 8.185MP. Current connected machine Xeon E5-2680 v4 14C/28T, 16GiB visible approx; other owner machine can differ. Measure runtime rather than hardcode.
Old regression witnesses - other album(s), not all in H6: sample_010/sample_013/sample_011 edge intruder, sample_071 missing body, sample_003/sample_004/sample_005/sample_006/sample_007 fallback representative. Keep Phase1 unchanged; owner rerun only when relevant/available. Export owner accepted U02/U05/U08 30/11; reference ../2026-11-30-otis-v9-ui-export-hotfix/PROGRESS.md last correction. No newly observed Export defect.
