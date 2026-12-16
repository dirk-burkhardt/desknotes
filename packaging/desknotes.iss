; Inno Setup description of the installer.
; tools/build_installer.py passes AppId, AppTitle, AppVersion, Developer,
; ProjectUrl, ProgramDir, AssetsDir, OutputDir and OutputName.

#define RunKey "Software\Microsoft\Windows\CurrentVersion\Run"

[Setup]
; The identifier connects all versions and must never change.
AppId={{16888C8D-5BB7-4456-9CC3-66173E1A5523}
AppName={#AppTitle}
AppVersion={#AppVersion}
AppVerName={#AppTitle} {#AppVersion}
AppPublisher={#Developer}
AppPublisherURL={#ProjectUrl}
AppSupportURL={#ProjectUrl}
VersionInfoVersion={#AppVersion}
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\{#AppId}
DefaultGroupName={#AppTitle}
DisableProgramGroupPage=yes
DisableWelcomePage=no
DisableDirPage=no
; The choice of the automatic start reflects the current state, see [Tasks].
UsePreviousTasks=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
CloseApplications=force
RestartApplications=no
UninstallDisplayIcon={app}\{#AppId}.exe
UninstallDisplayName={#AppTitle}
SetupIconFile={#AssetsDir}\{#AppId}.ico
WizardStyle=modern
WizardImageFile={#AssetsDir}\wizard-1.bmp,{#AssetsDir}\wizard-2.bmp
WizardSmallImageFile={#AssetsDir}\wizard-small-1.bmp,{#AssetsDir}\wizard-small-2.bmp
Compression=lzma2/max
SolidCompression=yes
OutputDir={#OutputDir}
OutputBaseFilename={#OutputName}

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[CustomMessages]
en.Autostart=Start {#AppId} with Windows
de.Autostart={#AppId} mit Windows starten
en.StillRunning={#AppId} is still running. Please quit it with the icon in the notification area and try again.
de.StillRunning={#AppId} läuft noch. Bitte über das Symbol im Infobereich beenden und erneut versuchen.
en.RemoveData=Do you also want to remove the settings and the locally stored copies of your notes?%n%nYour notes at Google are not affected.
de.RemoveData=Sollen auch die Einstellungen und die lokal gespeicherten Kopien der Notizen entfernt werden?%n%nDie Notizen bei Google bleiben davon unberührt.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked
; Only one of the two entries is visible. The first one keeps the automatic
; start switched on during an update, also without user interface.
Name: "keepautostart"; Description: "{cm:Autostart}"; Check: IsAutostartEnabled
Name: "autostart"; Description: "{cm:Autostart}"; Flags: unchecked; Check: not IsAutostartEnabled

[InstallDelete]
; Libraries of a previous version must not mix with the new ones.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#ProgramDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\{#AppTitle}"; Filename: "{app}\{#AppId}.exe"
Name: "{autodesktop}\{#AppTitle}"; Filename: "{app}\{#AppId}.exe"; Tasks: desktopicon

[Registry]
; The same entry as in the settings of the program, see autostart.py.
Root: HKCU; Subkey: "{#RunKey}"; ValueType: string; ValueName: "{#AppId}"; ValueData: """{app}\{#AppId}.exe"""; Tasks: keepautostart autostart
Root: HKCU; Subkey: "{#RunKey}"; ValueType: none; ValueName: "{#AppId}"; Flags: deletevalue; Tasks: not (keepautostart or autostart)
Root: HKCU; Subkey: "{#RunKey}"; ValueType: none; ValueName: "{#AppId}"; Flags: dontcreatekey uninsdeletevalue

[Run]
Filename: "{app}\{#AppId}.exe"; Description: "{cm:LaunchProgram,{#AppId}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Interface descriptions that comtypes creates, see _code_cache.py there.
Type: filesandordirs; Name: "{%TEMP}\comtypes_cache\{#AppId}-*"

[Code]
const
  WaitStepMs = 250;
  WaitSteps = 40;

{ Returns whether the program file is not in use. }
function IsProgramClosed(const FileName: String): Boolean;
var
  Stream: TFileStream;
begin
  Result := True;
  if FileExists(FileName) then
    try
      Stream := TFileStream.Create(FileName, fmOpenReadWrite or fmShareExclusive);
      Stream.Free;
    except
      Result := False;
    end;
end;

{ Asks the running program to end and waits until its files are free. }
function CloseProgram(): Boolean;
var
  FileName: String;
  ExitCode, Step: Integer;
begin
  FileName := ExpandConstant('{app}\{#AppId}.exe');
  if not IsProgramClosed(FileName) then
    Exec(FileName, 'quit', '', SW_HIDE, ewWaitUntilTerminated, ExitCode);
  for Step := 1 to WaitSteps do
  begin
    if IsProgramClosed(FileName) then
      Break;
    Sleep(WaitStepMs);
  end;
  Result := IsProgramClosed(FileName);
end;

{ Returns whether the program starts with Windows. }
function IsAutostartEnabled(): Boolean;
begin
  Result := RegValueExists(HKCU, '{#RunKey}', '{#AppId}');
end;

{ Ends the installed version before the files are replaced. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if not CloseProgram() then
    Result := CustomMessage('StillRunning');
end;

{ Ends the program before it is removed, or cancels the removal. }
procedure CloseProgramOrAbort();
begin
  if not CloseProgram() then
  begin
    SuppressibleMsgBox(CustomMessage('StillRunning'), mbError, MB_OK, IDOK);
    Abort;
  end;
end;

{ Asks whether the data of the user should be removed as well. }
procedure OfferDataRemoval();
var
  DataDirectory: String;
begin
  DataDirectory := ExpandConstant('{localappdata}\{#AppId}');
  if DirExists(DataDirectory) then
    if SuppressibleMsgBox(CustomMessage('RemoveData'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES then
      DelTree(DataDirectory, True, True, True);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  case CurUninstallStep of
    usUninstall: CloseProgramOrAbort();
    usPostUninstall: OfferDataRemoval();
  end;
end;
