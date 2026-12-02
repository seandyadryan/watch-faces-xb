# XB Watch Faces

XB is an independent, gaming-inspired digital dial with Volt, Ice, Ember, and Mono accents, two configurable short-text complications, and a simplified always-on display. Wear OS handles the time format and complication providers. The Android companion previews the four colors and includes setup and support.

## Build

Open this project in Android Studio with Android SDK 36 and JDK 17 or newer. Set the SDK path in the IDE or via the Android SDK environment. Run:

```bash
./gradlew :wear:assembleDebug :wear:bundleDebug :wear:lintDebug :companion:assembleDebug :companion:lintDebug
```

| Module | Minimum | Target | Version code | Play track |
| --- | --- | --- | --- | --- |
| `:wear` | Wear OS 4 / API 33 | API 35 | 360100001 | Dedicated Wear OS |
| `:companion` | Android 11 / API 30 | API 36 | 360000001 | Mobile |

Both bundles use `com.deploydulupulangnanti.xbwatchfaces` and the same upload key. The Wear bundle contains only Watch Face Format v1 resources. The companion uses native Kotlin and Jetpack Compose. Galaxy Watch7 ships with Wear OS 5 and falls within the supported Wear OS range.

For signed release bundles on Windows:

```powershell
.\tools\build-release.ps1
```

The script prompts for the upload password and writes both signed AABs to `artifacts/`. The default keystore path is `D:\KEYSTORE\xbwatchfaces.jks`, alias `xbwatchfaces`.

## Play release

- Use the two AABs in their respective form-factor tracks under one listing with Play App Signing. Select paid pricing, eligible distribution countries, and the appropriate watch-face category tags before production rollout.
- Copy the English listing and release notes from [listing.md](assets/play/en-US/listing.md). Set developer to **PT Deploy Dulu Pulang Nanti** and support email to **seandyadryan2@gmail.com**.
- Use the public [privacy policy](https://seandyadryan.github.io/watch-faces-xb/). Review the Data safety form against the actual app builds and policy.
- Upload the MP4 to YouTube as Public or Unlisted. Keep ads disabled and age restriction off, then place its YouTube URL in Play Console.

| Asset | Location |
| --- | --- |
| 512 × 512 icon and 1024 × 500 feature graphic | [en-US](assets/play/en-US) |
| 4 phone captures and 4 annotated device mockups | [Phone](assets/play/en-US/phone) · [Framed](assets/play/en-US/phone-framed) |
| 3 foldable captures | [Foldable](assets/play/en-US/foldable) |
| 4 Chromebook or desktop form-factor captures | [Desktop](assets/play/en-US/desktop) |
| 4 captures per tablet size | [7-inch](assets/play/en-US/tablet-7) · [10-inch](assets/play/en-US/tablet-10) |
| 5 direct Wear OS captures | [Wear OS](assets/play/en-US/wear-os) |
| 24-second silent English preview | [MP4](assets/play/en-US/xb-watch-faces-preview.mp4) |

The Android captures show the installed companion. The desktop files show its large-window Android layout. For Wear OS, upload the square unframed captures. When using the framed phone variants, keep the phone UI visible in the first screenshots.

## Verification

`Android verification` in GitHub Actions runs manually on an Ubuntu 24.04 GitHub-hosted runner. It builds and lints both modules, runs Google's Watch Face Format schema and memory validators, and uploads debug APKs. Pushing commits does not trigger the Android workflow.

The asset generator uses actual emulator captures. To check the checked-in assets and listing lengths:

```powershell
uv run --no-project --with pillow python tools/prepare-play-media.py --verify-only
```

The feature graphic, framed phone artwork, and preview video use an original studio plate generated with OpenAI ImageGen, copied to [assets/source/studio-plate.png](assets/source/studio-plate.png). Prompt: “Create one understated dark photographic background plate for a premium gaming-inspired smartwatch store banner. Ultra-wide horizontal 2:1 composition. Very dark black-green studio environment. A broad subdued acid green strip light grazing a fine brushed-anodized-metal worktop on the bottom-right only, almost black on left and center for separate product and typography overlay. Clean modern industrial product-photography art direction. Extremely restrained highlights, no visual clutter, no vignettes that crush detail, no bright flare, no objects, no smartwatch, no typography or logos. Deliver just the photography backdrop.”
