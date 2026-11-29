'use strict';

// Player-described base-game builds are separate from mod release behavior and saved tiers.
(() => {
  const escape = value => String(value).replace(/[&<>"']/g, char => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[char]));

  function picks(build, catalog) {
    return `<ol class="build-picks" aria-label="Image ${build.imageNumber} selections, left to right">${build.pictured.map((name, index) => {
      const talent = catalog[name];
      return `<li><img src="${escape(talent.icon)}" width="48" height="48" alt="" loading="lazy"><div><span class="pick-kind">${index + 1} · ${escape(talent.kind)}</span><strong class="${window.reworkFocus.has(name) ? 'rework-focus' : ''}">${escape(name)}</strong></div></li>`;
    }).join('')}</ol>`;
  }

  function render(data) {
    return `<p class="context-boundary">${escape(data.scope)}</p>
      <div class="build-summary-scroll" role="region" aria-label="Three current build paths compared" tabindex="0"><table class="build-summary"><caption>${escape(data.ratingNote)}</caption><thead><tr><th scope="col">Build path</th><th scope="col">Your rating</th><th scope="col">Starter: pictured → preferred today</th><th scope="col">Late-game reference</th></tr></thead><tbody>${data.builds.map(build => `<tr><th scope="row">${escape(build.title)}</th><td><strong>${build.rating}<span> / 10</span></strong></td><td>${build.picturedStarter === build.preferredStarter ? escape(build.preferredStarter) : `${escape(build.picturedStarter)} → <strong>${escape(build.preferredStarter)}</strong>`}</td><td>${escape(build.finish)}</td></tr>`).join('')}</tbody></table></div>
      <p class="build-scroll-note">Scroll sideways to compare the full table.</p>
      <aside class="build-takeaway"><h2>A starter and a finish worth beating.</h2><p>Bat Master’s map utility is preferred even when the main damage comes from SPECIAL or POWER. Blood Lash + Cruel Strike + Mass Punishment sets the late-game benchmark. New options need to compete with those benefits.</p></aside>
      <p class="context-boundary">${escape(data.identityNote)}</p>
      ${data.builds.map(build => `<article class="build-detail" aria-labelledby="build-${escape(build.id)}-title"><header class="build-detail-heading"><div><p class="eyebrow">Image ${build.imageNumber} / pictured selections</p><h2 id="build-${escape(build.id)}-title">${escape(build.title)}</h2></div><p class="build-rating">${build.rating}<span> / 10 · your rating</span></p></header><p class="build-assessment">${escape(build.assessment)}</p>${picks(build, data.catalog)}<div class="build-today"><h3>What you would choose today</h3><p>${escape(build.today)}</p></div><p class="small">${escape(build.timingNote)}</p><details class="context-disclosure build-source"><summary>Compare with supplied image ${build.imageNumber}</summary><figure><img src="${escape(build.talentStrip)}" alt="Original talent strip for image ${build.imageNumber}; the ten matched names are listed directly above." loading="lazy"><figcaption>Source crop, unchanged artwork. <a href="${escape(build.sourceImage)}" target="_blank" rel="noreferrer">Open the original screenshot</a>.</figcaption></figure></details></article>`).join('')}
      <section class="build-shared direction-section" aria-labelledby="build-shared-title"><p class="eyebrow">Present in all three screenshots</p><h2 id="build-shared-title">${data.sharedPicks.map(escape).join(' · ')}</h2><p>${escape(data.sharedReading)}</p><p><strong>None of the seven red rework targets appears in these screenshots:</strong> ${data.focusAbsent.map(name => `<span class="rework-focus">${escape(name)}</span>`).join(', ')}. This records their absence from these examples, not a universal verdict on viability.</p></section>
      <section class="direction-section" aria-labelledby="build-implications-title"><h2 id="build-implications-title">What to carry into the rework.</h2><ol class="design-goals">${data.implications.map((item, index) => `<li><span aria-hidden="true">0${index + 1}</span><div><h3>${escape(item.title)}</h3><p>${escape(item.text)}</p></div></li>`).join('')}</ol></section>
      <p class="source-line">${escape(data.sourceNote)} <a href="${escape(data.iconSource)}" target="_blank" rel="noreferrer">Official card and icon reference</a> · <a href="build-baseline.json" download>Download build context</a>.</p>
      <p class="context-boundary">These build ratings do not change your S/A/B/C/D talent rankings. No new mod changes are selected here.</p>`;
  }

  async function init() {
    const target = document.getElementById('builds-content');
    try {
      const response = await fetch('build-baseline.json?v=builds-20261128');
      if (!response.ok) throw new Error(`Build context returned ${response.status}`);
      const data = await response.json();
      target.innerHTML = render(data);
    } catch (error) {
      const message = document.createElement('p');
      message.setAttribute('role', 'alert');
      message.textContent = `The build context could not load. Reload or read build-baseline.md. ${error.message}`;
      target.replaceChildren(message);
    }
  }
  init();
})();
