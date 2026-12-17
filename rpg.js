/* Mechanical RPG expansion: adaptive encounters, bosses, daily trials, mastery and mobile navigation. */
(() => {
  'use strict';
  const $id = id => document.getElementById(id);
  const TODAY = () => new Date().toLocaleDateString('en-CA');
  const safeArray = v => Array.isArray(v) ? v : [];
  const shuffle = arr => [...arr].sort(() => Math.random() - 0.5);
  const slug = s => String(s || 'unknown').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 42);

  // Add the 1,000 GATE+/ISRO numerical bank to the ten engineering regions.
  const advanced = safeArray(window.advancedNumericals);
  const alreadyAdded = safeArray(bank.eng).some(q => q.source === 'advanced-numerical');
  if (!alreadyAdded) {
    advanced.forEach((q, n) => {
      const item = {
        world: Number(q.world) || 0,
        title: q.title || `Advanced numerical ${n + 1}`,
        level: q.level || 'GATE+ · DIFFICULT',
        q: q.q || '', why: q.why || '', source: 'advanced-numerical',
        type: q.type === 'nat' ? 'nat' : 'mcq',
        answer: Number(q.answer), unit: q.unit || '', tol: Number(q.tol) || Math.max(0.001, Math.abs(Number(q.answer)) * 0.01)
      };
      if (item.type === 'mcq') { item.a = safeArray(q.a); item.c = Number(q.c) || 0; }
      bank.eng.push(item);
    });
  }

  const freshDaily = () => ({ date: TODAY(), attempted: 0, correct: 0, numericalCorrect: 0, challengeDone: false, claimed: {} });
  state.dailyRecord = state.dailyRecord && state.dailyRecord.date === TODAY() ? state.dailyRecord : freshDaily();
  state.weaknesses = state.weaknesses && typeof state.weaknesses === 'object' ? state.weaknesses : {};
  state.reviewQueue = safeArray(state.reviewQueue);
  state.worldStats = state.worldStats && typeof state.worldStats === 'object' ? state.worldStats : {};
  state.lastAnswers = safeArray(state.lastAnswers);
  state.unlockedSkills = safeArray(state.unlockedSkills);
  state.bosses = state.bosses && typeof state.bosses === 'object' ? state.bosses : {};
  state.achievements = safeArray(state.achievements);
  state.regionBattles = state.regionBattles && typeof state.regionBattles === 'object' ? state.regionBattles : {};

  // --- Battlefield, equipped warrior, one-minute counterattacks and revision death gate ---
  const bossTitles = {
    eng: ['The Ashen Warden', 'The Shattered Colossus', 'The Drowned Sentinel', 'The Furnace Revenant', 'The Pale Foundry Knight', 'The Ironbound Executioner', 'The Hollow Artificer', 'The Rusted Saint', 'The Observatory Shade', 'The Nameless Steward'],
    int: ['The Veiled Observer', 'The Logic Devourer', 'The Errant Oracle', 'The Glass Alchemist', 'The Measureless Wraith', 'The False Investigator']
  };
  const weaponNames = { rusted: 'Rusted Greatblade', caliper: 'Caliper Fang', torque: 'Torque Cleaver', astrolabe: 'Astrolabe Saber' };
  let combatInterval = null;
  let combatSeconds = 0;
  let combatAttacked = false;
  let combatContext = 'field';
  let combatQuestion = null;
  let deathContext = 'field';

  function battleKey(m, w) { return `${m}:${w}`; }
  function battleRecord(m, w) {
    const key = battleKey(m, w);
    if (!state.regionBattles[key]) state.regionBattles[key] = { hp: 100, slain: 0 };
    return state.regionBattles[key];
  }
  function roman(n) {
    const vals = [[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']]; let out = '';
    for (const [v, sym] of vals) while (n >= v) { out += sym; n -= v; }
    return out || 'I';
  }
  function weaponShape(id) {
    if (id === 'caliper') return '<path d="M72 50L91 15l4 2-12 37zM67 48L82 13l4 1-7 38z" fill="#b6c1b9"/><path d="M69 48l12-5 2 4-12 6z" fill="#56625d"/><path d="M67 51l8 7-4 4-8-7z" fill="#5a4940"/>';
    if (id === 'torque') return '<path d="M77 53h6v-32h-6z" fill="#747f79"/><path d="M66 15h28v15H66z" fill="#89918a"/><path d="M68 12h24v5H68z" fill="#bac0b6"/><path d="M68 29h24v5H68z" fill="#4e5b56"/><path d="M76 53l8 0 4 8-16 0z" fill="#5a4940"/>';
    if (id === 'astrolabe') return '<path d="M79 5h4v50h-4z" fill="#8e9992"/><path d="M72 9h18v4H72z" fill="#bbc2b8"/><path d="M73 5h4v13h-4zM85 5h4v13h-4z" fill="#6e7b75"/><path d="M91 4a13 13 0 1 1-15 20 10 10 0 1 0 15-20z" fill="#aebbb0"/><path d="M75 54l12 0 3 7H72z" fill="#5b4940"/>';
    return '<path d="M72 47l7-4 14-31-4-3-19 29z" fill="#bbc4bb"/><path d="M68 44l13-13 3 3-13 13z" fill="#69756f"/><path d="M67 47l8 7-4 4-8-7z" fill="#4a3c35"/>';
  }
  function setWeapon(prefix) {
    const group = $id(prefix === 'fieldBattle' ? 'fieldWeapon' : 'challengeWeapon');
    if (group) group.innerHTML = weaponShape(state.equipped || 'rusted');
    const gear = $id(prefix === 'fieldBattle' ? 'fieldGear' : 'challengeGear');
    if (gear) gear.textContent = `${weaponNames[state.equipped] || 'Rusted Greatblade'} · Ashen plate · Tarnished shield`;
  }
  function renderArena(prefix, q, m, w, enemyHP, mode = 'field') {
    const root = $id(prefix); if (!root) return;
    root.classList.remove('strike', 'counter', 'defeated', 'player-fallen', 'world-moss', 'world-frost', 'world-rust', 'world-void');
    root.classList.add((Number(w) % 4 === 0) ? 'world-moss' : (Number(w) % 4 === 1) ? 'world-frost' : (Number(w) % 4 === 2) ? 'world-rust' : 'world-void');
    const bossName = $id(prefix === 'fieldBattle' ? 'fieldBossName' : 'challengeBossName');
    if (bossName) {
      if (mode === 'field') {
        const rec = battleRecord(m, w);
        if (rec.hp <= 0) rec.hp = 100;
        bossName.textContent = `${bossTitles[m]?.[Number(w)] || 'The Ashen Warden'} · ${roman((rec.slain || 0) + 1)}`.toUpperCase();
        enemyHP = rec.hp;
      } else if (mode === 'boss') bossName.textContent = ($id('bossName')?.textContent || 'THE REGION WARDEN').toUpperCase();
      else bossName.textContent = mode === 'review' ? 'THE FORGOTTEN SHADE' : 'THE WANDERING WRAITH';
    }
    const bar = $id(prefix === 'fieldBattle' ? 'fieldEnemyHp' : 'challengeEnemyHp');
    if (bar) bar.style.width = `${Math.max(0, Math.min(100, Number(enemyHP ?? 100)))}%`;
    const playerBar = $id(prefix === 'fieldBattle' ? 'fieldPlayerHp' : 'challengePlayerHp');
    if (playerBar) playerBar.style.width = `${Math.max(0, Math.min(100, state.hp / Math.max(1, state.maxHp) * 100))}%`;
    setWeapon(prefix);
    const event = $id(prefix === 'fieldBattle' ? 'fieldEvent' : 'challengeEvent');
    if (event) { event.textContent = mode === 'review' ? 'The old mistake waits to be understood.' : 'Answer within 60 seconds or the Warden strikes · −5 HP.'; event.className = 'arena-event'; }
    const blood = $id(prefix === 'fieldBattle' ? 'fieldBlood' : 'challengeBlood'); if (blood) blood.innerHTML = '';
  }
  function arenaEvent(prefix, text, kind = '') {
    const event = $id(prefix === 'fieldBattle' ? 'fieldEvent' : 'challengeEvent');
    if (!event) return;
    event.textContent = text; event.className = `arena-event ${kind}`;
  }
  function animateStrike(prefix, defeated = false) {
    const root = $id(prefix); if (!root) return;
    root.classList.remove('counter', 'strike', 'defeated'); void root.offsetWidth;
    root.classList.add('strike');
    if (defeated) root.classList.add('defeated');
    const blood = $id(prefix === 'fieldBattle' ? 'fieldBlood' : 'challengeBlood');
    if (blood) {
      blood.innerHTML = '';
      for (let i = 0; i < 13; i++) {
        const pixel = document.createElement('i'); pixel.className = 'blood-pixel';
        pixel.style.left = `${66 + Math.random() * 20}%`;
        pixel.style.top = `${33 + Math.random() * 34}%`;
        pixel.style.setProperty('--dx', `${Math.round((Math.random() - .5) * 48)}px`);
        pixel.style.setProperty('--dy', `${Math.round((Math.random() - .5) * 34)}px`);
        pixel.style.animationDelay = `${Math.random() * 90}ms`;
        blood.appendChild(pixel);
      }
    }
    window.setTimeout(() => root.classList.remove('strike'), 650);
  }
  function animateCounter(prefix) {
    const root = $id(prefix); if (!root) return;
    root.classList.remove('strike', 'defeated', 'counter'); void root.offsetWidth; root.classList.add('counter');
    window.setTimeout(() => root.classList.remove('counter'), 600);
  }
  function updateArenaHealth(prefix) {
    const bar = $id(prefix === 'fieldBattle' ? 'fieldPlayerHp' : 'challengePlayerHp');
    if (bar) bar.style.width = `${Math.max(0, Math.min(100, state.hp / Math.max(1, state.maxHp) * 100))}%`;
  }
  function stopCombatClock() {
    if (combatInterval) clearInterval(combatInterval);
    combatInterval = null;
  }
  function formatClock(seconds) {
    return `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
  }
  function triggerDeath(q, context, reason) {
    stopCombatClock();
    state.hp = 0; deathContext = context;
    const topic = $id('deathTopic'), prompt = $id('deathPrompt'), explanation = $id('deathExplanation');
    if (topic) topic.textContent = q?.title || 'Return to the fundamentals';
    if (prompt) prompt.textContent = q?.q || 'Revisit the governing principles before returning to the arena.';
    if (explanation) explanation.textContent = q?.why || 'Review the relevant definitions, assumptions, equations and units. Work through the derivation on paper before trying again.';
    const lead = document.querySelector('.death-lead');
    if (lead) lead.textContent = reason === 'timeout' ? 'You hesitated for too long. The Warden struck you down.' : 'Your strength is spent. The lesson remains.';
    if (context === 'challenge') $id('challengeModal')?.classList.add('hide');
    $id('deathOverlay')?.classList.remove('hide');
    save(); render();
  }
  function applyPlayerDamage(amount, prefix, q, context, reason) {
    state.hp = Math.max(0, state.hp - amount);
    animateCounter(prefix);
    arenaEvent(prefix, `THE WARDEN STRIKES · −${amount} HP`, 'hurt');
    updateArenaHealth(prefix); save(); render();
    if (state.hp <= 0) triggerDeath(q, context, reason);
  }
  function startCombatClock(prefix, q, context) {
    stopCombatClock();
    combatSeconds = 0; combatAttacked = false; combatContext = context; combatQuestion = q;
    const clock = $id(prefix === 'fieldBattle' ? 'fieldTimer' : 'challengeTimer');
    if (clock) { clock.textContent = '01:00'; clock.classList.remove('urgent'); }
    combatInterval = window.setInterval(() => {
      combatSeconds++;
      const remaining = Math.max(0, 60 - combatSeconds);
      if (clock) { clock.textContent = formatClock(remaining); clock.classList.toggle('urgent', remaining <= 10 && remaining > 0); }
      if (combatSeconds >= 60 && !combatAttacked) {
        combatAttacked = true;
        stopCombatClock();
        applyPlayerDamage(5, prefix, q, context, 'timeout');
      }
    }, 1000);
  }
  function damageRegionGuardian(q) {
    const rec = battleRecord(map, q.world ?? selectedWorld[map]);
    rec.hp = Math.max(0, Number(rec.hp || 100) - 20);
    const defeated = rec.hp <= 0;
    if (defeated) {
      rec.hp = 0; rec.slain = (rec.slain || 0) + 1;
      state.xp += 45; state.coins += 12;
    }
    const bar = $id('fieldEnemyHp'); if (bar) bar.style.width = `${rec.hp}%`;
    animateStrike('fieldBattle', defeated);
    arenaEvent('fieldBattle', defeated ? 'WARDEN SLAIN · THE FOG RECEDES' : 'A CLEAN STRIKE · THE WARDEN BLEEDS', 'hit');
    return defeated;
  }
  $id('deathReturn')?.addEventListener('click', () => {
    state.hp = Math.max(30, Math.ceil(state.maxHp * .5));
    save(); render();
    $id('deathOverlay')?.classList.add('hide');
    if (deathContext === 'challenge') showExtra('quests');
    else setMap(map);
  });

  function save() {
    try { localStorage.setItem('mechanicalRPGSave', JSON.stringify(state)); }
    catch (err) { console.warn('Save failed', err); }
  }
  function levelValue(q) {
    const s = String(q.level || '').toUpperCase();
    if (s.includes('GATE') || s.includes('ISRO') || s.includes('ELITE')) return 5;
    if (s.includes('DIFFICULT') || s.includes('ADVANCED')) return 4;
    if (s.includes('INTERMEDIATE')) return 3;
    if (s.includes('EASY') || s.includes('BEGINNER')) return 1;
    return 2;
  }
  function qKey(q, m = map) { return `${m}:${q.world}:${slug(q.title)}`; }
  function getStats(m, w) {
    const k = `${m}:${w}`;
    if (!state.worldStats[k]) state.worldStats[k] = { attempted: 0, correct: 0 };
    return state.worldStats[k];
  }
  function addReview(q, m) {
    const id = `${m}:${q.world}:${slug(q.title)}:${Date.now()}`;
    const entry = { id, map: m, world: q.world, title: q.title, level: q.level, q: q.q, why: q.why, type: q.type || 'mcq', answer: q.answer, unit: q.unit, tol: q.tol, a: q.a, c: q.c, mana: q.mana };
    state.reviewQueue.push(entry);
    if (state.reviewQueue.length > 80) state.reviewQueue.shift();
  }
  function recordLearning(q, m, ok) {
    const key = qKey(q, m);
    const w = state.weaknesses[key] || { key, title: q.title, world: q.world, map: m, misses: 0, correct: 0, level: q.level };
    if (ok) w.correct++;
    else { w.misses++; addReview(q, m); }
    state.weaknesses[key] = w;
    const s = getStats(m, q.world); s.attempted++; if (ok) s.correct++;
    state.lastAnswers.push(ok ? 1 : 0); state.lastAnswers = state.lastAnswers.slice(-20);
    state.dailyRecord.attempted++;
    if (ok) {
      state.dailyRecord.correct++;
      if (q.type === 'nat' || q.source === 'advanced-numerical') state.dailyRecord.numericalCorrect++;
    }
    if (!ok && w.misses >= 3 && !state.achievements.includes(`nemesis:${key}`)) {
      state.achievements.push(`nemesis:${key}`);
      if (typeof showResult === 'function') showResult(false, `Nemesis awakened: ${q.title}`);
    }
  }

  // Replace the base encounter picker with an adaptive one while retaining the current save keys.
  start = function () {
    const candidates = bank[map].map((q, i) => ({ q, i }))
      .filter(x => x.q.world === selectedWorld[map] && !state.done.includes(`${map}:${x.i}`));
    if (!candidates.length) {
      $id('missionTitle').textContent = 'Region cleared';
      $id('missionDesc').textContent = 'All available questions in this region have been attempted. Use the Forgotten Knowledge review to revisit mistakes.';
      return;
    }
    const recent = safeArray(state.lastAnswers);
    const accuracy = recent.length ? recent.reduce((a, b) => a + b, 0) / recent.length : 0.65;
    const preferred = recent.length < 5 ? 0 : accuracy >= 0.82 ? 4 : accuracy < 0.55 ? 2 : 3;
    candidates.sort((a, b) => {
      const wa = state.weaknesses[qKey(a.q, map)]?.misses || 0;
      const wb = state.weaknesses[qKey(b.q, map)]?.misses || 0;
      const sa = wa * 2 - Math.abs(levelValue(a.q) - preferred);
      const sb = wb * 2 - Math.abs(levelValue(b.q) - preferred);
      return sb - sa;
    });
    const pool = candidates.slice(0, Math.min(5, candidates.length));
    const picked = recent.length < 5 ? candidates[0] : pool[Math.floor(Math.random() * pool.length)];
    current = picked.q; current.index = picked.i; answered = false;
    $id('mapScreen').classList.add('hide'); $id('gameScreen').classList.remove('hide'); $id('campaignRecord')?.classList.add('hide');
    $id('gameMap').textContent = map === 'eng' ? 'ENGINEERING MAP' : 'SCIENTIST INTUITION MAP';
    $id('difficulty').textContent = current.level || 'FIELD ENCOUNTER';
    $id('qTitle').textContent = current.title || 'Mission';
    $id('question').textContent = current.q || '';
    renderArena('fieldBattle', current, map, selectedWorld[map], null, 'field');
    startCombatClock('fieldBattle', current, 'field');
    $id('feedback').innerHTML = '';
    $id('feedback').className = '';
    $id('continueBtn').classList.add('hide');
    if (current.type === 'nat') {
      $id('answers').innerHTML = `<div class="nat-entry"><label for="natAnswer">Numerical answer ${current.unit ? `(${current.unit})` : ''}</label><input id="natAnswer" inputmode="decimal" type="number" step="any" autocomplete="off" placeholder="Enter your answer"><button class="btn primary" id="submitNat">Submit answer</button><small class="muted">Use a decimal point. Accepted tolerance: ±${Number(current.tol || 0.01).toPrecision(3)} ${current.unit || ''}</small></div>`;
      $id('submitNat').addEventListener('click', () => answer($id('natAnswer').value));
      $id('natAnswer').addEventListener('keydown', e => { if (e.key === 'Enter') answer($id('natAnswer').value); });
      setTimeout(() => $id('natAnswer')?.focus(), 80);
    } else {
      $id('answers').innerHTML = safeArray(current.a).map((a, i) => `<button class="answer" data-i="${i}">${String.fromCharCode(65 + i)}. ${a}</button>`).join('');
      document.querySelectorAll('#answers .answer').forEach(b => b.addEventListener('click', () => answer(Number(b.dataset.i))));
    }
  };

  answer = function (input) {
    if (answered || !current) return;
    let ok, submitted = input;
    if (current.type === 'nat') {
      const value = Number(input);
      ok = String(input).trim() !== '' && Number.isFinite(value) && Math.abs(value - Number(current.answer)) <= Number(current.tol || 0.01);
    } else ok = Number(input) === Number(current.c);
    answered = true;
    stopCombatClock();
    const baseXP = levelValue(current) >= 5 ? 75 : levelValue(current) === 4 ? 60 : levelValue(current) === 3 ? 40 : 25;
    let earned = 0;
    if (ok) {
      let bonus = (state.attrs.focus || 1) * 2;
      if (map === 'eng' && state.equipped === 'caliper') bonus += 5;
      if (map === 'eng' && state.equipped === 'torque') bonus += 10;
      earned = Math.round(baseXP * (1 + bonus / 100));
      state.xp += earned; state.coins += 10; state.correct++; state.streak++;
      state.bestStreak = Math.max(state.bestStreak, state.streak);
      if (map === 'eng') state.engSolved++;
      else { state.intSolved++; state.mana += (current.mana || 10) + (state.attrs.insight - 1) + (state.equipped === 'astrolabe' ? 5 : 0); state.coins += 2; }
      state.hp = Math.min(state.maxHp, state.hp + 2);
    } else {
      state.hp = Math.max(0, state.hp - 5); state.streak = 0;
      animateCounter('fieldBattle');
      arenaEvent('fieldBattle', 'THE WARDEN PUNISHES THE ERROR · −5 HP', 'hurt');
    }
    const bossDefeated = ok ? damageRegionGuardian(current) : false;
    const doneKey = `${map}:${current.index}`;
    if (!state.done.includes(doneKey)) state.done.push(doneKey);
    recordLearning(current, map, ok);
    document.querySelectorAll('#answers .answer').forEach((b, j) => {
      b.disabled = true;
      if (j === Number(current.c)) b.classList.add('correct');
      else if (j === Number(submitted)) b.classList.add('wrong');
    });
    const expected = current.type === 'nat' ? `<p>Expected: <b>${Number(current.answer).toPrecision(6)} ${current.unit || ''}</b></p>` : '';
    $id('feedback').className = `feedback ${ok ? 'good' : 'bad'}`;
    $id('feedback').innerHTML = `<b>${ok ? `Correct · +${earned} XP` : 'Incorrect · −5 HP · Added to Forgotten Knowledge'}</b>${bossDefeated ? '<p><b>Region guardian defeated · +45 XP · +12 runes</b></p>' : ''}${expected}<p>${current.why || ''}</p>${ok && map === 'int' ? `<b>🔮 Mana gained · +${current.mana || 10}</b>` : ''}`;
    $id('continueBtn').classList.remove('hide');
    showResult(ok, ok ? (bossDefeated ? 'Guardian slain · +45 XP · +12 runes' : `+${earned} XP · The boss is wounded`) : 'The boss countered · −5 HP · Mistake saved for revision');
    save(); render(); updateQuestUI(); updateArenaHealth('fieldBattle');
    if (state.hp <= 0) triggerDeath(current, 'field', 'answer');
  };

  // Rebind the start control because the original script registered its first function reference.
  const oldStart = $id('startBtn');
  const newStart = oldStart.cloneNode(true); oldStart.replaceWith(newStart);
  newStart.addEventListener('click', () => start());

  function showExtra(name) {
    stopCombatClock();
    ['mapScreen', 'gameScreen', 'characterScreen', 'armoryScreen', 'questScreen', 'skillScreen', 'campaignRecord'].forEach(id => $id(id)?.classList.add('hide'));
    ['engTab', 'intTab', 'charTab', 'armoryTab'].forEach(id => $id(id)?.classList.remove('active'));
    if (name === 'quests') $id('questScreen').classList.remove('hide');
    if (name === 'skills') $id('skillScreen').classList.remove('hide');
    if (name === 'character') { $id('characterScreen').classList.remove('hide'); $id('charTab').classList.add('active'); }
    if (name === 'armory') { $id('armoryScreen').classList.remove('hide'); $id('armoryTab').classList.add('active'); }
    updateQuestUI(); updateSkillUI();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
  document.querySelectorAll('[data-nav]').forEach(btn => btn.addEventListener('click', () => {
    const nav = btn.dataset.nav;
    document.querySelectorAll('[data-nav]').forEach(b => b.classList.toggle('active', b === btn));
    if (nav === 'eng' || nav === 'int') setMap(nav);
    else showExtra(nav);
  }));
  // Ensure normal map tabs keep the matching dock item highlighted.
  ['engTab', 'intTab'].forEach(id => $id(id).addEventListener('click', () => {
    document.querySelectorAll('[data-nav]').forEach(b => b.classList.toggle('active', b.dataset.nav === (id === 'engTab' ? 'eng' : 'int')));
  }));

  const challenge = { mode: '', pool: [], index: 0, correct: 0, attempted: 0, enemyHp: 100, reviewId: null, current: null, answered: false };
  function openChallenge(mode, pool) {
    challenge.mode = mode; challenge.pool = pool; challenge.index = 0; challenge.correct = 0; challenge.attempted = 0; challenge.enemyHp = 100; challenge.answered = false;
    $id('challengeModal').classList.remove('hide');
    renderChallengeQuestion();
  }
  function startDaily() {
    if (state.dailyRecord.challengeDone) { showResult(true, 'Daily Trial already completed today'); return; }
    const all = [...bank.eng.map(q => ({ ...q, map: 'eng' })), ...bank.int.map(q => ({ ...q, map: 'int' }))];
    const due = all.filter(q => Object.keys(state.weaknesses).some(k => k === qKey(q, q.map)));
    const preferred = shuffle(due).slice(0, 2);
    const seen = new Set(preferred.map(q => `${q.map}:${q.world}:${q.title}`));
    const rest = shuffle(all.filter(q => !seen.has(`${q.map}:${q.world}:${q.title}`)));
    const pool = [...preferred, ...rest].slice(0, 3);
    openChallenge('daily', pool);
  }
  function startBoss() {
    const world = selectedWorld.eng || 0;
    const pool = bank.eng.filter(q => q.world === world).sort((a, b) => levelValue(b) - levelValue(a));
    const harder = pool.slice(0, Math.max(8, Math.ceil(pool.length * 0.45)));
    $id('bossName').textContent = `${engWorlds[world]} · Region Warden`;
    openChallenge('boss', shuffle(harder).slice(0, 5));
  }
  function startReview() {
    if (!state.reviewQueue.length) { updateQuestUI(); return; }
    openChallenge('review', state.reviewQueue.slice(0, 10).map(q => ({ ...q, map: q.map || 'eng' })));
  }
  function renderChallengeQuestion() {
    const q = challenge.pool[challenge.index];
    if (!q) return finishChallenge();
    challenge.current = q; challenge.answered = false;
    $id('challengeMode').textContent = challenge.mode === 'daily' ? 'THE ABYSS · DAILY TRIAL' : challenge.mode === 'boss' ? 'BOSS ENCOUNTER' : 'FORGOTTEN KNOWLEDGE';
    $id('challengeTitle').textContent = challenge.mode === 'boss' ? ($id('bossName').textContent || q.title) : (q.title || 'Trial');
    $id('challengeCount').textContent = `${challenge.index + 1} / ${challenge.pool.length}`;
    $id('challengeQuestion').textContent = q.q;
    renderArena('challengeBattle', q, q.map || 'eng', q.world ?? selectedWorld.eng, challenge.mode === 'boss' ? challenge.enemyHp : 100, challenge.mode);
    startCombatClock('challengeBattle', q, 'challenge');
    $id('challengeFeedback').innerHTML = '';
    $id('challengeNext').classList.add('hide');
    $id('bossHealth').style.width = `${challenge.enemyHp}%`;
    $id('bossHealth').parentElement.classList.toggle('hide', challenge.mode !== 'boss');
    if (q.type === 'nat') {
      $id('challengeAnswers').innerHTML = `<div class="nat-entry"><label for="challengeNat">Numerical answer ${q.unit ? `(${q.unit})` : ''}</label><input id="challengeNat" type="number" inputmode="decimal" step="any" placeholder="Enter answer"><button class="btn primary" id="challengeSubmit">Submit</button></div>`;
      $id('challengeSubmit').addEventListener('click', () => submitChallenge($id('challengeNat').value));
      $id('challengeNat').addEventListener('keydown', e => { if (e.key === 'Enter') submitChallenge($id('challengeNat').value); });
    } else {
      $id('challengeAnswers').innerHTML = safeArray(q.a).map((a, i) => `<button class="answer" data-ci="${i}">${String.fromCharCode(65 + i)}. ${a}</button>`).join('');
      document.querySelectorAll('[data-ci]').forEach(b => b.addEventListener('click', () => submitChallenge(Number(b.dataset.ci))));
    }
  }
  function submitChallenge(input) {
    if (challenge.answered) return;
    const q = challenge.current; if (!q) return;
    const ok = q.type === 'nat'
      ? String(input).trim() !== '' && Number.isFinite(Number(input)) && Math.abs(Number(input) - Number(q.answer)) <= Number(q.tol || 0.01)
      : Number(input) === Number(q.c);
    challenge.answered = true; challenge.attempted++;
    stopCombatClock();
    if (ok) challenge.correct++;
    if (challenge.mode === 'boss' && ok) challenge.enemyHp = Math.max(0, challenge.enemyHp - 20);
    if (ok) {
      animateStrike('challengeBattle', challenge.mode === 'boss' && challenge.enemyHp <= 0);
      arenaEvent('challengeBattle', challenge.mode === 'boss' && challenge.enemyHp <= 0 ? 'THE REGION WARDEN FALLS' : 'A CLEAN STRIKE · PIXELATED BLOOD SPILLS', 'hit');
    } else {
      animateCounter('challengeBattle');
      arenaEvent('challengeBattle', 'THE ENEMY COUNTERS · YOU LOSE YOUR FOOTING', 'hurt');
    }
    const enemyBar = $id('challengeEnemyHp'); if (enemyBar) enemyBar.style.width = `${challenge.mode === 'boss' ? challenge.enemyHp : 100}%`;
    if (challenge.mode !== 'review') {
      recordLearning(q, q.map || 'eng', ok);
      if (!ok) state.hp = Math.max(0, state.hp - (challenge.mode === 'boss' ? 6 : 2));
    }
    if (challenge.mode === 'review') {
      const entry = state.reviewQueue.find(x => x.id === q.id);
      if (ok && entry) { state.reviewQueue = state.reviewQueue.filter(x => x.id !== q.id); state.reviewCleared = (state.reviewCleared || 0) + 1; }
      else if (!ok && entry) entry.reviewFailedAt = TODAY();
      state.xp += ok ? 15 : 0;
    } else if (ok) {
      const xp = challenge.mode === 'boss' ? 20 : 15;
      state.xp += xp; state.coins += challenge.mode === 'boss' ? 3 : 2;
      state.correct++;
      if ((q.map || 'eng') === 'int') { state.intSolved++; state.mana += q.mana || 5; }
      else state.engSolved++;
    }
    const expected = q.type === 'nat' ? `<p>Expected: <b>${Number(q.answer).toPrecision(6)} ${q.unit || ''}</b></p>` : '';
    $id('challengeFeedback').className = `feedback ${ok ? 'good' : 'bad'}`;
    $id('challengeFeedback').innerHTML = `<b>${ok ? 'Hit landed' : 'The enemy strikes back'}</b>${expected}<p>${q.why || ''}</p>`;
    document.querySelectorAll('[data-ci]').forEach((b, i) => { b.disabled = true; if (i === Number(q.c)) b.classList.add('correct'); else if (i === Number(input)) b.classList.add('wrong'); });
    $id('challengeNext').classList.remove('hide');
    $id('challengeNext').textContent = challenge.index + 1 >= challenge.pool.length || (challenge.mode === 'boss' && challenge.enemyHp <= 0) ? 'Conclude encounter' : 'Continue →';
    save(); render(); updateQuestUI(); updateArenaHealth('challengeBattle');
    if (state.hp <= 0) triggerDeath(q, 'challenge', 'answer');
  }
  function finishChallenge() {
    const mode = challenge.mode;
    let title, detail;
    if (mode === 'daily') {
      state.dailyRecord.challengeDone = true;
      const reward = 40 + challenge.correct * 15;
      state.xp += reward; state.coins += 10;
      title = 'DAILY TRIAL CLEARED'; detail = `${challenge.correct}/${challenge.attempted} correct · +${reward} XP`;
    } else if (mode === 'boss') {
      if (challenge.enemyHp <= 0) {
        const w = selectedWorld.eng || 0; state.bosses[w] = (state.bosses[w] || 0) + 1;
        state.xp += 180; state.coins += 30;
        title = 'WARDEN DEFEATED'; detail = `Region boss defeated · +180 XP · +30 runes`;
        if (!state.achievements.includes(`warden:${w}`)) state.achievements.push(`warden:${w}`);
      } else { title = 'YOU WITHDREW'; detail = `Boss HP remaining: ${challenge.enemyHp}% · Train and return.`; }
    } else {
      title = 'MEMORY RESTORED'; detail = `${challenge.correct}/${challenge.attempted} recalled · ${state.reviewQueue.length} remain`;
    }
    $id('challengeMode').textContent = title; $id('challengeTitle').textContent = detail;
    $id('challengeCount').textContent = 'Encounter complete'; $id('challengeQuestion').textContent = 'The record has been updated.';
    $id('challengeAnswers').innerHTML = ''; $id('challengeFeedback').innerHTML = '';
    $id('challengeNext').classList.add('hide'); $id('challengeClose').classList.remove('hide');
    save(); render(); updateQuestUI();
  }
  function closeChallenge() {
    stopCombatClock();
    $id('challengeModal').classList.add('hide'); $id('challengeClose').classList.add('hide');
    showExtra('quests');
  }
  $id('dailyBtn').addEventListener('click', startDaily);
  $id('bossBtn').addEventListener('click', startBoss);
  $id('reviewBtn').addEventListener('click', startReview);
  $id('challengeNext').addEventListener('click', () => { if (challenge.mode === 'boss' && challenge.enemyHp <= 0) finishChallenge(); else { challenge.index++; renderChallengeQuestion(); } });
  $id('challengeClose').addEventListener('click', closeChallenge);
  $id('challengeDismiss').addEventListener('click', closeChallenge);

  const skillData = [
    { id: 'stress', name: 'Stress Mastery', branch: 'Strength', desc: 'Unlocks after 12 SOM attempts and 70% accuracy.', cost: 25, world: 0, map: 'eng', xp: 500 },
    { id: 'thermal', name: 'Thermal Insight', branch: 'Thermal', desc: 'Unlocks after 12 Thermodynamics attempts and 70% accuracy.', cost: 30, world: 3, map: 'eng', xp: 900 },
    { id: 'fluid', name: 'Flow Intuition', branch: 'Fluid', desc: 'Unlocks after 12 Fluid Mechanics attempts and 70% accuracy.', cost: 30, world: 2, map: 'eng', xp: 900 },
    { id: 'numerical', name: 'Numerical Discipline', branch: 'Examcraft', desc: 'Unlocks after 25 advanced numerical attempts and 65% campaign accuracy.', cost: 45, world: null, map: 'eng', xp: 1800 },
    { id: 'scientist', name: 'Scientific Method', branch: 'Intuition', desc: 'Unlocks after 15 Intuition attempts and 70% accuracy.', cost: 25, world: 0, map: 'int', xp: 600 },
    { id: 'deepRecall', name: 'Deep Recall', branch: 'Memory', desc: 'Unlocks after clearing 10 Forgotten Knowledge reviews.', cost: 35, world: null, map: null, xp: 1200 }
  ];
  function skillReady(s) {
    if (state.xp < s.xp || state.coins < s.cost) return false;
    if (s.id === 'numerical') return safeArray(state.lastAnswers).length >= 15 && safeArray(state.lastAnswers).reduce((a,b)=>a+b,0)/Math.max(1,state.lastAnswers.length) >= 0.65;
    if (s.id === 'deepRecall') return (state.reviewCleared || 0) >= 10;
    if (s.id === 'scientist') {
      const vals = Object.entries(state.worldStats).filter(([k]) => k.startsWith('int:')).map(([,v]) => v);
      const attempted = vals.reduce((n,v) => n + v.attempted, 0), correct = vals.reduce((n,v) => n + v.correct, 0);
      return attempted >= 15 && correct / Math.max(1, attempted) >= 0.70;
    }
    const st = getStats(s.map, s.world);
    return st.attempted >= 12 && st.correct / Math.max(1, st.attempted) >= 0.70;
  }
  function updateSkillUI() {
    if (!$id('skillList')) return;
    $id('skillList').innerHTML = skillData.map(s => {
      const unlocked = state.unlockedSkills.includes(s.id), ready = skillReady(s);
      return `<div class="skill-row"><div><div class="eyebrow">${s.branch}</div><b>${s.name}</b><p class="small muted">${s.desc}</p><small class="muted">${s.xp} XP · ${s.cost} runes</small></div><button class="btn ${ready ? 'primary' : ''}" data-skill="${s.id}" ${unlocked || !ready ? 'disabled' : ''}>${unlocked ? 'UNLOCKED' : ready ? 'Unlock' : 'LOCKED'}</button></div>`;
    }).join('');
    document.querySelectorAll('[data-skill]').forEach(b => b.addEventListener('click', () => {
      const s = skillData.find(x => x.id === b.dataset.skill); if (!s || !skillReady(s)) return;
      state.coins -= s.cost; state.unlockedSkills.push(s.id); save(); updateSkillUI(); render(); showResult(true, `${s.name} unlocked`);
    }));
    $id('skillCount').textContent = `${state.unlockedSkills.length} / ${skillData.length} unlocked`;
  }
  function updateQuestUI() {
    const d = state.dailyRecord || freshDaily();
    if ($id('dailyProgress')) $id('dailyProgress').textContent = `${Math.min(3, d.attempted)} / 3 encounters`;
    if ($id('dailyBar')) $id('dailyBar').style.width = `${Math.min(100, d.attempted / 3 * 100)}%`;
    if ($id('reviewCount')) $id('reviewCount').textContent = state.reviewQueue.length;
    if ($id('dailyBtn')) { $id('dailyBtn').disabled = !!d.challengeDone; $id('dailyBtn').style.opacity = d.challengeDone ? '.55' : '1'; }
    const nemeses = Object.values(state.weaknesses).filter(w => w.misses >= 3).sort((a,b)=>b.misses-a.misses).slice(0,4);
    $id('nemesisList').innerHTML = nemeses.length ? nemeses.map(w => `<div class="nemesis-row"><span>☠ ${w.title}</span><b>${w.misses} defeats</b></div>`).join('') : '<p class="muted small">No Nemesis has awakened. Repeated mistakes will appear here.</p>';
    const claimed = d.claimed || (d.claimed = {});
    const quests = [
      { id: 'field', name: 'Field Work', desc: 'Answer 3 questions in any region.', ready: d.attempted >= 3, reward: '+30 XP', claim: () => state.xp += 30 },
      { id: 'precision', name: 'Precision Drill', desc: 'Correctly solve 1 numerical question.', ready: d.numericalCorrect >= 1, reward: '+20 runes', claim: () => state.coins += 20 },
      { id: 'abyss', name: 'Face the Abyss', desc: 'Complete the 3-question Daily Trial.', ready: d.challengeDone, reward: '+50 XP', claim: () => state.xp += 50 }
    ];
    $id('questList').innerHTML = quests.map(q => `<div class="quest-row"><div><b>${q.name}</b><p class="small muted">${q.desc}</p><small>${q.reward}</small></div><button class="btn" data-claim="${q.id}" ${!q.ready || claimed[q.id] ? 'disabled' : ''}>${claimed[q.id] ? 'CLAIMED' : q.ready ? 'Claim' : 'In progress'}</button></div>`).join('');
    document.querySelectorAll('[data-claim]').forEach(b => b.addEventListener('click', () => {
      const q = quests.find(x => x.id === b.dataset.claim); if (!q || !q.ready || claimed[q.id]) return;
      q.claim(); claimed[q.id] = true; save(); render(); updateQuestUI(); showResult(true, `${q.name} reward claimed`);
    }));
    updateSkillUI();
  }
  $id('skillsBtn').addEventListener('click', () => showExtra('skills'));
  $id('backQuests').addEventListener('click', () => showExtra('quests'));
  $id('dailyResetNote').textContent = `Daily reset: ${new Date().toLocaleDateString()}`;

  // Add a concise mobile bottom dock and keep the old tab controls usable on wider screens.
  // Remove obsolete export/import actions: progress is auto-saved locally as requested.
  const campaignCopy = document.querySelector('#mapScreen + section.card p');
  document.querySelectorAll('.card').forEach(card => {
    if (card.querySelector('#engSolved')) {
      const p = card.querySelector('p'); if (p) p.textContent = 'Progress saves automatically on this device. Keep browser storage enabled to retain your character.';
      const row = card.querySelector('.row'); if (row) row.remove();
    }
  });
  const footer = document.querySelector('.footer'); if (footer) footer.textContent = 'MECHANICAL RPG · ASHEN EDITION · 1,000 ADVANCED NUMERICALS · AUTO-SAVE ENABLED';

  const originalShowPanel = showPanel;
  showPanel = function (which) {
    ['questScreen', 'skillScreen'].forEach(id => $id(id)?.classList.add('hide'));
    if (which === 'map') $id('campaignRecord')?.classList.remove('hide');
    else $id('campaignRecord')?.classList.add('hide');
    originalShowPanel(which);
  };
  const originalSetMap = setMap;
  setMap = function (m) {
    stopCombatClock();
    ['questScreen', 'skillScreen', 'characterScreen', 'armoryScreen'].forEach(id => $id(id)?.classList.add('hide'));
    $id('campaignRecord')?.classList.remove('hide');
    originalSetMap(m);
  };

  setMap('eng'); render(); updateQuestUI(); updateSkillUI();
  if (state.hp <= 0) triggerDeath(null, 'field', 'answer');
  document.querySelectorAll('[data-nav="eng"]').forEach(b => b.classList.add('active'));
})();
