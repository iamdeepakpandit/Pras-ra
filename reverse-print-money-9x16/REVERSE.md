# Reverse Engineering Notes — 9:16 Vertical Rebuild

- **Source reference:** `media_1796322907068_84966f9c.mp4` (`1280×720`, `30000/1001` fps, `31.131s` / 933 frames)
- **Target canvas:** `1080×1920` (9:16 vertical short), `30000/1001` fps, `31.131s`
- **Method:** Local free HyperFrames rebuild (HTML/CSS/SVG + GSAP + vertical-cropped & inpainted sub-assets + original audio track).

## Scene-by-Scene Breakdown

| Scene | Time (s) | Rebuilt in Code | Cut / Cropped Sub-Assets | Notes |
|---|---|---|---|---|
| `s01_building` | `0.000 – 2.369` | Kinetic typography (`Building is free now.`, `DISTRIBUTION`), chromatic glitch chips, flash burst | `f1_pit_1..5.jpg`, `f1_hold.mp4` (text band inpainted), `arrows.mp4` | Center-cropped to 9:16; original text removed via OpenCV inpaint |
| `s02_distribution` | `2.369 – 4.905` | All 5 search/AI prompt cards (DuckDuckGo, Bing, Google, ChatGPT, Veo/Nano Banana Pro) + glowing amber typing | None (100% HTML/CSS) | Match-cut UI bars stacked cleanly in 9:16 safe band |
| `s03_founders` | `4.905 – 6.673` | 3×3 responsive grid animation, `Most founders rent` overlays, `ATTENTION` RGB + clip-path light sweep | `founder_1..9.jpg` (text on tiles 1, 5, 9 inpainted) | `Archivo Black` used for `ATTENTION` |
| `s04_algorithms` | `6.673 – 13.447` | HUD pills, CRT caption (`replies that never come.`), outline chrome `RACKS` | `matrix_code.mp4`, `sec_cam.mp4`, `chase_bw.mp4`, `keyboard_crt.mp4` (inpainted), `basketball_1..3.mp4`, `snowboard.mp4`, `cash_counter.mp4`, `cash_fan.mp4` | Cut timings synced to `measure cuts` |
| `s05_money_printer_ui` | `13.447 – 16.350` | Full editorial landing page (`Playfair Display`, `JetBrains Mono`, `Inter`), emerald CTA, typed `https://ramp.com`, `3 CHANNELS` icons, punch-in zoom | `washington.png` (blended via `multiply`) | Recomposed into vertical stack above the fold |
| `s06_radar_earth` | `16.350 – 20.621` | Dotted orbital SVG radar rings, glowing colored signal nodes, type-on copy | `earth.png` | Stacked radar/Earth over copy for 9:16 readability |
| `s07_dock_outreach` | `20.621 – 23.824` | Glossy 3D squircle app dock, vector pointer cursor, click ripples, channel pills (`EMAIL`, `LINKEDIN`, `PHONE`) | None (100% HTML/SVG) | Enlarged icons for mobile readability |
| `s08_sleep_pipeline` | `23.824 – 28.462` | Red HUD target rings, clean `While you sleep.`, `Zero Setup` / `Pure Pipeline` 3D perspective card deck, flash burst | `stack_card_1..5.jpg` | Vertical lockup (`Zero`/`Pure` top, 3D deck middle, `Setup`/`Pipeline` bottom) |
| `s09_outro_print_money` | `28.462 – 31.131` | Gold-to-cyan radial portal iris, `Paste your website|`, per-letter `Print money.` assembly and red scatter/blur dissolve | None (100% HTML/CSS/GSAP) | Bundled `Inter` face |

## Fonts Used (Bundled / Cached Google Fonts)
- `Inter`
- `Playfair Display`
- `Archivo Black`
- `JetBrains Mono`
