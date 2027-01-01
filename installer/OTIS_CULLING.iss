; OTIS CULLING Windows installer (Inno Setup 6).
; Build: ISCC.exe /DAppVersion=1.0.0 /DSourceDir=<folder with OTIS_CULLING.exe and models\> /DOutputDir=<out> installer\OTIS_CULLING.iss
; Per-user install: no admin prompt. The EXE finds models\ next to itself.

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#ifndef SourceDir
  #error SourceDir must point to the folder holding OTIS_CULLING.exe and models\
#endif
#ifndef OutputDir
  #define OutputDir "."
#endif

[Setup]
AppId={{4A6409A3-CDFF-4458-B6E9-6AD66E5EEEDE}
AppName=OTIS CULLING
AppVersion={#AppVersion}
AppVerName=OTIS CULLING {#AppVersion}
AppPublisher=OTIS
DefaultDirName={localappdata}\Programs\OTIS_CULLING
DefaultGroupName=OTIS CULLING
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#OutputDir}
OutputBaseFilename=OTIS_CULLING_Setup_v{#AppVersion}
SetupIconFile=..\src\otis_culling\desktop\assets\otis.ico
UninstallDisplayIcon={app}\OTIS_CULLING.exe
Compression=lzma2/max
SolidCompression=yes
DiskSpanning=no
WizardStyle=modern
CloseApplications=yes
Uninstallable=not IsPortable
CreateUninstallRegKey=not IsPortable

[Languages]
Name: "vi"; MessagesFile: "compiler:Languages\Vietnamese.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
vi.DataTitle=Dữ liệu OTIS trên máy này
en.DataTitle=OTIS data on this computer
vi.DataQuestion=Bạn muốn giữ dữ liệu hiện tại hay bắt đầu lại?
en.DataQuestion=Would you like to keep your existing data or start fresh?
vi.DataDetails=Nếu bạn chọn cài đặt sạch, bộ cài sẽ đổi tên thư mục dữ liệu OTIS để sao lưu theo ngày giờ. OTIS sẽ tạo dữ liệu mới khi mở lần đầu. Ảnh trong thư mục nguồn vẫn được giữ nguyên.
en.DataDetails=A clean install moves the entire OTIS data folder to a dated backup. OTIS creates fresh data on first launch. Your source photos stay in place.
vi.DataKeep=Cập nhật — Giữ Gu, cài đặt, lịch sử và bộ nhớ đệm
en.DataKeep=Update — Keep profiles, settings, history and cache
vi.DataClean=Cài đặt sạch — Sao lưu dữ liệu cũ và bắt đầu lại
en.DataClean=Clean install — Back up existing data and start fresh
vi.DataConfirm=Đóng OTIS trước khi tiếp tục. Sau khi cài xong, nếu có dữ liệu cũ, bộ cài sẽ chuyển dữ liệu sang thư mục sau%n%1%n%nBạn muốn cài đặt sạch?
en.DataConfirm=Close OTIS before continuing. After installation, any existing data will be moved to the following folder%n%1%n%nProceed with a clean install?
vi.DataUnsafe=Không thể xác nhận thư mục dữ liệu an toàn để sao lưu. Kiểm tra quyền truy cập, liên kết thư mục và vị trí cài đặt.
en.DataUnsafe=Cannot safely back up the data folder. Check permissions, folder links and the installation path.
vi.DataBusy=Hãy đóng tất cả cửa sổ OTIS rồi thử lại.
en.DataBusy=Close all instances of OTIS and try again.
vi.DataUnknown=Không thể kiểm tra OTIS có đang chạy hay không. Hãy kiểm tra dịch vụ Windows Management Instrumentation rồi thử lại.
en.DataUnknown=Cannot check whether OTIS is running. Check the Windows Management Instrumentation service and try again.
vi.DataRename=Không thể đổi tên thư mục dữ liệu. Kiểm tra quyền ghi và đóng các chương trình đang dùng thư mục này.
en.DataRename=Cannot rename the data folder. Check write permissions and close any programs using the folder.
vi.DataFailed=Đã cài chương trình nhưng chưa cài sạch. Dữ liệu cũ vẫn được giữ nguyên. Hãy chạy lại bộ cài sau khi xử lý lỗi.
en.DataFailed=The program was installed, but the clean install failed. Existing data was preserved. Resolve the issue and run Setup again.
vi.DataSaved=Đã cài đặt sạch. Dữ liệu cũ được lưu tại%n%1
en.DataSaved=Clean install complete. Your previous data is stored in%n%1

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceDir}\OTIS_CULLING.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#SourceDir}\models\*"; DestDir: "{app}\models"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\OTIS CULLING"; Filename: "{app}\OTIS_CULLING.exe"; Check: not IsPortable
Name: "{autodesktop}\OTIS CULLING"; Filename: "{app}\OTIS_CULLING.exe"; Tasks: desktopicon; Check: not IsPortable

[Run]
Filename: "{app}\OTIS_CULLING.exe"; Description: "{cm:LaunchProgram,OTIS CULLING}"; Flags: nowait postinstall skipifsilent; Check: CanLaunch

[Code]
var
  DataPage: TInputOptionWizardPage;
  DataDir, BackupDir: String;
  CleanConfirmed, BackupSaved, BackupFailed: Boolean;

function FileAttributes(Path: String): Integer;
  external 'GetFileAttributesW@kernel32.dll stdcall';

function IsPortable: Boolean;
begin
  Result := ExpandConstant('{param:PORTABLEDIR|}') <> '';
end;

function CanLaunch: Boolean;
begin
  Result := not IsPortable and not BackupFailed;
end;

procedure InitializeWizard;
begin
  if WizardSilent or IsPortable then Exit;
  DataDir := ExpandConstant('{localappdata}\OTIS_CULLING');
  DataPage := CreateInputOptionPage(wpSelectTasks, CustomMessage('DataTitle'),
    CustomMessage('DataQuestion'), CustomMessage('DataDetails'), True, False);
  DataPage.Add(CustomMessage('DataKeep'));
  DataPage.Add(CustomMessage('DataClean'));
  DataPage.SelectedValueIndex := 0;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if WizardSilent or IsPortable then Exit;
  if CurPageID <> DataPage.ID then Exit;
  CleanConfirmed := False;
  if DataPage.SelectedValueIndex <> 1 then Exit;
  { Inno requires single-character separators even for a literal date format. }
  BackupDir := DataDir + '.backup-' + GetDateTimeString('yyyymmdd-hhnnss', '-', '-');
  Result := MsgBox(FmtMessage(CustomMessage('DataConfirm'), [BackupDir]),
    mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES;
  CleanConfirmed := Result;
end;

function UpdateReadyMemo(Space, NewLine, MemoUserInfoInfo, MemoDirInfo, MemoTypeInfo,
  MemoComponentsInfo, MemoGroupInfo, MemoTasksInfo: String): String;
begin
  Result := '';
  if not IsPortable then begin
    if CleanConfirmed then
      Result := CustomMessage('DataClean') + NewLine + Space + BackupDir
    else
      Result := CustomMessage('DataKeep');
    Result := Result + NewLine + NewLine;
  end;
  if MemoUserInfoInfo <> '' then Result := Result + MemoUserInfoInfo + NewLine + NewLine;
  if MemoDirInfo <> '' then Result := Result + MemoDirInfo + NewLine + NewLine;
  if MemoTypeInfo <> '' then Result := Result + MemoTypeInfo + NewLine + NewLine;
  if MemoComponentsInfo <> '' then Result := Result + MemoComponentsInfo + NewLine + NewLine;
  if MemoGroupInfo <> '' then Result := Result + MemoGroupInfo + NewLine + NewLine;
  Result := Result + MemoTasksInfo;
end;

function CheckBackup(var HasData: Boolean): String;
var
  Attr, ErrorCode: Integer;
  Locator, Services, Processes: Variant;
begin
  HasData := False;
  Result := CustomMessage('DataUnsafe');
  { Never rename a directory containing the application or a redirected data root. }
  if CompareText(DataDir, AddBackslash(GetEnv('LOCALAPPDATA')) + 'OTIS_CULLING') <> 0 then Exit;
  if Pos(Lowercase(AddBackslash(DataDir)),
         Lowercase(AddBackslash(ExpandFileName(ExpandConstant('{app}'))))) = 1 then Exit;
  Attr := FileAttributes(DataDir);
  if Attr = -1 then begin
    ErrorCode := DLLGetLastError;
    if (ErrorCode = 2) or (ErrorCode = 3) then Result := '';
    Exit;
  end;
  { FILE_ATTRIBUTE_DIRECTORY required, FILE_ATTRIBUTE_REPARSE_POINT rejected. }
  if ((Attr and $10) = 0) or ((Attr and $400) <> 0) then Exit;
  if FileExists(BackupDir) or DirExists(BackupDir) then Exit;
  { Another OTIS installation may also have this user's catalog open. }
  try
    Locator := CreateOleObject('WbemScripting.SWbemLocator');
    Services := Locator.ConnectServer('.', 'root\CIMV2');
    Processes := Services.ExecQuery('SELECT ProcessId FROM Win32_Process WHERE Name = ''OTIS_CULLING.exe''');
    if Processes.Count > 0 then begin
      Result := CustomMessage('DataBusy');
      Exit;
    end;
  except
    Result := CustomMessage('DataUnknown');
    Exit;
  end;
  HasData := True;
  Result := '';
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  HasData: Boolean;
begin
  Result := '';
  if IsPortable then begin
    if (CompareText(ExpandConstant('{app}'), ExpandConstant('{param:PORTABLEDIR|}')) <> 0)
        or DirExists(ExpandConstant('{app}')) or FileExists(ExpandConstant('{app}')) then
      Result := 'Portable extraction requires a new folder and matching /DIR and /PORTABLEDIR.';
  end else if CleanConfirmed then
    Result := CheckBackup(HasData);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  HasData: Boolean;
  Problem: String;
begin
  if (CurStep <> ssPostInstall) or not CleanConfirmed then Exit;
  { One same-parent rename preserves both catalogs, WAL files and caches together.
    OTIS creates its new data root on first launch. Never delete or merge folders. }
  Problem := CheckBackup(HasData);
  if (Problem = '') and HasData then begin
    BackupSaved := RenameFile(DataDir, BackupDir);
    if not BackupSaved then Problem := CustomMessage('DataRename');
  end;
  if Problem <> '' then begin
    BackupFailed := True;
    Log('OTIS clean install failed: ' + Problem);
    MsgBox(CustomMessage('DataFailed') + #13#10#13#10 + Problem, mbError, MB_OK);
  end;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID <> wpFinished then Exit;
  if BackupFailed then
    WizardForm.FinishedLabel.Caption := CustomMessage('DataFailed')
  else if BackupSaved then
    WizardForm.FinishedLabel.Caption := FmtMessage(CustomMessage('DataSaved'), [BackupDir]);
end;

function GetCustomSetupExitCode: Integer;
begin
  Result := 0;
  if BackupFailed then Result := 20;
end;
