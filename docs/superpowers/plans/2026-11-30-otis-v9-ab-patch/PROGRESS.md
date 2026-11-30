# Progress
G0 preflight: branch v9/update clean, HEAD/upstream 92cd9fb. Evidence: 844 images, 451 keep, 0 delivery drops; 844 EXIF without standard serial, 429 uncertain roster, 816/1858 selected face cache keys; no new model/dependency. Plan A/B only. 
G1: 2 new focused assertions + 3 existing G3 contracts PASS. RED 6/6 before changes; remaining four checks belong to later gates. Fixed test-only PowerShell Unicode encoding. Timing at worker-level, per-stage face stack and pose/hand stack, embedding/SFace/ORB; no performance benchmark. CRLF preserved; whitespace check uses cr-at-eol.
