; RigPlay installer (Inno Setup 6). Built by .github/workflows/release.yml:
;   iscc /DAppVersion=1.0.0 installer\rigplay.iss   ->  dist\RigPlay-Setup.exe
; Installs RigPlay.exe, adds Start menu / desktop shortcuts and a Windows Firewall rule,
; so the phone can connect right away, then starts RigPlay (its window shows the QR code).

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{6C1E3B0A-5F2D-4B8E-9C47-2A1D7E0F9B13}
AppName=RigPlay
AppVersion={#AppVersion}
AppPublisher=RigPlay
AppPublisherURL=https://github.com/Tornik73/rigplay
AppSupportURL=https://github.com/Tornik73/rigplay/issues
DefaultDirName={autopf}\RigPlay
DefaultGroupName=RigPlay
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=admin
OutputDir=..\dist
OutputBaseFilename=RigPlay-Setup
SetupIconFile=..\pwa\rigplay.ico
UninstallDisplayIcon={app}\RigPlay.exe
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
CloseApplications=yes
ArchitecturesInstallIn64BitMode=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"
Name: "publicnet"; Description: "Also allow the phone on networks Windows marks as Public (use only on your home Wi-Fi)"; GroupDescription: "Firewall:"; Flags: unchecked

[Files]
Source: "..\dist\RigPlay.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\RigPlay"; Filename: "{app}\RigPlay.exe"
Name: "{group}\Uninstall RigPlay"; Filename: "{uninstallexe}"
Name: "{autodesktop}\RigPlay"; Filename: "{app}\RigPlay.exe"; Tasks: desktopicon

[Run]
; firewall: let phones on the local network reach RigPlay (no Windows prompt needed)
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""RigPlay"""; Flags: runhidden; StatusMsg: "Configuring Windows Firewall..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall add rule name=""RigPlay"" dir=in action=allow program=""{app}\RigPlay.exe"" enable=yes profile=private,domain"; Flags: runhidden; Tasks: not publicnet
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall add rule name=""RigPlay"" dir=in action=allow program=""{app}\RigPlay.exe"" enable=yes profile=any"; Flags: runhidden; Tasks: publicnet
Filename: "{app}\RigPlay.exe"; Description: "Start RigPlay"; Flags: nowait postinstall skipifsilent runasoriginaluser

[UninstallRun]
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""RigPlay"""; Flags: runhidden; RunOnceId: "RigPlayFirewall"

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
