'use strict';

(() => {
  const storageKey = 'carmilla-tier-list-v1';
  const ranks = ['S', 'A', 'B', 'C', 'D', 'Unranked'];
  const buckets = [
    { id: 'ATTACK', code: 'ATK', label: 'Attack' },
    { id: 'POWER', code: 'PWR', label: 'Power' },
    { id: 'TRAIT', code: 'TRT', label: 'Trait' },
    { id: 'DASH', code: 'DSH', label: 'Dash' },
    { id: 'SPECIAL', code: 'SPL', label: 'Special' },
    { id: 'DEFENSE', code: 'DEF', label: 'Defense' },
    { id: 'ULTIMATE', code: 'ULT', label: 'Ultimate' },
    { id: 'GENERAL', code: 'Passive', label: 'General / resource' },
  ];
  const board = document.querySelector('#tier-board');
  const destinations = document.querySelector('.tier-destinations');
  let talents = [];
  let assignments = {};
  let selected = null;
  let dragging = null;
  let activeCard = null;
  const history = [];
  const byId = new Map();
  const cards = new Map();
  const rows = new Map();

  function announce(message) {
    document.querySelector('#tier-announcement').textContent = message;
  }

  function restore() {
    try {
      const raw = localStorage.getItem(storageKey);
      if (raw === null) return;
      const saved = JSON.parse(raw);
      if (saved?.version !== 1 || !saved.assignments || Array.isArray(saved.assignments)
          || typeof saved.assignments !== 'object') throw new Error('Invalid ranking');
      for (const talent of talents) {
        const rank = saved.assignments[talent.id];
        if (ranks.includes(rank) && rank !== 'Unranked') assignments[talent.id] = rank;
      }
    } catch {
      document.querySelector('#tier-storage').textContent = 'Saved rankings could not be loaded. This board starts unranked.';
    }
  }

  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify({ version: 1, assignments }));
      document.querySelector('#tier-storage').textContent = 'Rankings saved in this browser.';
    } catch {
      document.querySelector('#tier-storage').textContent = 'Browser storage is unavailable. Rankings will last only while this page stays open.';
    }
  }

  function setSelected(id) {
    selected = id;
    cards.forEach((copies, cardId) => copies.forEach(card => card.setAttribute('aria-pressed', String(id === cardId))));
    document.querySelector('#tier-selected').textContent = id ? byId.get(id).name : 'Select a talent';
    document.querySelector('#tier-selection-help').textContent = id ? 'Choose a tier, or press its letter' : 'Then choose its tier';
    destinations.querySelectorAll('button').forEach(button => { button.disabled = !id; });
    document.querySelector('#tier-cancel').hidden = !id;
    if (id) announce(`${byId.get(id).name} selected. Choose S, A, B, C, D or Unranked.`);
  }

  function remember() {
    history.push({ ...assignments });
    if (history.length > 30) history.shift();
  }

  function refresh() {
    // Reuse the buttons so focus and drag targets survive ranking changes.
    for (const talent of talents) {
      const rank = assignments[talent.id] || 'Unranked';
      const focusLabel = window.reworkFocus.has(talent.name) ? ', rework focus' : '';
      for (const card of cards.get(talent.id)) {
        rows.get(rank).cells.get(card.dataset.bucket).list.append(card);
        card.setAttribute('aria-label', `${talent.name}, ${talent.abilityLabel}, ${rank === 'Unranked' ? 'unranked' : `tier ${rank}`}${focusLabel}. Select to rank.`);
      }
    }
    for (const [rank, row] of rows) {
      const count = talents.filter(t => (assignments[t.id] || 'Unranked') === rank).length;
      row.count.textContent = String(count);
      row.count.setAttribute('aria-label', `${count} talents`);
      for (const cell of row.cells.values()) cell.empty.hidden = cell.list.children.length > 0;
    }
    document.querySelector('#tier-progress').textContent = `${Object.keys(assignments).length} of ${talents.length} ranked`;
    document.querySelector('#tier-undo').disabled = history.length === 0;
    document.querySelector('#tier-reset').disabled = Object.keys(assignments).length === 0;
  }

  function place(id, rank) {
    if (!byId.has(id) || !ranks.includes(rank)) return;
    if ((assignments[id] || 'Unranked') !== rank) {
      remember();
      if (rank === 'Unranked') delete assignments[id];
      else assignments[id] = rank;
      refresh();
      save();
    }
    setSelected(null);
    (activeCard?.dataset.talent === id ? activeCard : cards.get(id)[0]).focus({ preventScroll: true });
    announce(`${byId.get(id).name} moved to ${rank === 'Unranked' ? 'Unranked' : `tier ${rank}`} in every ability column.`);
  }

  function clearDrag() {
    dragging = null;
    board.querySelectorAll('.drag-over, .dragging').forEach(el => el.classList.remove('drag-over', 'dragging'));
  }

  function buildBoard() {
    const table = document.createElement('table');
    table.className = 'tier-matrix';
    const caption = document.createElement('caption');
    caption.className = 'sr-only';
    caption.textContent = 'Carmilla talents by tier and ability. Repeated talents share one ranking.';
    const head = table.createTHead().insertRow();
    const corner = document.createElement('th');
    corner.scope = 'col';
    corner.textContent = 'Tier';
    head.append(corner);
    for (const bucket of buckets) {
      const heading = document.createElement('th');
      heading.scope = 'col';
      heading.id = `bucket-${bucket.id.toLowerCase()}`;
      const code = document.createElement('strong');
      code.textContent = bucket.code;
      const label = document.createElement('small');
      label.textContent = bucket.label;
      heading.append(code, label);
      head.append(heading);
    }
    table.prepend(caption);
    const body = table.createTBody();
    for (const rank of ranks) {
      const move = document.createElement('button');
      move.type = 'button';
      move.className = `tier-choice tier-color-${rank.toLowerCase()}`;
      move.textContent = rank;
      move.setAttribute('aria-label', rank === 'Unranked' ? 'Move to Unranked' : `Move to tier ${rank}`);
      move.disabled = true;
      move.addEventListener('click', () => place(selected, rank));
      destinations.append(move);

      const row = body.insertRow();
      row.className = `tier-row tier-color-${rank.toLowerCase()}`;
      row.dataset.rank = rank;
      const heading = document.createElement('th');
      heading.scope = 'row';
      heading.id = `rank-${rank.toLowerCase()}`;
      heading.className = 'tier-label';
      const label = document.createElement('span');
      label.textContent = rank;
      const count = document.createElement('small');
      count.setAttribute('aria-label', 'Talent count');
      heading.append(label, count);
      row.append(heading);
      const cells = new Map();
      for (const bucket of buckets) {
        const cell = row.insertCell();
        cell.className = 'tier-drop-area';
        cell.dataset.bucket = bucket.id;
        cell.setAttribute('headers', `${heading.id} bucket-${bucket.id.toLowerCase()}`);
        const list = document.createElement('div');
        list.className = 'tier-talents';
        const empty = document.createElement('span');
        empty.className = 'tier-empty';
        empty.textContent = '—';
        empty.setAttribute('aria-label', 'No talents');
        cell.append(list, empty);
        cells.set(bucket.id, { list, empty });
      }
      row.addEventListener('dragover', event => {
        if (!dragging) return;
        event.preventDefault();
        event.dataTransfer.dropEffect = 'move';
        row.classList.add('drag-over');
      });
      row.addEventListener('dragleave', event => {
        if (!row.contains(event.relatedTarget)) row.classList.remove('drag-over');
      });
      row.addEventListener('drop', event => {
        if (!dragging) return;
        event.preventDefault();
        const id = dragging;
        clearDrag();
        place(id, rank);
      });
      rows.set(rank, { cells, count });
    }
    board.append(table);
    for (const talent of talents) {
      const copies = [];
      for (const bucket of talent.buckets) {
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'tier-talent';
        card.dataset.talent = talent.id;
        card.dataset.bucket = bucket.id;
        card.draggable = true;
        card.setAttribute('aria-pressed', 'false');
        const name = document.createElement('strong');
        name.textContent = talent.name;
        const focus = window.reworkFocus.has(talent.name);
        if (focus) name.className = 'rework-focus';
        const type = document.createElement('small');
        type.className = 'tier-ability-tags';
        type.textContent = talent.abilityCodes;
        type.title = talent.abilityLabel;
        card.append(name, type);
        if (focus) {
          const marker = document.createElement('span');
          marker.className = 'sr-only';
          marker.textContent = 'Rework focus';
          card.append(marker);
        }
        card.addEventListener('click', () => {
          activeCard = card;
          setSelected(selected === talent.id ? null : talent.id);
        });
        card.addEventListener('dragstart', event => {
          activeCard = card;
          dragging = talent.id;
          event.dataTransfer.setData('text/plain', talent.id);
          event.dataTransfer.effectAllowed = 'move';
          card.classList.add('dragging');
        });
        card.addEventListener('dragend', clearDrag);
        copies.push(card);
      }
      cards.set(talent.id, copies);
    }
  }

  document.querySelector('#tier-cancel').addEventListener('click', () => {
    const id = selected;
    setSelected(null);
    if (id) (activeCard || cards.get(id)[0]).focus({ preventScroll: true });
  });
  document.querySelector('#tier-undo').addEventListener('click', () => {
    if (!history.length) return;
    assignments = history.pop();
    setSelected(null);
    refresh();
    save();
    announce('Last ranking change undone.');
  });
  document.querySelector('#tier-reset').addEventListener('click', () => {
    if (!Object.keys(assignments).length) return;
    remember();
    assignments = {};
    setSelected(null);
    refresh();
    save();
    announce('All talents moved to Unranked. Use Undo to restore your rankings.');
  });
  document.querySelector('#carmilla-tiers').addEventListener('keydown', event => {
    if (!selected || event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.key === 'Escape') {
      setSelected(null);
      return;
    }
    const key = event.key.toUpperCase();
    const rank = key === 'U' ? 'Unranked' : key;
    if (ranks.includes(rank)) {
      event.preventDefault();
      place(selected, rank);
    }
  });

  async function init() {
    try {
      const responses = await Promise.all([fetch('research.json'), fetch('talent-groups.json')]);
      if (responses.some(response => !response.ok)) throw new Error('Inventory unavailable');
      const [data, mapping] = await Promise.all(responses.map(response => response.json()));
      talents = data.talents;
      talents.forEach(talent => {
        const groups = mapping.groups.Carmilla[talent.name];
        const ids = new Set(groups.map(group => group.startsWith('ULTIMATE') ? 'ULTIMATE' : group));
        talent.buckets = buckets.filter(bucket => ids.has(bucket.id));
        if (!talent.buckets.length) throw new Error('Missing ability mapping');
        talent.abilityCodes = talent.buckets.map(bucket => bucket.code).join(' · ');
        talent.abilityLabel = talent.buckets.map(bucket => bucket.label).join(', ');
        byId.set(talent.id, talent);
      });
      restore();
      buildBoard();
      refresh();
      document.querySelector('#tier-loading').hidden = true;
      document.querySelector('#tier-content').hidden = false;
    } catch {
      document.querySelector('#tier-loading').textContent = 'The talents could not load. Reload this page to try again.';
    }
  }
  init();
})();
