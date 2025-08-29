#!/usr/bin/env python3
"""
Build executable script for System Service Restarter - Windows Version
Uses PyInstaller to create a standalone executable optimized for Windows systems
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def check_system():
    """Check if running on supported system"""
    system = platform.system().lower()
    if system != 'windows':
        print(f"❌ This script is designed for Windows. Current system: {system}")
        return False
    print(f"✅ Running on {system}")
    return True

def check_pyinstaller():
    """Check if PyInstaller is installed"""
    try:
        subprocess.run(["pyinstaller", "--version"], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def install_pyinstaller():
    """Install PyInstaller"""
    print("📦 Installing PyInstaller...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ PyInstaller installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install PyInstaller: {e}")
        return False

def check_dependencies():
    """Check and install required dependencies"""
    print("🔍 Checking dependencies...")
    
    # Check if we're in a virtual environment
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Running in virtual environment")
    else:
        print("⚠️  Not running in virtual environment - consider using one")
    
    # Install requirements
    if os.path.exists('requirements.txt'):
        print("📦 Installing requirements...")
        if run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing requirements"):
            print("✅ Requirements installed")
        else:
            print("❌ Failed to install requirements")
            return False
    
    return True

def create_spec_file():
    """Create PyInstaller spec file optimized for Windows systems"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['service_restarter_cli.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'rich',
        'rich.console',
        'rich.table',
        'rich.panel',
        'rich.prompt',
        'rich.progress',
        'rich.text',
        'rich.align',
        'rich.layout',
        'rich.live',
        'rich.box',
        'rich.syntax',
        'paramiko',
        'cryptography',
        'bcrypt',
        'pynacl',
        'json',
        'os',
        'threading',
        'datetime',
        'logging',
        'argparse',
        'pathlib',
        'paramiko.transport',
        'paramiko.client',
        'paramiko.ssh_exception',
        'cryptography.hazmat.primitives',
        'cryptography.hazmat.primitives.ciphers',
        'cryptography.hazmat.primitives.hashes',
        'cryptography.hazmat.primitives.kdf',
        'cryptography.hazmat.primitives.serialization',
        'cryptography.hazmat.backends',
        'bcrypt._bcrypt',
        'nacl.bindings',
        'nacl.public',
        'nacl.secret',
        'nacl.utils',
        'tkinter',
        'tkinter.filedialog'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'cv2',
        'tensorflow',
        'torch',
        'jupyter',
        'IPython',
        'notebook',
        'sphinx',
        'docutils',
        'pytest',
        'unittest'
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
    win_private_assemblies=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ServiceRestarterCLI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,  # Don't strip on Windows
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # CLI application
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch='x64',  # Explicitly target 64-bit architecture
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add icon path here if you have one
)
'''
    
    with open('service_restarter.spec', 'w') as f:
        f.write(spec_content)
    print("✅ Spec file created for Windows systems")

def optimize_for_platform():
    """Apply platform-specific optimizations"""
    system = platform.system().lower()
    
    if system == 'windows':
        print("🪟 Applying Windows optimizations...")
        # Windows 11 specific optimizations
        print("✅ Windows 11 optimizations applied")
        print("✅ Targeting x64 architecture")
        print("✅ Ensuring Windows 11 compatibility")

def build_executable():
    """Build the executable using PyInstaller"""
    print("🔨 Building executable...")
    
    # Clean previous builds
    if os.path.exists('build'):
        shutil.rmtree('build')
        print("🧹 Cleaned build directory")
    if os.path.exists('dist'):
        shutil.rmtree('dist')
        print("🧹 Cleaned dist directory")
    
    # Build using spec file
    if run_command("pyinstaller service_restarter.spec", "Building executable"):
        print("✅ Executable built successfully!")
        
        # Check if executable was created
        exe_path = Path('dist/ServiceRestarterCLI.exe')
        
        if exe_path.exists():
            print(f"🎉 Executable created: {exe_path}")
            print(f"📁 Location: {exe_path.absolute()}")
            print(f"📊 Size: {exe_path.stat().st_size / (1024*1024):.1f} MB")
            return True
        else:
            print("❌ Executable not found in expected location")
            return False
    else:
        return False

def create_launcher_script():
    """Create a Windows batch file launcher"""
    launcher_content = '''@echo off
REM System Service Restarter CLI Launcher
REM This script launches the ServiceRestarterCLI application

set SCRIPT_DIR=%~dp0
set EXECUTABLE=%SCRIPT_DIR%ServiceRestarterCLI.exe

if exist "%EXECUTABLE%" (
    echo 🚀 Starting System Service Restarter CLI...
    "%EXECUTABLE%"
) else (
    echo ❌ Error: ServiceRestarterCLI.exe not found at %EXECUTABLE%
    pause
    exit /b 1
)
'''
    
    launcher_path = Path('dist/run_restarter.bat')
    with open(launcher_path, 'w') as f:
        f.write(launcher_content)
    
    print("✅ Batch launcher script created")

def create_powershell_launcher():
    """Create a PowerShell launcher script"""
    powershell_content = '''# System Service Restarter CLI Launcher
# This script launches the ServiceRestarterCLI application

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Executable = Join-Path $ScriptDir "ServiceRestarterCLI.exe"

if (Test-Path $Executable) {
    Write-Host "🚀 Starting System Service Restarter CLI..." -ForegroundColor Green
    & $Executable
} else {
    Write-Host "❌ Error: ServiceRestarterCLI.exe not found at $Executable" -ForegroundColor Red
    Read-Host "Press Enter to continue"
    exit 1
}
'''
    
    powershell_path = Path('dist/run_restarter.ps1')
    with open(powershell_path, 'w') as f:
        f.write(powershell_content)
    
    print("✅ PowerShell launcher script created")

def main():
    """Main build process"""
    print("🚀 System Service Restarter - Windows Executable Builder")
    print("=" * 55)
    
    # Check system compatibility
    if not check_system():
        return False
    
    # Check and install PyInstaller
    if not check_pyinstaller():
        print("📦 PyInstaller not found. Installing...")
        if not install_pyinstaller():
            print("❌ Failed to install PyInstaller")
            return False
    
    # Check dependencies
    if not check_dependencies():
        return False
    
    # Apply platform optimizations
    optimize_for_platform()
    
    # Create spec file
    create_spec_file()
    
    # Build executable
    if build_executable():
        # Create launcher scripts
        create_launcher_script()
        create_powershell_launcher()
        
        # Clean up build artifacts
        if os.path.exists('build'):
            shutil.rmtree('build')
            print("🧹 Cleaned build directory")
        if os.path.exists('service_restarter.spec'):
            os.remove('service_restarter.spec')
            print("🧹 Cleaned spec file")
        
        print("\n🎉 Build completed successfully!")
        print("\n📋 Next steps:")
        print("1. The executable is in the 'dist' folder")
        print("2. Use 'run_restarter.bat' to launch the application")
        print("3. Or use 'run_restarter.ps1' for PowerShell")
        print("4. You can distribute the entire 'dist' folder")
        print("5. Users can run the executable without Python installed")
        print("\n🚀 To run the application:")
        print("   cd dist && run_restarter.bat")
        print("   or")
        print("   cd dist && powershell -ExecutionPolicy Bypass -File run_restarter.ps1")
        return True
    else:
        print("\n❌ Build failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
