# Build Instructions

Guide for building Competitor Monitor Desktop Edition executable.

## Prerequisites

### System Requirements
- **OS:** Windows 10/11, macOS 10.14+, or Linux
- **Python:** 3.10 or higher
- **RAM:** 4GB minimum, 8GB recommended
- **Disk Space:** 500MB for dependencies + build artifacts

### Required Software
- Python 3.10+
- pip (Python package manager)
- Git (for cloning repository)
- Chrome/Chromium browser (for Selenium)

## Installation Steps

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/competitor-analysis-ai.git
cd competitor-analysis-ai
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
# Backend dependencies
pip install -r requirements.txt

# Desktop dependencies
pip install -r requirements-desktop.txt
```

**Verify installation:**
```bash
pip list | grep PyQt6
pip list | grep PyInstaller
pip list | grep selenium
```

### 4. Configure Environment

Create `.env` file from template:

```bash
# Windows
copy env.example .env

# Linux/macOS
cp env.example .env
```

Edit `.env` and add your OpenRouter API key:
```env
OPENROUTER_API_KEY=your_actual_api_key_here
```

**Getting OpenRouter API Key:**
1. Go to [OpenRouter.ai](https://openrouter.ai/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create new API key
5. Copy and paste into `.env`

## Building Executable

### Method 1: Using Build Script (Recommended)

```bash
python desktop/build.py
```

This script:
- Configures PyInstaller with all necessary settings
- Bundles backend package
- Adds hidden imports
- Creates single executable file
- Outputs to `dist/CompetitorMonitor.exe`

**Build output:**
```
dist/
└── CompetitorMonitor.exe  (50-70 MB)
```

### Method 2: Manual PyInstaller

If you need custom build options:

```bash
pyinstaller desktop/main.py \
  --name=CompetitorMonitor \
  --onefile \
  --windowed \
  --add-data="backend:backend" \
  --hidden-import=PyQt6 \
  --hidden-import=requests \
  --clean
```

**Windows:**
```bash
pyinstaller desktop/main.py ^
  --name=CompetitorMonitor ^
  --onefile ^
  --windowed ^
  --add-data="backend;backend" ^
  --hidden-import=PyQt6 ^
  --hidden-import=requests ^
  --clean
```

### Build Options Explained

- `--name`: Output executable name
- `--onefile`: Bundle everything into single EXE
- `--windowed`: Hide console window (use `--console` for debugging)
- `--add-data`: Include backend package in bundle
- `--hidden-import`: Ensure packages are included
- `--clean`: Clean cache before building
- `--icon`: Custom icon file (optional)

## Testing Build

### 1. Test Backend

```bash
# Start backend
python backend/app.py

# Should output:
# 🚀 Starting Competitor Monitor API...
# 📍 Server: http://127.0.0.1:5000
# 🤖 Text Model: anthropic/claude-3-haiku
# 👁️  Vision Model: openai/gpt-4-vision-preview
```

**Test endpoint:**
```bash
curl http://127.0.0.1:5000/api/health
```

### 2. Test Desktop App

```bash
python desktop/main.py
```

**Should see:**
- Main window opens
- Status bar shows "✅ Подключено к backend"
- All 4 tabs are accessible

### 3. Test Executable

```bash
# Make sure backend is running!
python backend/app.py

# In another terminal, run executable
cd dist
./CompetitorMonitor.exe  # Windows
./CompetitorMonitor      # Linux/macOS
```

**Test checklist:**
- [ ] Application launches without errors
- [ ] Connects to backend (green status)
- [ ] Text analysis tab works
- [ ] Image analysis tab works (drag & drop)
- [ ] Parser tab can parse URL
- [ ] History tab loads entries
- [ ] No console errors

## Troubleshooting

### Build Fails

**Error: "Module not found"**
```bash
# Install missing dependencies
pip install -r requirements.txt
pip install -r requirements-desktop.txt

# Clear PyInstaller cache
rm -rf build/ dist/ *.spec
```

**Error: "failed to execute script"**
- Check all hidden imports are included
- Use `--console` flag to see error messages
- Verify all dependencies are installed

### Executable Won't Start

**Windows Defender blocks EXE:**
- Add to exclusions
- Code sign the executable (advanced)

**Missing DLL errors:**
- Install Visual C++ Redistributable
- Download from Microsoft website

**"Backend недоступен" error:**
- Ensure backend is running before starting desktop app
- Check `.env` file exists with valid API key
- Verify port 5000 is not blocked

### Backend Issues

**"OPENROUTER_API_KEY is required":**
```bash
# Check .env file exists
ls .env

