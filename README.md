# Flappy Bird

A tap-to-fly arcade game with original art, three difficulty settings, five obstacle themes, a day–night cycle, and an optional mustachioed potato.

## Install on your phone

Open [the mobile game](https://thomas-physics.github.io/flappy-bird/) while online.

- **Android** — Open in Chrome. Use the three-dot menu, tap **Add to Home screen**, and choose **Install** when shown.
- **iPhone** — Open in Safari. Tap **Share**, then **Add to Home Screen**. Enable **Open as Web App** when shown and tap **Add**.

Launch from the home screen once while online. Wait for **Ready for offline play** before disconnecting. Tap the playfield to flap. Pause and Restart have on-screen buttons.

## Play on your computer

Open the hosted game in your browser, or download `index.html` and open it directly. For the desktop Python version, run `python3 flappy_bird.py` with Tkinter available.

[Download the mobile web app files](https://thomas-physics.github.io/flappy-bird/flappy-bird-mobile.zip). The ZIP can be hosted on any HTTPS static server.

## Android APK

[Download the signed Android APK](https://github.com/Thomas-physics/flappy-bird/releases/latest/download/flappy-bird.apk). Open the downloaded file on Android to install it. The game is bundled and works offline from its first launch.


## Native iPhone build

The native iOS wrapper bundles the game for offline use. On a Mac with Xcode and XcodeGen, run `bash ios/prepare.sh` and open `ios/FlappyBird.xcodeproj`. Select your Apple Developer team in Signing & Capabilities to archive and distribute through App Store Connect. The home-screen web app remains available for iPhone installation.
