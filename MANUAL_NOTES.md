# Notes on converting the Word manual to `guide.qmd`

Source: `Rev_GREENPEACE_Autonomous drifting hydrophone manualREV.docx`. This file is not part of the
rendered site.

## Left out on purpose

- **Credentials.** The manual contains a Wi-Fi SSID and password, a Gmail address and the Pi user
  password. None of these are on the website. The guide tells readers to choose their own.
- **Editors' comments and open questions**, for example "??", "Need new screenshot", "Tom W, does this
  seem sensible??" and the questions about hostnames and accounts.
- **Internal spreadsheet steps**: the Excel/Access instructions for processing SPOT and Rock7 tracker
  downloads. The guide only says that track data can be downloaded from each portal.
- Placeholder sections with no content yet: the Appendix 3–5 hardware headings, and the "Disadvantages"
  heading for Meshtastic.
- Figures that were marked for replacement: the lid wiring diagrams (image8/9) and the hydrophone array
  diagrams (image69–73). The text descriptions of the arrays are on the Drifter page.

## Corrected or answered from the GitHub READMEs

- Sample rate: the manual says "768 samples per second". The site says 2 channels at 384 kHz.
- Install command: `curl -SSL` changed to `curl -sSL`.
- Settings path: changed to `/home/whalepi/pamguard_pizero/whalepidog_settings.json`.
- `start`/`stop` set `deploy`, which decides whether the unit records again after a power cut
  (from the whalepi_flutter README).
- `copydata` lists the drives first; then `copydata <N>` copies to the chosen one. Recordings go
  into a folder and the database goes to the top level of the drive.
- `deletewav yes` and `deletedatabase yes` need confirming. `deletedatabase` makes a new blank
  database.
- WhalePi Host links now go to `releases/latest`, not the old 1.0.0 release.

## Still to do

- The QR code for the Android app (image67) is reused from the manual. Check that it points to
  the right place.
- New screenshots the manual asked for: the app device list showing a WhalePi unit, and a better
  Summary screenshot.
- Checklist spreadsheet and Memento database: link to them once they are published somewhere.