# Verify API key is set
cat .env | grep OPENROUTER_API_KEY
```

**Selenium errors:**
```bash
# Update webdriver-manager
pip install --upgrade webdriver-manager

# Test Chrome installation
python -c "from selenium import webdriver; webdriver.Chrome()"
```

**Port 5000 already in use:**
```bash
# Change port in .env
FLASK_PORT=5001

# Or kill process using port 5000
# Windows: netstat -ano | findstr :5000
# Linux: lsof -ti:5000 | xargs kill
```

## Platform-Specific Notes

### Windows

**Building on Windows:**
- Use PowerShell or Command Prompt
- Ensure antivirus doesn't block PyInstaller
- May need to run as Administrator

**Distribution:**
- Create installer with Inno Setup (optional)
- Include `.env.example` for users
- Distribute as ZIP with README

### macOS

**Building on macOS:**
```bash
# Install Xcode Command Line Tools
xcode-select --install

# Build for macOS
python desktop/build.py

# Create .app bundle
pyinstaller desktop/main.py --windowed --name=CompetitorMonitor
```

**Code Signing (optional):**
```bash
codesign -s "Developer ID" dist/CompetitorMonitor.app
```

### Linux

**Building on Linux:**
```bash
# Install system dependencies
sudo apt-get install python3-dev python3-pip

# Build
python3 desktop/build.py

# Make executable
chmod +x dist/CompetitorMonitor
```

**Creating .deb package (optional):**
```bash
# Use fpm or dpkg-deb
fpm -s dir -t deb -n competitor-monitor dist/CompetitorMonitor=/usr/local/bin/
```

## Distribution

### Prepare for Distribution

1. **Test thoroughly**
   ```bash
   # Test all features
   # Check error handling
   # Verify on clean system
   ```

2. **Create distribution package**
   ```
   CompetitorMonitor_v1.0/
   ├── CompetitorMonitor.exe
   ├── env.example
   ├── README.txt
   └── LICENSE.txt
   ```

3. **Write user documentation**
   - Installation steps
   - API key setup
   - Quick start guide
   - Troubleshooting

### Release Checklist

- [ ] Version number updated
- [ ] All tests passing
- [ ] Documentation complete
- [ ] `.env.example` included
- [ ] No sensitive data in build
- [ ] Executable tested on clean system
- [ ] README with instructions
- [ ] LICENSE file included

## Advanced Options

### Custom Icon

```bash
# Create icon file
# icon.ico (Windows) or icon.icns (macOS)

# Build with icon
python desktop/build.py  # Automatically includes if exists
# OR
pyinstaller --icon=desktop/assets/icons/app.ico desktop/main.py
```

### Multiple Files (Not One-File)

```bash
pyinstaller desktop/main.py \
  --name=CompetitorMonitor \
  --windowed \
  # Remove --onefile

# Output:
# dist/CompetitorMonitor/
#   ├── CompetitorMonitor.exe
#   ├── _internal/
#   └── ...
```

### Optimize Size

```bash
# Use UPX compression
pyinstaller --upx-dir=/path/to/upx desktop/main.py

# Remove unnecessary packages
pip uninstall <unused_package>

# Expected sizes:
# --onefile: 50-70 MB
# without --onefile: 100-150 MB (but faster startup)
```

### Include Resources

```bash
pyinstaller \
  --add-data="desktop/assets:assets" \
  --add-data="docs:docs" \
  desktop/main.py
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build Desktop App

on: [push]

jobs:
  build:
    runs-on: windows-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r requirements-desktop.txt
    
    - name: Build executable
      run: python desktop/build.py
    
    - name: Upload artifact
      uses: actions/upload-artifact@v2
      with:
        name: CompetitorMonitor
        path: dist/CompetitorMonitor.exe
```

## Support

If you encounter issues:
1. Check this documentation
2. Read error messages carefully
3. Search existing GitHub issues
4. Create new issue with details:
   - OS and version
   - Python version
   - Full error message
   - Steps to reproduce

---

**Happy Building!** 🚀

