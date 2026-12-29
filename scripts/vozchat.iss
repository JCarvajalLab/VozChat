#define MyAppName "VozChat"
#define MyAppVersion "1.5.0"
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
Name: "instalarqwen"; Description: "Instalar clonacion de voz Qwen3-TTS ahora (solo GPU NVIDIA >= 4 GB VRAM, ~4.5 GB)"; GroupDescription: "Componentes opcionales:"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\instalar_qwen.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\instalar_dictado.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\.tools\uv.exe"; DestDir: "{app}\.tools"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\instalar_dictado.bat"; Parameters: "--paso1"; WorkingDir: "{app}"; StatusMsg: "[Dictado 1/3] Creando entorno Python 3.11 aislado..."; Flags: runhidden waituntilterminated
Filename: "{app}\instalar_dictado.bat"; Parameters: "--paso2"; WorkingDir: "{app}"; StatusMsg: "[Dictado 2/3] Instalando faster-whisper (CPU int8)..."; Flags: runhidden waituntilterminated
Filename: "{app}\instalar_dictado.bat"; Parameters: "--paso3"; WorkingDir: "{app}"; StatusMsg: "[Dictado 3/3] Descargando modelo Whisper small (~250 MB)..."; Flags: runhidden waituntilterminated
Filename: "{app}\instalar_qwen.bat"; Parameters: "--paso1"; WorkingDir: "{app}"; StatusMsg: "[Qwen3 1/3] Creando entorno Python 3.11 aislado..."; Tasks: instalarqwen; Flags: runhidden waituntilterminated
Filename: "{app}\instalar_qwen.bat"; Parameters: "--paso2"; WorkingDir: "{app}"; StatusMsg: "[Qwen3 2/3] Descargando PyTorch CUDA 12.4 (~2.5 GB, puede tardar minutos)..."; Tasks: instalarqwen; Flags: runhidden waituntilterminated
Filename: "{app}\instalar_qwen.bat"; Parameters: "--paso3"; WorkingDir: "{app}"; StatusMsg: "[Qwen3 3/3] Instalando faster-qwen3-tts y soundfile..."; Tasks: instalarqwen; Flags: runhidden waituntilterminated
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\cache"
Type: filesandordirs; Name: "{app}\.venv-qwen"
Type: filesandordirs; Name: "{app}\.venv-whisper"
Type: filesandordirs; Name: "{app}\.tools"

[Code]
type
  TMemoryStatusEx = record
    dwLength: DWORD;
    dwMemoryLoad: DWORD;
    ullTotalPhys: Int64;
    ullAvailPhys: Int64;
    ullTotalPageFile: Int64;
    ullAvailPageFile: Int64;
    ullTotalVirtual: Int64;
    ullAvailVirtual: Int64;
    ullAvailExtendedVirtual: Int64;
  end;

function GlobalMemoryStatusEx(var lpBuffer: TMemoryStatusEx): Boolean;
  external 'GlobalMemoryStatusEx@kernel32.dll stdcall';

var
  EsActualizacion: Boolean;
  VersionPrevia: String;
  RutaPrevia: String;
  RutaDesinstalador: String;
  PaginaMantenimiento: TInputOptionWizardPage;
  CerrarParaDesinstalar: Boolean;
  RamTotalGB: Double;
  GpuNvidiaDetectada: Boolean;
  GpuNombre: String;
  GpuVramMB: Integer;
  TareasPreajustadas: Boolean;

function ObtenerRamGB: Double;
var
  Mem: TMemoryStatusEx;
begin
  Result := 0;
  Mem.dwLength := SizeOf(Mem);
  if GlobalMemoryStatusEx(Mem) then
    Result := Mem.ullTotalPhys / (1024.0 * 1024.0 * 1024.0);
end;

procedure DetectarGpuNvidia;
var
  TempOut: String;
  NvidiaSmi: String;
  CmdArgs: String;
  ResultCode: Integer;
  Contenido: AnsiString;
  Linea: String;
  ComaPos: Integer;
  VramStr: String;
  OtraGpu: String;
