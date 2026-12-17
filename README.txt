MECHANICAL ENGINEERING RPG — MOBILE EDITION
==========================================

This is an updated mobile-first Progressive Web App (PWA) built on the existing
Ashen Mechanical RPG project. It is designed for Android phones in portrait
orientation and remains usable offline after the first successful load.

WHAT'S INCLUDED
---------------
- Existing Ashen RPG character, XP, Mana, HP, runes, regions and armory.
- 1,000 additional GATE+/ISRO-level mechanical engineering numericals
  (100 in each of the 10 engineering regions).
- Numerical-answer input with a tolerance check, alongside MCQs.
- Adaptive question selection based on recent accuracy and weak concepts.
- Three-question Daily Trial, designed for a short 3–5 minute session.
- Five-question Region Warden boss encounter.
- Forgotten Knowledge review queue for incorrect answers.
- Nemesis Ledger for concepts missed repeatedly.
- Skill Tree with unlock conditions based on XP, runes, attempts and accuracy.
- Shared XP across Engineering and Intuition, with Mana remaining independent.
- Bottom mobile navigation, touch-sized controls and responsive screens.
- Automatic local save; there is no export/import system in this edition.
- PWA manifest, service worker, and 192/512 px app icons.

FILES
-----
index.html              Main game interface and existing game content
numericals.js           1,000 advanced engineering numerical questions
rpg.js                  New RPG systems and mobile navigation
sw.js                   Offline caching and service-worker update logic
manifest.webmanifest    Installable PWA metadata
icon.svg                Vector app icon
icon-192.png            PWA icon
icon-512.png            PWA icon

INSTALL / UPDATE ON ANDROID
---------------------------
1. Upload/extract every file in this package together into the same folder on
   your existing HTTPS static host. Keep the filenames unchanged.
2. Open the hosted index.html in Chrome on your Android phone.
3. Refresh once while online so the new files and question bank are cached.
4. Open Chrome's menu and choose "Install app" or "Add to Home screen".
5. Launch the installed app. After the first successful online load, the game
   shell and question bank can be used offline.

IMPORTANT
---------
- A service worker requires HTTPS (or localhost). Opening index.html directly
  as a file will not enable PWA installation or offline caching.
- Keep all package files in the same folder. Do not rename numericals.js or
  rpg.js; index.html loads them by those exact names.
- Progress is saved in the browser's local storage on this device. Clearing
  Chrome site data or uninstalling/clearing the browser profile may erase it.
- When updating, overwrite the old app files with this complete package. The
  service worker uses a new cache version and removes the previous cache.
- The game is an exam-preparation aid. Verify any disputed solution against
  standard texts or official exam material; generated questions can contain
  errors and should not replace rigorous checking.


ANIMATION UPDATE
- Added subtle drifting ash/ember ambience and title glow.
- Added animated world selection, touch feedback, question entrance, staggered answers, correct-hit and incorrect-hit effects.
- Added boss-panel entrance, health-bar gleam, reward sigil fanfare, and mobile navigation feedback.
- Respects the device's Reduce Motion accessibility setting.
- Service worker cache version bumped so GitHub Pages clients fetch the updated interface.


TARNISHED COMBAT UPDATE (v10)
-----------------------------
- Added a mobile-responsive pixel-art warrior vs boss battlefield to normal
  Engineering / Intuition questions and challenge encounters.
- Warrior weapon art and equipment label change with the equipped Armory relic
  (Rusted Greatblade, Caliper Fang, Torque Cleaver or Astrolabe Saber).
- Correct answers trigger a lunge, slash, pixelated crimson hit particles and
  boss-health reduction. Region guardians are defeated after five successful
  strikes; the next guardian then takes their place.
- A 60-second per-question timer is shown. When it expires, the boss performs
  one counterattack that removes 5 HP for that question. Wrong answers also
  trigger a counter animation and cost HP.
- At 0 HP, the encounter pauses and a revision/death panel displays the
  question and explanation. Read it, then return to the world with half HP
  (minimum 30).
- Updated the visual palette to storm-slate, tarnished silver, muted moss and
  restrained crimson instead of bright gold.
- Respects prefers-reduced-motion.
