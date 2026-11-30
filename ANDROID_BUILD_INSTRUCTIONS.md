# Task Manager - Android APK Build Instructions

## Overview
This document explains how to build the Task Manager Android APK using the configured GitHub Actions workflow.

## Automatic Build (Recommended)
The project includes a GitHub Actions workflow that automatically builds the APK:

1. **Trigger the workflow**:
   - Go to the repository on GitHub
   - Navigate to **Actions** tab
   - Select **Build Task Manager Android APK**
   - Click **Run workflow** → **Run workflow**

2. **Download the APK**:
   - Wait for the workflow to complete (5-15 minutes)
   - Go to the workflow run page
   - Download the `TaskManager-Debug-APK` artifact
   - The APK will be named like `app-debug.apk`

## Manual Local Build (If you have Android SDK)

### Prerequisites
- Node.js 20+
- Android SDK (API 34)
- Gradle 8.5+
- Java 17+

### Steps
```bash
# 1. Navigate to client directory
cd client

# 2. Install dependencies
npm install

# 3. Build the web application
npm run build

# 4. Initialize Capacitor (first time only)
npm run cap:init
npm run cap:add:android

# 5. Copy web assets to Android project
npm run cap:copy

# 6. Sync Capacitor plugins
npm run cap:sync

# 7. Build the Android APK
cd android
./gradlew assembleDebug
```

### Output Location
The debug APK will be at:
```
client/android/app/build/outputs/apk/debug/app-debug.apk
```

For release APK (requires signing keystore):
```
client/android/app/build/outputs/apk/release/app-release.apk
```

## GitHub Actions Release Build
To enable release APK builds, add these secrets to your GitHub repository:

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Add the following secrets:
   - `ANDROID_KEYSTORE_BASE64` - Base64 encoded keystore file
   - `ANDROID_KEYSTORE_PASSWORD` - Keystore password
   - `ANDROID_KEY_ALIAS` - Key alias
   - `ANDROID_KEY_PASSWORD` - Key password

To generate a keystore:
```bash
keytool -genkeypair -v -keystore keystore.jks -alias taskmanager -keyalg RSA -keysize 2048 -validity 10000
base64 -i keystore.jks -o keystore.b64
```

## App Configuration

- **App Name**: Task Manager
- **Package ID**: com.kyro.taskmanager
- **Min SDK**: 24 (Android 7.0)
- **Target SDK**: 34 (Android 14)
- **Compile SDK**: 34

## Features Preserved in APK
- ✅ Complete offline functionality with IndexedDB
- ✅ All task management features (CRUD, priorities, categories, recurring tasks)
- ✅ Spreadsheet-style dashboard and analytics
- ✅ Calendar views
- ✅ Data export/import (JSON backup/restore)
- ✅ PWA capabilities
- ✅ Premium minimalist UI with pastel color scheme
- ✅ Responsive design for all screen sizes

## Installation on Device

### For Debug APK:
1. Transfer `app-debug.apk` to your Android device
2. Enable **Install from Unknown Sources** in Settings → Security
3. Open the APK file to install
4. Launch "Task Manager" from app drawer

### For Release APK:
Same process, but uses the signed release APK.

## Troubleshooting

### Build Fails with "SDK not found"
Ensure `ANDROID_HOME` is set and Android SDK is installed:
```bash
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/tools
export PATH=$PATH:$ANDROID_HOME/tools/bin
export PATH=$PATH:$ANDROID_HOME/platform-tools
```

### Gradle Permission Denied
```bash
chmod +x android/gradlew
```

### Capacitor Sync Issues
```bash
cd client
rm -rf android
npm run cap:add:android
npm run cap:sync
```

### Clear Build Cache
```bash
cd client/android
./gradlew clean
./gradlew assembleDebug
```

## Project Structure
```
freellmapi/
├── .github/workflows/
│   └── build-android-apk.yml     # GitHub Actions workflow
├── client/
│   ├── capacitor.config.ts       # Capacitor configuration
│   ├── package.json              # Updated with Capacitor scripts
│   ├── vite.config.ts            # Vite build config
│   ├── public/icons/             # App icons
│   └── src/pages/task-manager/   # Task Manager source code
└── ANDROID_BUILD_INSTRUCTIONS.md # This file
```

## Verification Checklist
After building, verify the APK:
- [ ] App launches without crashes
- [ ] Dashboard loads with metrics
- [ ] Task creation works offline
- [ ] Data persists after app restart
- [ ] Calendar view displays correctly
- [ ] Analytics charts render
- [ ] Settings accessible
- [ ] Export/import functions work

## Support
If you encounter issues:
1. Check GitHub Actions logs for build errors
2. Verify all dependencies are installed
3. Ensure Android SDK version matches (API 34)
4. Try cleaning and rebuilding

The debug APK is fully functional for testing. For Play Store distribution, use the release build with proper signing.