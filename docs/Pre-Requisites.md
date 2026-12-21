# Pre-Requisites for Expo / React Native Development with EAS Cloud Build on Mac

This guide explains how to set up your Mac environment for developing and building Android apps using Expo with EAS cloud build.

---

## 1. Install Node.js and npm

Expo requires Node.js and npm.

### Install with Homebrew (recommended)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install node@22
# node@22 is not linked by default: put it first in the PATH
echo 'export PATH="/opt/homebrew/opt/node@22/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

### Verify installation

```bash
node -v
npm -v
```

## 2. Install EAS CLI

EAS CLI is used for cloud builds and submission. Expo CLI comes with the project and is run with `npx expo`: the old global `expo-cli` package is deprecated, do not install it.

```bash
npm install -g eas-cli
```
