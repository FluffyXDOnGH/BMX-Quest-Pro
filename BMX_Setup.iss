; ============================================================
;  BMX Quest Pro - Inno Setup script
;  1) Build the app first (build.bat) so build_out\main.dist exists
;  2) Open this file in Inno Setup and press Compile (Ctrl+F9)
;  Output: installer_out\BMX_Setup_<version>.exe
; ============================================================

#define MyAppName      "BMX Quest Pro"
#define MyAppVersion   "2.8.1"
#define MyAppPublisher "BO7MEDX"
#define MyAppExe       "BMX.exe"
#define BuildDir       "build_out\main.dist"

[Setup]
AppId={{F962795D-5172-44B4-AC33-9FD62A0EF69C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
VersionInfoVersion={#MyAppVersion}.0

; Per-user install (%LOCALAPPDATA%\Programs): the app writes its database and .encryption_key
; next to the EXE, and Program Files is not writable for a normal user.
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes

OutputDir=installer_out
OutputBaseFilename=BMX_Setup_{#MyAppVersion}
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExe}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; All app files (except proxies.txt so a user's proxies are not overwritten by an update)
Source: "{#BuildDir}\*"; DestDir: "{app}"; Excludes: "proxies.txt"; Flags: ignoreversion recursesubdirs createallsubdirs
; Proxy list: copied once, never replaced or removed afterwards
Source: "{#BuildDir}\proxies.txt"; DestDir: "{app}"; Flags: onlyifdoesntexist uninsneveruninstall skipifsourcedoesntexist

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExe}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall

[Code]
// User files that survive an update (everything else is old program files and is removed before installing the new ones)
function KeepName(const N: String): Boolean;
var L: String;
begin
  L := Lowercase(N);
  Result := (Pos('unins', L) = 1) or (Pos('quest_bot.db', L) = 1) or (Pos('.enc', L) = 1)
         or (L = 'language.pref') or (L = 'theme.pref') or (L = 'proxies.txt') or (L = 'crash.log')
         or (L = '.env') or (L = 'avatars');
end;

procedure CleanOldFiles;
var R: TFindRec; D, P: String;
begin
  D := ExpandConstant('{app}');
  if not FileExists(D + '\{#MyAppExe}') then Exit;   // fresh install / not our folder: delete nothing
  if FindFirst(D + '\*', R) then
  try
    repeat
      if (R.Name <> '.') and (R.Name <> '..') and (not KeepName(R.Name)) then
      begin
        P := D + '\' + R.Name;
        if (R.Attributes and FILE_ATTRIBUTE_DIRECTORY) <> 0 then
          DelTree(P, True, True, True)
        else
          DeleteFile(P);
      end;
    until not FindNext(R);
  finally
    FindClose(R);
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssInstall then CleanOldFiles;
end;

// After uninstall: ask whether to delete user data (accounts, database, key, avatars...)
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if MsgBox('Do you also want to delete saved accounts and settings?' + #13#10 +
              'This cannot be undone.', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      DelTree(ExpandConstant('{app}'), True, True, True);
  end;
end;
