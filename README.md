# WordBuddy – English Vocabulary Builder App

WordBuddy is an English vocabulary learning app focused on **3000 frequent and useful English words**. It helps learners build a solid vocabulary foundation through images, sounds, and repeated practice.

- **Not a translation app:** WordBuddy prioritizes **correct pronunciation** and auditory memory over direct translation.
- Uses **images and sounds** to stimulate memory and aid recall.
- Implements **Spaced Repetition System (SRS)** — a scientifically proven method to help transfer vocabulary from short-term to long-term memory by reviewing words at optimal intervals.

You can install the app on your Android phone by downloading the APK of the [latest release](https://github.com/sasadangelo/flashcards-app/releases/latest), or using the following QR Code:

![Word Buddy QR Code](docs/img/WordBuddy-QR-Code.png)

## Key Features

- Learn and practice 3000 common English words, grouped in 9 decks from easiest to hardest
- Train your ear with 144 minimal pairs (eat/it, sheep/ship): listen and tell which word you heard
- Enhance your listening and pronunciation skills
- Visual and auditory association to improve retention
- Smart repetition scheduling via SRS to maximize memory consolidation

## Running WordBuddy Locally

### Prerequisites

- Node.js 20 or 22 LTS (Expo SDK 53 is not tested on newer versions)
- npm or yarn
- EAS CLI, only to build the APK (`npm install -g eas-cli`); Expo CLI is used with `npx expo` and does not need a global install

[Check out here how](docs/Pre-Requisites.md) to install them.

### Setup and Run WordBuddy Locally

1. Clone the repository:

```bash
git clone https://github.com/sasadangelo/flashcards-app.git
cd flashcards-app
```

2. Install dependencies:

```bash
npm install
# or
yarn install
```

3. Start the app:

```bash
npx expo start
```

### Run WordBuddy on a Phone

1. On your phone (Android or iOS), install the Expo Go app.
2. Scan the QR code displayed in the terminal or browser to open WordBuddy on your device.

**Notes**:
- Expo Go from the stores runs only the latest Expo SDK. This project uses SDK 53, so Expo Go may refuse to open it: in that case install the APK (see below).
- Your phone and computer must be on the same local network to connect.
- This mode is intended for development and testing, with live reload enabled.
- For production or standalone app installs, use EAS Build to generate APK/AAB files.

### Build WordBuddy APK (Official)

To generate an official Android APK that can be installed on any device:

1. Login to Expo:

```bash
eas login
```

2. Set the new version in `app.config.js` (`version: "0.0.4"`). The Android `versionCode` is increased automatically by EAS.

**Note**: `eas.json` is already in the repository, so `eas build:configure` is not needed.

3. Build the APK using the production profile from eas.json:

```bash
eas build --platform android --profile production
```

4. Monitor the build:
After running the command, EAS will provide a URL to track the build status, for example:

```bash
https://expo.dev/accounts/<your-account>/projects/word-buddy/builds/<build-id>
```

5. Download the APK:
Once the build completes, open the URL provided by EAS and download the APK. You can then install it on your Android device.

6. Attach the APK to the GitHub release, so the link in this README keeps working (EAS download links expire):

```bash
gh release upload <version> WordBuddy-<version>.apk
```

**Notes**:

Make sure your device allows installation from unknown sources.

### Update the app without losing progress

The words you learned are saved on the phone. To keep them when you install a new version:

- Install the new APK **over the old one**: do not uninstall the app first, uninstalling deletes all progress.
- Always build with the `production` profile of the `word-buddy` EAS project. The package name (`org.code4projects.wordbuddy` in `app.config.js`) and the signing key kept by EAS must stay the same, otherwise Android installs it as a different app or refuses the update.
- Progress is saved by card name: if you rename a card, add the old and new name to `RENAMED_CARDS` in `utils/CardMigrations.ts`.

**Note**: `app.config.js` defines the app configuration, the settings in `app.json` are not used.
