# WhalePi website

Quarto website for WhalePi: PAMGuard running on a Raspberry Pi as a low-cost acoustic recorder.

| Page | File |
|---|---|
| Home: WhalePi Host, app and firmware links | `index.qmd` |
| WhalePi Firmware: one-line Raspberry Pi install | `firmware.qmd` |
| WhalePi Drifter | `drifter.qmd` |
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