begin
  GpuNvidiaDetectada := False;
  GpuNombre := 'No NVIDIA compatible con CUDA detectada';
  GpuVramMB := 0;
  TempOut := ExpandConstant('{tmp}\vozchat_gpu.txt');

  NvidiaSmi := ExpandConstant('{win}\Sysnative\nvidia-smi.exe');
  if not FileExists(NvidiaSmi) then
    NvidiaSmi := 'C:\Program Files\NVIDIA Corporation\NVSMI\nvidia-smi.exe';
  if not FileExists(NvidiaSmi) then
    NvidiaSmi := ExpandConstant('{sys}\nvidia-smi.exe');

  if FileExists(NvidiaSmi) then
    CmdArgs := '/C ""' + NvidiaSmi + '" --query-gpu=name,memory.total --format=csv,noheader,nounits > "' + TempOut + '" 2>nul"'
  else
    CmdArgs := '/C nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits > "' + TempOut + '" 2>nul';

  if Exec(ExpandConstant('{cmd}'), CmdArgs, '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
  begin
    if (ResultCode = 0) and LoadStringFromFile(TempOut, Contenido) then
    begin
      Linea := Trim(String(Contenido));
      if Pos(#13, Linea) > 0 then
        Linea := Copy(Linea, 1, Pos(#13, Linea) - 1);
      if Pos(#10, Linea) > 0 then
        Linea := Copy(Linea, 1, Pos(#10, Linea) - 1);
      ComaPos := Pos(',', Linea);
      if ComaPos > 0 then
      begin
        GpuNombre := Trim(Copy(Linea, 1, ComaPos - 1));
        VramStr := Trim(Copy(Linea, ComaPos + 1, Length(Linea)));
        GpuVramMB := StrToIntDef(VramStr, 0);
        if GpuVramMB > 0 then
          GpuNvidiaDetectada := True;
      end;
    end;
  end;
  DeleteFile(TempOut);

  if not GpuNvidiaDetectada then
  begin
    if RegQueryStringValue(HKLM, 'SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0000', 'DriverDesc', OtraGpu) then
    begin
      OtraGpu := Trim(OtraGpu);
      if OtraGpu <> '' then
        GpuNombre := OtraGpu + ' (sin CUDA)';
    end;
  end;
end;

function DetectarInstalacionPrevia: Boolean;
var
  Clave: String;
begin
  Clave := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{7E8E6E41-4A1E-4D62-9F93-7B2C1B92A130}_is1';
  RutaDesinstalador := '';
  Result := RegQueryStringValue(HKCU, Clave, 'InstallLocation', RutaPrevia)
         or RegQueryStringValue(HKLM, Clave, 'InstallLocation', RutaPrevia);
  if Result then
  begin
    if not RegQueryStringValue(HKCU, Clave, 'DisplayVersion', VersionPrevia) then
      RegQueryStringValue(HKLM, Clave, 'DisplayVersion', VersionPrevia);
    if not RegQueryStringValue(HKCU, Clave, 'UninstallString', RutaDesinstalador) then
      RegQueryStringValue(HKLM, Clave, 'UninstallString', RutaDesinstalador);
    if VersionPrevia = '' then
      VersionPrevia := 'anterior';
  end;
end;

function ResumenHardware: String;
var
  RamTxt: String;
  GpuTxt: String;
begin
  if RamTotalGB > 0 then
    RamTxt := Format('%.1f GB', [RamTotalGB])
  else
    RamTxt := 'No detectada';

  if GpuNvidiaDetectada then
    GpuTxt := GpuNombre + ' (' + Format('%.1f GB VRAM', [GpuVramMB / 1024.0]) + ')'
  else
    GpuTxt := GpuNombre;

  Result :=
    'Equipo detectado: RAM ' + RamTxt + ' · GPU: ' + GpuTxt + #13#10 +
    'Requisitos mínimos:' + #13#10 +
    '  • VozChat base (Edge/Piper): 4 GB RAM · ~150 MB disco' + #13#10 +
    '  • Dictado Whisper (incluido, CPU): 8 GB RAM rec. (4 GB mín.) · +300 MB disco' + #13#10 +
    '  • Qwen3-TTS (opcional): 8 GB RAM (16 GB rec.) · GPU NVIDIA >= 4 GB VRAM · +4.5 GB disco' + #13#10 +
    '  • Internet: requerido al instalar (Dictado/Qwen3) y para voces online Edge TTS';
end;

procedure InitializeWizard;
var
  TextoActualizar: String;
begin
  EsActualizacion := DetectarInstalacionPrevia;
  CerrarParaDesinstalar := False;
  RamTotalGB := ObtenerRamGB;
  DetectarGpuNvidia;
  TareasPreajustadas := False;

  if EsActualizacion then
  begin
    WizardForm.WelcomeLabel1.Caption := 'Mantenimiento de {#MyAppName}';
    WizardForm.WelcomeLabel2.Caption :=
      'Se detectó una instalación existente de {#MyAppName} (' + VersionPrevia + ') en:' + #13#10 +
      RutaPrevia + #13#10 + #13#10 +
      'En el siguiente paso podrás actualizar/reparar (conservando tus voces) o desinstalar.' + #13#10 + #13#10 +
      ResumenHardware;

    PaginaMantenimiento := CreateInputOptionPage(
      wpWelcome,
      '{#MyAppName} ya está instalado',
      'Se detectó {#MyAppName} (' + VersionPrevia + ') en tu equipo.',
      'Elige qué acción deseas realizar:',
      True,
      False
    );
    if VersionPrevia = '{#MyAppVersion}' then
      TextoActualizar := 'Reparar / Reinstalar {#MyAppName} {#MyAppVersion} (conserva tus voces y caché)'
    else
      TextoActualizar := 'Actualizar {#MyAppName} a {#MyAppVersion} (conserva tus voces y caché)';
    PaginaMantenimiento.Add(TextoActualizar);
    PaginaMantenimiento.Add('Desinstalar {#MyAppName} de este equipo');
    PaginaMantenimiento.SelectedValueIndex := 0;
  end
  else
  begin
    WizardForm.WelcomeLabel2.Caption :=
      'Este asistente instalará {#MyAppName} {#MyAppVersion} en tu equipo.' + #13#10 + #13#10 +
      ResumenHardware;
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  UninsExe: String;
  ResultCode: Integer;
begin
  Result := True;
  if EsActualizacion and (CurPageID = PaginaMantenimiento.ID) and (PaginaMantenimiento.SelectedValueIndex = 1) then
  begin
    UninsExe := RemoveQuotes(Trim(RutaDesinstalador));
    if (UninsExe <> '') and FileExists(UninsExe) then
    begin
      Exec(UninsExe, '', '', SW_SHOWNORMAL, ewNoWait, ResultCode);
      CerrarParaDesinstalar := True;
      WizardForm.Close;
    end
    else
    begin
      MsgBox('No se encontró el desinstalador en:' + #13#10 + UninsExe, mbError, MB_OK);
    end;
    Result := False;
  end;
end;

procedure CancelButtonClick(CurPageID: Integer; var Cancel, Confirm: Boolean);
begin
  if CerrarParaDesinstalar then
  begin
    Cancel := True;
    Confirm := False;
  end;
end;

procedure PreajustarTareasSegunHardware;
var
  I: Integer;
  ItemTxt: String;
begin
  if TareasPreajustadas then
    Exit;
  TareasPreajustadas := True;
  for I := 0 to WizardForm.TasksList.Items.Count - 1 do
  begin
    ItemTxt := WizardForm.TasksList.ItemCaption[I];
    if Pos('Qwen3-TTS', ItemTxt) > 0 then
    begin
      if GpuNvidiaDetectada and (GpuVramMB >= 4096) then
      begin
        WizardForm.TasksList.Checked[I] := True;
        WizardForm.TasksList.ItemEnabled[I] := True;
        WizardForm.TasksList.ItemCaption[I] :=
          'Instalar clonacion de voz Qwen3-TTS ahora (GPU detectada: ' + GpuNombre + ' ' +
          Format('%.1f GB VRAM', [GpuVramMB / 1024.0]) + ', ~4.5 GB)';
      end
      else
      begin
        WizardForm.TasksList.Checked[I] := False;
        WizardForm.TasksList.ItemEnabled[I] := False;
        WizardForm.TasksList.ItemCaption[I] :=
          'Instalar clonacion de voz Qwen3-TTS ahora (bloqueado: ' + GpuNombre +
          ' — requiere NVIDIA >= 4 GB VRAM)';
      end;
    end;
  end;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if (CurPageID = wpSelectTasks) and (not EsActualizacion) then
  begin
    PreajustarTareasSegunHardware;
  end;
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

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    WizardForm.ProgressGauge.Style := npbstMarquee;
  end;
  if CurStep = ssDone then
  begin
    WizardForm.ProgressGauge.Style := npbstNormal;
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
