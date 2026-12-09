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

- New screenshots the manual asked for: the app device list showing a WhalePi unit, and a better
  Summary screenshot.
- Checklist spreadsheet and Memento database: link to them once they are published somewhere.

# Update from V2 of the manual (December 2026)

Source: `GREENPEACE_Autonomous drifting hydrophone manual_V2_Dec2026.docx`. V2 is a drifter field
manual only: the software sections (installing, WhalePi Host, deleting files, settings, terminal) were
removed, so the User Guide is now the only place they are written up.

## Brought over

- Tracker set-up (V2 §5) into Appendix A of `drifter-guide.qmd`: subscriptions and activation times,
  portals, batteries, the Iridium Edge magnet and two-way messaging, DogTrace set-up, and why not AIS.
- A callout to start satellite subscriptions several days early.
- Terminal weight (about 6 kg of chain) with its photo.
- A backup handheld GPS on the boat; hitching a rope to the drifter on recovery; drying connectors
  before refitting blanking plugs.
- The hardware appendix (V2 §8) as "Building the buoy" on `drifter.qmd`.
- The PAMGuard data storage help link in the User Guide.
- New photos, resized, in `images/manual/`: `terminal-weight`, `iridium-edge-lid`, `smartone`,
  `dogtrace-kit`, `pam-drum-lid-wiring`, `pam-drum-lid`, `pam-drum-battery`.

## Left out on purpose

- Personal contact emails (section 7.0) — need the people's agreement first.
- The Rock7 login screenshot (shows a username), the SMARTOne invoice, and the SPOT product image
  (probably Globalstar's marketing photo).
- V2 gives the same battery advice for SMARTOne as for SPOT (lithium or NiMH). The site keeps lithium
  only for SMARTOne, as in the earlier manual. Check which is right.

## Waiting for the team

- **Battery storage:** V2 says remove the battery and store it separately; the site says the drum is a
  good place to keep it.
- **Deployment order:** V2 fits the keel weight near the end (step 12); the site does it at step 8 and
  has extra steps (tie to float string, app screenshot, LoRa check before leaving).
- **LoRa tracker in use:** V2's procedures use DogTrace; the site's pre-deployment checks use Meshtastic.
- **"Check voltage value in App"** is a new V2 check. Confirm the app shows battery voltage before adding
  it to the checklists.
- The open comment "Supply a psfx file? And what should the user be looking for?"

## Errors in V2 to report back

- "768 samples per second" (should be 384 kHz), "WhalePi Hub" (WhalePi Host), "whlPi_13", and "type any
  BASH command" in the Terminal tab (it takes WhalePiDog commands).
- Placeholders still in: "Possible Diag or table…" and "NEED NEW SCREENSHOT".
- V2 uses the site's dark diagrams, which print badly. Light versions are in `diagrams/*_light.svg`.
