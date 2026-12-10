@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Actualizar Recambios instalado desde V0.2.8 a V0.2.9

echo.
echo ================================================
echo  RECAMBIOS V0.2.9 - ACTUALIZACION DESDE V0.2.8
echo ================================================
echo.
set "INSTALADO=%LOCALAPPDATA%\Programs\Recambios\Recambios.exe"
if not exist "%INSTALADO%" goto sin_instalacion
tasklist /FI "IMAGENAME eq Recambios.exe" /NH 2>nul | find /I "Recambios.exe" >nul
if not errorlevel 1 goto abierto

set "PYTHON=python"
where py >nul 2>nul
if not errorlevel 1 set "PYTHON=py -3"

echo [1/3] Haciendo copia preventiva de inventarios y fotos...
%PYTHON% "%~dp0copia_previa_actualizacion.py"
if errorlevel 1 goto error_backup

echo [2/3] Preparando instalador Windows a partir del codigo...
call "%~dp0CREAR_INSTALADOR_WINDOWS.bat"
if errorlevel 1 goto error_build
if not exist "%~dp0salida_instalador\Recambios_Instalador_V0_2_9_Windows.exe" goto error_build

echo [3/3] Ejecutando el instalador de actualizacion...
echo   Conservara el mismo AppId y la carpeta de datos.
echo   NO desinstales ni borres la carpeta Datos.
start "" /wait "%~dp0salida_instalador\Recambios_Instalador_V0_2_9_Windows.exe"
if errorlevel 1 goto error_setup

echo.
echo Instalador cerrado. Abre Recambios y comprueba la V0.2.9.
echo La prueba real de funcionamiento se realiza en este Windows.
pause
exit /b 0

:sin_instalacion
echo ERROR: no se encuentra la instalacion anterior en:
echo "%INSTALADO%"
echo Para una instalacion nueva usa el ZIP COMPLETO, no este actualizador.
pause
exit /b 2

:abierto
echo ERROR: Recambios.exe sigue abierto.
echo Cierra la aplicacion antes de actualizar para proteger la base SQLite.
pause
exit /b 3

:error_backup
echo ERROR: No se pudo crear/verificar la copia preventiva.
echo La instalacion NO se ha modificado. Corrige el problema antes de continuar.
pause
exit /b 4

:error_build
echo ERROR al compilar. La instalacion actual sigue intacta.
echo No borres tus datos ni desinstales Recambios.
pause
exit /b 5

:error_setup
echo El instalador ha devuelto un error o ha sido cancelado.
echo No borres Datos. Puedes ejecutar de nuevo este actualizador.
pause
exit /b 6
