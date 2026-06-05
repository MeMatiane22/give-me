; ═══════════════════════════════════════════════════════════
;  GIVE ME — YouTube Downloader
;  Inno Setup Script v1.0
;  კომპილაცია: Inno Setup 6.x  →  iscc GIVE_ME_Setup.iss
; ═══════════════════════════════════════════════════════════

#define AppName      "GIVE ME"
#define AppVersion   "1.0"
#define AppPublisher "Givi Niazashvili"
#define AppURL       "https://github.com/MeMatiane22/give-me"
#define AppExeName   "GIVE_ME.exe"
#define DefaultDir   "{autopf}\GIVE ME"

; ───────────────────────────────────────────────────────────
[Setup]
AppId                    = {{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName                  = {#AppName}
AppVersion               = {#AppVersion}
AppVerName               = {#AppName} v{#AppVersion}
AppPublisher             = {#AppPublisher}
AppPublisherURL          = {#AppURL}
AppSupportURL            = {#AppURL}
AppUpdatesURL            = {#AppURL}

; ── ინსტალაციის ნაგულისხმევი ფოლდერი (მომხმარებელს შეუძლია შეცვალოს)
DefaultDirName           = {#DefaultDir}
DefaultGroupName         = {#AppName}
AllowNoIcons             = yes

; ── გამომავალი .exe
OutputDir                = installer_output
OutputBaseFilename       = GIVE_ME_Setup_v{#AppVersion}
SetupIconFile            = give_me.ico

; ── შეკუმშვა
Compression              = lzma2/ultra64
SolidCompression         = yes
LZMAUseSeparateProcess   = yes

; ── ვიზუალი
WizardStyle              = modern
WizardSizePercent        = 120
WizardResizable          = no

; ── მინიმალური Windows ვერსია (Windows 10)
MinVersion               = 10.0

; ── ადმინი არ სჭირდება (user-level ინსტალაცია)
PrivilegesRequired       = lowest
PrivilegesRequiredOverridesAllowed = dialog

; ── uninstaller
Uninstallable            = yes
UninstallDisplayName     = {#AppName} v{#AppVersion}
UninstallDisplayIcon     = {app}\{#AppExeName}
CreateUninstallRegKey    = yes

; ── registry
AppMutex                 = GIVE_ME_SingleInstance

; ───────────────────────────────────────────────────────────
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

; ───────────────────────────────────────────────────────────
[Tasks]
; Desktop shortcut — ნაგულისხმევად ჩართული
Name: "desktopicon";    Description: "Desktop მალსახმობის შექმნა";    GroupDescription: "დამატებითი პარამეტრები:"; Flags: checkedonce
; Start Menu shortcut — ნაგულისხმევად ჩართული
Name: "startmenuicon";  Description: "Start Menu-ში ჩამატება";        GroupDescription: "დამატებითი პარამეტრები:"; Flags: checkedonce

; ───────────────────────────────────────────────────────────
[Files]
; მთავარი exe
Source: "dist\{#AppExeName}";      DestDir: "{app}"; Flags: ignoreversion

; ლოგოები
Source: "give_me.ico";             DestDir: "{app}"; Flags: ignoreversion
Source: "give_me_logo.png";        DestDir: "{app}"; Flags: ignoreversion

; README (თუ გაქვს)
; Source: "README.txt";            DestDir: "{app}"; Flags: ignoreversion isreadme

; ───────────────────────────────────────────────────────────
[Icons]
; Start Menu
Name: "{group}\{#AppName}";                    Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\give_me.ico"; Tasks: startmenuicon
Name: "{group}\{#AppName} Uninstall";          Filename: "{uninstallexe}";      IconFilename: "{app}\give_me.ico"; Tasks: startmenuicon

; Desktop
Name: "{userdesktop}\{#AppName}";              Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\give_me.ico"; Tasks: desktopicon

; ───────────────────────────────────────────────────────────
[Run]
; ინსტალაციის შემდეგ გაშვება (optional checkbox)
Filename: "{app}\{#AppExeName}"; \
    Description: "GIVE ME-ის გაშვება"; \
    Flags: nowait postinstall skipifsilent

; ───────────────────────────────────────────────────────────
[UninstallDelete]
; ინსტალაციის დროს შექმნილი config ფაილები წაიშლება uninstall-ზე
Type: filesandordirs; Name: "{userappdata}\Local\GIVE_ME"

; ───────────────────────────────────────────────────────────
[Messages]
; ინსტალერის ტექსტების override
BeveledLabel             = GIVE ME v{#AppVersion}
WelcomeLabel1            = მოგესალმებათ GIVE ME-ის ინსტალერი
WelcomeLabel2            = ეს ვიზარდი დაგეხმარებათ GIVE ME YouTube Downloader-ის%nინსტალაციაში.%n%nგამოდით ყველა სხვა პროგრამიდან ინსტალაციამდე.
FinishedLabel            = GIVE ME წარმატებით დაინსტალირდა!%nდახურეთ ეს ვიზარდი.
ClickFinish              = დასრულება
