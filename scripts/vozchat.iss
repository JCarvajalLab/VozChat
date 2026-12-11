#define MyAppName "VozChat"
#define MyAppVersion "1.4.0"
#define MyAppPublisher "JCarvajalLab"
#define MyAppURL "https://github.com/JCarvajalLab/VozChat"
#define MyAppExeName "VozChat.exe"

[Setup]
AppId={{7E8E6E41-4A1E-4D62-9F93-7B2C1B92A130}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName=C:\{#MyAppName}
DisableDirPage=no
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=VozChat-Setup
SetupIconFile=..\vozchat\assets\vozchat.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=commandline
CloseApplications=yes
RestartApplications=yes

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "instalarqwen"; Description: "Instalar clonacion de voz Qwen3-TTS ahora (solo GPU NVIDIA, descarga ~4.5 GB)"; GroupDescription: "Componentes opcionales:"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\instalar_qwen.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\.tools\uv.exe"; DestDir: "{app}\.tools"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\instalar_qwen.bat"; Parameters: "--auto"; WorkingDir: "{app}"; StatusMsg: "Instalando Qwen3-TTS y PyTorch CUDA (puede tardar varios minutos)..."; Tasks: instalarqwen; Flags: waituntilterminated
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\cache"
Type: filesandordirs; Name: "{app}\.venv-qwen"
Type: filesandordirs; Name: "{app}\.tools"

[Code]
var
  EsActualizacion: Boolean;
  VersionPrevia: String;
  RutaPrevia: String;

function DetectarInstalacionPrevia: Boolean;
var
  Clave: String;
begin
  Clave := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{7E8E6E41-4A1E-4D62-9F93-7B2C1B92A130}_is1';
  Result := RegQueryStringValue(HKCU, Clave, 'InstallLocation', RutaPrevia)
         or RegQueryStringValue(HKLM, Clave, 'InstallLocation', RutaPrevia);
  if Result then
  begin
    if not RegQueryStringValue(HKCU, Clave, 'DisplayVersion', VersionPrevia) then
      RegQueryStringValue(HKLM, Clave, 'DisplayVersion', VersionPrevia);
    if VersionPrevia = '' then
      VersionPrevia := 'anterior';
  end;
end;

procedure InitializeWizard;
begin
  EsActualizacion := DetectarInstalacionPrevia;
  if EsActualizacion then
  begin
    WizardForm.WelcomeLabel1.Caption := 'Actualizar {#MyAppName} a la versión {#MyAppVersion}';
    WizardForm.WelcomeLabel2.Caption :=
      'Se detectó una instalación existente de {#MyAppName} (' + VersionPrevia + ') en:' + #13#10 +
      RutaPrevia + #13#10 + #13#10 +
      'Al continuar se actualizará la aplicación conservando tus voces, caché y Qwen3-TTS.' + #13#10 + #13#10 +
      'Haz clic en Siguiente para continuar.';
  end;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if EsActualizacion and (CurPageID = wpReady) then
  begin
    WizardForm.ReadyLabel.Caption :=
      'El asistente está listo para actualizar {#MyAppName} en tu equipo conservando tus voces.';
    WizardForm.NextButton.Caption := 'Actualizar';
  end;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := False;
  if EsActualizacion then
  begin
    if (PageID = wpLicense) or (PageID = wpSelectDir) or (PageID = wpSelectProgramGroup) or (PageID = wpSelectTasks) then
      Result := True;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  VocesDir: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    VocesDir := ExpandConstant('{app}\voces');
    if DirExists(VocesDir) then
    begin
      if MsgBox('¿Deseas eliminar también la carpeta "voces" con tus clips y audios personalizados?', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      begin
        DelTree(VocesDir, True, True, True);
      end;
    end;
    RemoveDir(ExpandConstant('{app}'));
  end;
end;
