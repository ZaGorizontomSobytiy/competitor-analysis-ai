"""Build script for creating executable with PyInstaller."""

import PyInstaller.__main__
import sys
import os
from pathlib import Path


def build():
    """Build desktop application executable."""
    
    print("🚀 Starting build process...")
    print("=" * 60)
    
    # Get project root
    project_root = Path(__file__).parent.parent
    desktop_dir = project_root / 'desktop'
    
    # Build arguments
    args = [
        str(desktop_dir / 'main.py'),
        
        # Output settings
        '--name=CompetitorMonitor',
        '--onefile',
        '--windowed',
        
        # Add backend package
        f'--add-data={project_root / "backend"}{os.pathsep}backend',
        
        # Hidden imports
        '--hidden-import=PyQt6',
        '--hidden-import=PyQt6.QtCore',
        '--hidden-import=PyQt6.QtGui',
        '--hidden-import=PyQt6.QtWidgets',
        '--hidden-import=requests',
        '--hidden-import=desktop.ui',
        '--hidden-import=desktop.ui.tabs',
        '--hidden-import=desktop.ui.widgets',
        '--hidden-import=desktop.services',
        
        # Build options
        '--clean',
        '--noconfirm',
        
        # Console settings
        '--console',  # Keep console for debugging
        
        # Working directory
        f'--workpath={project_root / "build"}',
        f'--distpath={project_root / "dist"}',
        f'--specpath={project_root}',
    ]
    
    # Add icon if exists
    icon_path = desktop_dir / 'assets' / 'icons' / 'app.ico'
    if icon_path.exists():
        args.append(f'--icon={icon_path}')
    
    print("Build arguments:")
    for arg in args:
        print(f"  {arg}")
    
    print("=" * 60)
    print("Building...")
    
    # Run PyInstaller
    try:
        PyInstaller.__main__.run(args)
        print("\n" + "=" * 60)
        print("✅ Build successful!")
        print(f"📦 Executable location: {project_root / 'dist' / 'CompetitorMonitor.exe'}")
        print("=" * 60)
        print("\n⚠️  Note: Make sure backend is running before starting the app:")
        print("   python backend/app.py")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ Build failed: {e}")
        print("=" * 60)
        sys.exit(1)


if __name__ == '__main__':
    build()

