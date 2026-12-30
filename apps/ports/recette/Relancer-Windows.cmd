@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "KIT=%~dp0"
set "APP=%KIT%.."
if not "%~1"=="" set "APP=%~1"
for %%I in ("%APP%") do set "APP=%%~fI"
if not exist "%APP%\AI Psyche.exe" goto missing
if not exist "%APP%\resources\python\python.exe" goto missing
if not exist "%APP%\resources\engine\reports\desktop.py" goto missing
if not exist "%KIT%guest_test.py" goto missing
set "RUN=%TEMP%\AI-Psyche-test-%RANDOM%-%RANDOM%"
if exist "%RUN%" goto blocked
mkdir "%RUN%\Local" "%RUN%\Roaming" "%RUN%\Temp" || goto blocked
set "LOCALAPPDATA=%RUN%\Local"
set "APPDATA=%RUN%\Roaming"
set "TEMP=%RUN%\Temp"
set "TMP=%TEMP%"
set "AI_PSYCHE_LLAMA=%APP%\resources\llama\llama-completion.exe"
set "AI_PSYCHE_INSTRUCT_30B="
set "AI_PSYCHE_EXPERT="
set "ELECTRON_RUN_AS_NODE="
set "LOG=%RUN%\resultats.txt"
echo Journal : "%LOG%"
ver >"%LOG%"
echo [1/3] Import, stockage, deux PDF et llama.cpp
pushd "%APP%\resources\engine" || goto blocked
"%APP%\resources\python\python.exe" -E -s -B -u -X utf8 "%KIT%guest_test.py" >>"%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
popd
echo Code moteur %RC% >>"%LOG%"
if not "%RC%"=="0" goto failed
echo [2/3] Pont Electron et lecture des sources
pushd "%APP%" || goto blocked
set "ELECTRON_RUN_AS_NODE=1"
"%APP%\AI Psyche.exe" "%KIT%pont.cjs" >>"%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
set "ELECTRON_RUN_AS_NODE="
popd
echo Code pont %RC% >>"%LOG%"
if not "%RC%"=="0" goto failed
echo [3/3] Controle visuel. Ouvre la carte Lettre personnelle et les deux PDF.
echo Ferme ensuite AI Psyche pour terminer.
echo Ouverture du bureau de recette, traces dans interface.txt >>"%LOG%"
set "ELECTRON_ENABLE_LOGGING=1"
pushd "%APP%" || goto blocked
"%APP%\AI Psyche.exe" --user-data-dir="%RUN%\Bureau" >"%RUN%\interface.txt" 2>&1
set "RC=%ERRORLEVEL%"
popd
echo Code interface %RC% >>"%LOG%"
if not "%RC%"=="0" goto failed
echo Le bilan, le rapport detaille, les extraits et les deux PDF se sont-ils affiches ?
choice /C ON /N /M "O = oui, N = non ou non verifie : "
if errorlevel 2 goto visual
if not errorlevel 1 goto visual
echo Controle visuel confirme par la personne qui teste >>"%LOG%"
echo Test termine. L'inference est simulee.
set "RC=0"
goto finish
:visual
echo Controle visuel non valide >>"%LOG%"
set "RC=2"
:failed
echo Une etape a echoue ou reste a verifier. Code %RC%.
:finish
echo Journal : "%LOG%"
echo Les donnees de test restent dans "%RUN%".
pause
exit /b %RC%
:missing
echo Extrais le dossier Recette-Windows a cote de AI Psyche.exe ou passe le dossier de l'application en argument.
pause
exit /b 4
:blocked
echo Impossible de preparer le profil temporaire. Verifie les chemins et les droits.
pause
exit /b 5
