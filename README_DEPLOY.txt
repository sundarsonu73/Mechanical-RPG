MECHANICAL RPG — UPDATED BUILD

Files required by the updated app:
- index.html          Main app (replace the existing file)
- numericals.js       New 1,000-question numerical bank (add beside index.html)
- sw.js               Updated offline cache worker (replace the existing file)

Optional source:
- generate_numericals.py   Regenerates numericals.js using Python 3; no third-party packages required.

Deployment:
1. Extract the ZIP into the root of your existing GitHub Pages project.
2. Replace index.html and sw.js; add numericals.js in the same folder.
3. Keep the existing manifest.webmanifest and icon.svg files from your project.
4. Commit and push. The service-worker cache was versioned to v4 so the numerical bank is cached with the new build.
5. Reload the site. If an old page remains open, close it and reopen after the service worker updates.

What changed:
- Added exactly 100 numerical trials to each of the 10 Engineering subjects (1,000 total).
- Questions are labelled GATE+ / DIFFICULT and cover 10 calculation archetypes per subject, each with different data sets.
- Approximately 75% use NAT-style typed numerical answers and 25% use MCQ format.
- Numerical answers are checked with a tolerance; worked solutions are shown after submission.
- New numerical trials award 150 base XP.
- Existing question order and completion keys are preserved; added trials follow the original 10 questions in each Engineering subject.
- Added a compact pixel-art knight avatar and equipped weapon/level readout in Character.
- The build is lightweight; the three runtime files are well below the 50 MB limit.

Note: the ZIP does not include manifest.webmanifest or icon.svg because those were not among the supplied source files. Retain the existing copies in your deployed project.
