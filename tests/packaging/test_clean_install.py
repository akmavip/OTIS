"""Run the actual backup-name expression in Inno's Pascal runtime."""
import os
from pathlib import Path
import re
import shutil
import subprocess

import pytest


@pytest.mark.skipif(os.name != "nt", reason="Windows installer")
def test_clean_backup_name_at_runtime(tmp_path):
    compiler = shutil.which("ISCC.exe") or next((
        path for key in ("LOCALAPPDATA", "ProgramFiles(x86)", "ProgramFiles")
        if key in os.environ
        for path in [Path(os.environ[key]) / ("Programs" if key == "LOCALAPPDATA" else "")
                     / "Inno Setup 6" / "ISCC.exe"]
        if path.is_file()
    ), None)
    if not compiler:
        pytest.skip("Inno Setup 6 is required")
    script = Path(__file__).resolve().parents[2] / "installer" / "OTIS_CULLING.iss"
    source = script.read_text(encoding="utf-8-sig")
    assignment, = re.findall(r"(?m)^\s*BackupDir := [^;]+;", source)
    # Stop before the wizard. No files are installed and no profile is touched.
    probe = tmp_path / "probe.iss"
    probe.write_text(f"""[Setup]
AppName=OTIS timestamp test
AppVersion=1
CreateAppDir=no
Uninstallable=no
PrivilegesRequired=lowest
OutputDir=.
OutputBaseFilename=probe
[Code]
function InitializeSetup(): Boolean;
var DataDir, BackupDir: String;
begin
  Result := False;
  DataDir := 'OTIS_CULLING';
  try
    {assignment}
    Log('Backup name = ' + BackupDir);
  except
    Log('Backup error = ' + GetExceptionMessage);
  end;
end;
""", encoding="utf-8-sig")
    subprocess.run([compiler, "/Q", probe], check=True, timeout=30)
    log = tmp_path / "probe.log"
    subprocess.run([tmp_path / "probe.exe", "/VERYSILENT", "/SUPPRESSMSGBOXES",
                    "/NORESTART", f"/LOG={log}"], timeout=30)
    messages = log.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    results = [line for line in messages if "Backup " in line]
    assert any(re.search(r"Backup name = OTIS_CULLING\.backup-\d{8}-\d{6}$", line)
               for line in results), results
