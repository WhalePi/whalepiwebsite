# WhalePi website

Quarto website for WhalePi: PAMGuard running on a Raspberry Pi as a low-cost acoustic recorder.

**Live site: <https://whalepi.github.io/whalepiwebsite/>**

| Page | File |
|---|---|
| Home: what WhalePi is, plus WhalePi Host, app and firmware links | `index.qmd` |
| WhalePi Firmware: one-line Raspberry Pi install | `firmware.qmd` |
| WhalePi Drifter: hardware, trackers and the standard hydrophone array | `drifter.qmd` |
| User Guide: setting up and using any WhalePi | `guide.qmd` |
| Drifter Field Guide: preparing, deploying, recovering the drifter | `drifter-guide.qmd` |
| Software | `software.qmd` |

Download links (WhalePi Host, Android APK, App Store, installer) are set in `_variables.yml`.
The theme uses the WhalePi Host / phone app palette: `theme/whalepi.scss` and `theme/styles.css`.

## Build

```bash
quarto preview      # live preview
quarto render       # writes the site to _site/
```

## Publishing

Every push to `main` renders the site and publishes it to GitHub Pages at
<https://whalepi.github.io/whalepiwebsite/> (`.github/workflows/publish.yml`). It can also be run by hand from the repository's **Actions** tab.
In the repository settings, **Pages → Build and deployment → Source** must be set to **GitHub Actions**.
The published address is set by `site-url` in `_quarto.yml`; keep the two in step if the repository is renamed or moved.
