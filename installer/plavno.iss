; Установщик Plavno Desktop. Ставится для текущего пользователя, права администратора не нужны.
; Обычный Telegram не затрагивает: свой AppId, своя папка, свои ярлыки.
#ifndef AppVersion
  #define AppVersion "7.5.4"
#endif
#ifndef Source
  #define Source "..\out"
#endif

[Setup]
; Тот же номер, что AppId в core/version.h.
AppId={{B0A6C1E4-7D52-4C0B-9E55-1F3A8D27C6B9}
AppName=Plavno Desktop
AppVersion={#AppVersion}
AppVerName=Plavno Desktop {#AppVersion}
AppPublisher=Plavno
AppPublisherURL=https://github.com/v3exx1in/plavno-desktop
VersionInfoVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\Plavno Desktop
DisableProgramGroupPage=yes
DisableDirPage=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern dynamic
SetupIconFile=plavno.ico
UninstallDisplayIcon={app}\Plavno.exe
UninstallDisplayName=Plavno Desktop
CloseApplications=yes
RestartApplications=no
OutputDir=..\setup
OutputBaseFilename=Plavno-Desktop-Setup

[Languages]
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "uk"; MessagesFile: "compiler:Languages\Ukrainian.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
ru.DeleteData=Удалить и данные Plavno: вход в аккаунт, настройки и сохранённые файлы?%n%nЕсли нажать «Нет», после повторной установки всё останется как было. Обычный Telegram это не затронет.
uk.DeleteData=Видалити й дані Plavno: вхід в акаунт, налаштування та збережені файли?%n%nЯкщо натиснути «Ні», після повторного встановлення все залишиться як було. Звичайного Telegram це не торкнеться.
en.DeleteData=Also delete Plavno data: your login, settings and cached files?%n%nChoose No to keep everything for the next install. The regular Telegram app is not affected.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#Source}\Plavno.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Source}\d3dcompiler_47.dll"; DestDir: "{app}\modules\x64\d3d"; Flags: ignoreversion

[Icons]
; Имя и место важны: программа ищет Plavno.lnk именно здесь, без него нет уведомлений Windows.
Name: "{userprograms}\Plavno"; Filename: "{app}\Plavno.exe"
Name: "{userdesktop}\Plavno"; Filename: "{app}\Plavno.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Plavno.exe"; Description: "{cm:LaunchProgram,Plavno}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurUninstallStepChanged(Step: TUninstallStep);
var
  Code: Integer;
  Data: String;
begin
  if Step = usUninstall then
  begin
    { Закрыть запущенный Plavno, затем убрать его автозапуск и служебные файлы. }
    if Exec(ExpandConstant('{app}\Plavno.exe'), '-quit', '', SW_HIDE, ewWaitUntilTerminated, Code) then
      Sleep(3000);
    Exec(ExpandConstant('{app}\Plavno.exe'), '-cleanup', '', SW_HIDE, ewWaitUntilTerminated, Code);
  end;
  if Step = usPostUninstall then
  begin
    { Данные удаляются только по явному «да», по умолчанию выбрано «нет». }
    Data := ExpandConstant('{userappdata}\Plavno Desktop');
    if DirExists(Data) and not UninstallSilent then
      if MsgBox(CustomMessage('DeleteData'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(Data, True, True, True);
  end;
end;
