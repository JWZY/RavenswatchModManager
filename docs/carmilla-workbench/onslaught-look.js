'use strict';

(() => {
  const $ = selector => document.querySelector(selector);
  const escape = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const hex = rgba => '#' + rgba.slice(0, 3).map(n => Math.round(n * 255).toString(16).padStart(2, '0')).join('').toUpperCase();
  const rgba = color => [1, 3, 5].map(offset => parseInt(color.slice(offset, offset + 2), 16) / 255).concat(1);
  const css = color => `rgb(${color.slice(0, 3).map(n => n * 255).join(' ')})`;
  const presets = {
    crimson: {base:'#B00924', highlight:'#E32636', shadow:'#650719'},
    dark: {base:'#860C1C', highlight:'#BE1728', shadow:'#410710'}
  };
  let data, original, candidate, frame = 0, playing = false, start = 0;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  function paletteFromInputs() {
    return Object.fromEntries(['base','highlight','shadow'].map(key => [key, rgba($(`#look-${key}`).value)]));
  }
  function ramp(palette) {
    return data.ui.rampKeys.map((key, index) => ({position:key.position, rgba:palette[index === 2 ? 'shadow' : index === 0 || index === 4 ? 'highlight' : 'base']}));
  }
  function sample(keys, position) {
    const upper = keys.findIndex(key => key.position >= position);
    if (upper <= 0) return keys[0].rgba;
    const a = keys[upper - 1], b = keys[upper];
    const t = (position - a.position) / (b.position - a.position);
    return a.rgba.map((value, index) => value + (b.rgba[index] - value) * t);
  }
  function paint(stage, palette, keys, position) {
    stage.style.setProperty('--glow-base', css(palette.base));
    stage.style.setProperty('--glow-highlight', css(palette.highlight));
    stage.style.setProperty('--icon-color', css(sample(keys, position)));
    stage.classList.toggle('is-armed', $('#look-armed').checked);
  }
  function draw() {
    const position = Number($('#look-phase').value) / 100;
    paint($('#look-current-stage'), original, data.ui.rampKeys, position);
    paint($('#look-candidate-stage'), candidate, ramp(candidate), position);
    $('#look-phase-value').textContent = `${Math.round(position * 100)}%`;
  }
  function updateCandidate() {
    candidate = paletteFromInputs();
    for (const key of ['base','highlight','shadow']) $(`#look-${key}-value`).textContent = hex(candidate[key]);
    $('#look-candidate-code').textContent = JSON.stringify({
      note:'Preview candidate only; not applied to the mod.',
      material:{u_color:candidate.base, u_color_b:candidate.highlight},
      iconRamp:ramp(candidate).map(key => ({position:Number(key.position.toFixed(6)), rgba:key.rgba}))
    }, null, 2);
    $('#look-copy-status').textContent = '';
    draw();
  }
  function usePalette(palette) {
    for (const key of ['base','highlight','shadow']) $(`#look-${key}`).value = palette[key];
    updateCandidate();
  }
  function stop() {
    playing = false;
    cancelAnimationFrame(frame);
    $('#look-play').textContent = 'Play color cycle';
    $('#look-play').setAttribute('aria-pressed', 'false');
  }
  function tick(now) {
    if (!playing) return;
    $('#look-phase').value = String(((now - start) % 3000) / 30);
    draw();
    frame = requestAnimationFrame(tick);
  }
  async function init() {
    try {
      const response = await fetch('evidence/onslaught-0.4.11-visual.json');
      if (!response.ok) throw new Error(`Visual data returned ${response.status}`);
      data = await response.json();
      original = {base:data.material.parameters.u_color, highlight:data.material.parameters.u_color_b, shadow:data.ui.rampKeys[2].rgba};
      $('#look-current-swatches').innerHTML = [['base','Glow A'],['highlight','Glow B'],['shadow','Icon low point']].map(([key,label]) => `<div><span class="look-swatch" style="background:${hex(original[key])}" aria-hidden="true"></span><span>${label}<strong>${hex(original[key])}</strong></span></div>`).join('');
      $('#look-ramp-keys').innerHTML = data.ui.rampKeys.map(key => `<li><span>${(key.position * 100).toFixed(1)}%</span><span class="look-swatch" style="background:${key.hex}" aria-hidden="true"></span><code>${key.hex}</code></li>`).join('');
      $('#look-source-code').textContent = JSON.stringify({
        note:'Decoded release data; not an executable mod script.',
        material:data.material.path,
        shader:data.material.pixelShader,
        parameters:data.material.parameters,
        dashMask:data.ui.texture,
        iconAnimation:data.ui.iconAnimation,
        iconRamp:data.ui.rampKeys
      }, null, 2);
      $('#look-assets').innerHTML = `<li><strong>UI definition</strong><code>${escape(data.ui.path)}</code></li><li><strong>Glow material</strong><code>${escape(data.material.path)}</code></li><li><strong>Glow mask</strong><code>${escape(data.ui.texture)}</code></li><li><strong>Pixel shader</strong><code>${escape(data.material.pixelShader)}</code></li>`;
      for (const key of ['base','highlight','shadow']) $(`#look-${key}`).addEventListener('input', updateCandidate);
      document.querySelectorAll('[data-look-preset]').forEach(button => button.addEventListener('click', () => usePalette(presets[button.dataset.lookPreset])));
      $('#look-reset').addEventListener('click', () => usePalette(Object.fromEntries(Object.entries(original).map(([key,value]) => [key,hex(value)]))));
      $('#look-phase').addEventListener('input', () => { stop(); draw(); });
      $('#look-armed').addEventListener('change', draw);
      $('#look-play').addEventListener('click', () => {
        if (playing) return stop();
        playing = true;
        start = performance.now() - Number($('#look-phase').value) * 30;
        $('#look-play').textContent = 'Pause color cycle';
        $('#look-play').setAttribute('aria-pressed', 'true');
        frame = requestAnimationFrame(tick);
      });
      $('#look-copy').addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText($('#look-candidate-code').textContent);
          $('#look-copy-status').textContent = 'Candidate values copied.';
        } catch {
          $('#look-candidate-details').open = true;
          $('#look-copy-status').textContent = 'Copy unavailable. Select the candidate values below to copy them.';
        }
      });
      window.addEventListener('hashchange', () => { if (location.hash !== '#onslaught-look') stop(); });
      document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
      reduced.addEventListener('change', () => { if (reduced.matches) stop(); });
      usePalette(presets.crimson);
      $('#look-loading').hidden = true;
      $('#look-content').hidden = false;
    } catch (error) {
      $('#look-loading').textContent = `The preview could not load. ${error.message}`;
      $('#look-loading').setAttribute('role','alert');
    }
  }
  init();
})();
