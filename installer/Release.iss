; The release extends the base installer without changing update or backup behavior.
#include "OTIS_CULLING.iss"

[Files]
Source: "{#SourceDir}\build-report.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\OTIS_CULLING.spec"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\requirements-windows-build.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs
