@echo off
echo ==========================================
echo   Building and Installing Smart Apartment
echo ==========================================

:: Set JAVA_HOME to the correct JDK to avoid build errors
set JAVA_HOME=C:\Program Files\Android\Android Studio\jbr

:: Set ADB path
set ADB="C:\Users\mothi\AppData\Local\Android\Sdk\platform-tools\adb.exe"

echo.
echo [1/3] Building the APK...
call .\gradlew assembleDebug

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Build failed! Please check the errors above.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [2/3] Installing APK to connected device via USB Debugging...
echo Make sure your device is connected and USB Debugging is enabled!
%ADB% install -r app\build\outputs\apk\debug\app-debug.apk

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Installation failed! Make sure your device is connected via USB and unlocked.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [3/3] Launching the app on your device...
%ADB% shell am start -n com.example.smartappartment/.LoginActivity

echo.
echo ==========================================
echo   Success! The app should now be open.
echo ==========================================
pause
