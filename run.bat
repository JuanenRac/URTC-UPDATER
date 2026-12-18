@echo off
rem Keep the window open for people, never in automation (CI / URTC_CI).
set "KEEP_OPEN=pause"
if defined CI set "KEEP_OPEN=ver >nul"
if "%URTC_CI%"=="1" set "KEEP_OPEN=ver >nul"
REM HYDRA_UMC_SCRIPT_STANDARD_HEADER_BEGIN
REM *****************************************************************************
REM Project   : URTC-UPDATER
REM Script    : run.bat
REM Purpose   : Runtime workflow for the project entry point.
REM Author    : JuanenRac (Electro Hobby 3D)
REM Email     : electrohobby3d@gmail.com
REM Copyright : (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
REM License   : GPL-3.0-or-later - see LICENSE
REM *****************************************************************************
REM HYDRA_UMC_SCRIPT_STANDARD_HEADER_END
REM Keep the normal .bat entry point convenient while handing the graphical
REM default straight to the silent launcher before any banner is printed.
if "%~1"=="" (
    wscript.exe //B "%~dp0run-gui.vbs"
    exit /b %errorlevel%
)
REM HYDRA_UMC_SCRIPT_STANDARD_BANNER_BEGIN
echo.
echo *****************************************************************************
echo * URTC-UPDATER - run.bat
echo * Mode      : RUN WORKFLOW
echo * Author    : JuanenRac (Electro Hobby 3D)
echo * Email     : electrohobby3d@gmail.com
echo * Copyright : (C) 2026 JuanenRac
echo * License   : GPL-3.0-or-later - see LICENSE
echo * ------------------------------------------------------------------------- *
echo * 1. Resolve the runtime prerequisites declared by this script.
echo * 2. Start the project entry point and forward user arguments unchanged.
echo * 3. Preserve its result and keep an interactive terminal open.
echo *****************************************************************************
echo.
REM HYDRA_UMC_SCRIPT_STANDARD_BANNER_END
REM Runs URTC-UPDATER. Run build.bat first.
REM
REM Usage:
REM   run.bat                          - launch the windowed GUI (default)
REM   run.bat --cli status             - what's installed, its version, GitHub's version
REM   run.bat --cli status --offline   - same, without the GitHub check
REM   run.bat --cli install <project>  - clone + build one project not yet installed
REM   run.bat --cli update  <project>  - pull + rebuild one project already installed
cd /d "%~dp0"

if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe -m urtc_updater.main %*
) else (
    python -m urtc_updater.main %*
)

%KEEP_OPEN%
