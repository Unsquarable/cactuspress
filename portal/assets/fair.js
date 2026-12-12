    document.addEventListener('DOMContentLoaded', () => {
      /* Signpost Stall Switcher — updates active stall, cover color, landscape scene, sun & table hints */
      const panels = Array.from(document.querySelectorAll('.stall-panel'));
      const slats = Array.from(document.querySelectorAll('.signpost-slat'));
      const scenes = Array.from(document.querySelectorAll('.landscape-scene'));
      const skySun = document.querySelector('.sky-sun');
      const coverTop = document.getElementById('stall-cover-top');
      const coverSub = document.getElementById('stall-cover-sub');
      const firstActiveSlat = document.querySelector('.signpost-slat.active');
      let currentTier = firstActiveSlat ? parseInt(firstActiveSlat.dataset.tier || '2', 10) : 2;
      let cameoTimer = null;
      const SUN_POSITIONS = [
        { right: '8%', top: '66px' },
        { right: '76%', top: '72px' },
        { right: '42%', top: '60px' }
      ];

      function layoutStallShelves(panel) {
        const mainScroll = panel.querySelector('.main-scroll');
        const upperScroll = panel.querySelector('.upper-scroll');
        if (!mainScroll || !upperScroll) return;
        // Gather all specimens back into mainScroll in original DOM order
        const allSpecs = [
          ...Array.from(upperScroll.querySelectorAll('.shop-specimen')),
          ...Array.from(mainScroll.querySelectorAll('.shop-specimen'))
        ];
        allSpecs.forEach(el => mainScroll.appendChild(el));

        // Consistent Harmonic Placement Rule Set (full pole-to-pole width now that Tips & Cultivars live in lower-left dock):
        const frameW = panel.clientWidth || window.innerWidth;
        const availW = Math.max(240, frameW - 112);
        const tallEnough = window.innerHeight >= 640;
        const isMobile = window.innerWidth <= 768;
        const singleRowNeed = allSpecs.length * 204 + Math.max(0, allSpecs.length - 1) * 20;
        const useTwoTier = !isMobile && tallEnough && allSpecs.length >= 3 && singleRowNeed > availW;
        panel.classList.toggle('two-tier', useTwoTier);

        if (useTwoTier) {
          const backCount = Math.floor(allSpecs.length / 2);
          const frontCount = allSpecs.length - backCount;
          allSpecs.slice(0, backCount).forEach(el => upperScroll.appendChild(el));
          panel.classList.toggle('even-split', backCount === frontCount);
        } else {
          panel.classList.remove('even-split');
        }

        [mainScroll, upperScroll].forEach(sc => {
          sc.classList.toggle('is-overflowing', sc.scrollWidth > sc.clientWidth + 10);
        });
        updateTableArrows(panel);
      }

      function updateTableArrows(panel) {
        const mainScroll = panel.querySelector('.main-scroll');
        const upperScroll = panel.querySelector('.upper-scroll');
        const prevBtn = panel.querySelector('.table-arrow.prev');
        const nextBtn = panel.querySelector('.table-arrow.next');
        if (!mainScroll || !prevBtn || !nextBtn) return;
        const mainMax = Math.max(0, mainScroll.scrollWidth - mainScroll.clientWidth);
        const upperMax = upperScroll ? Math.max(0, upperScroll.scrollWidth - upperScroll.clientWidth) : 0;
        const maxScroll = Math.max(mainMax, upperMax);
        if (mainScroll.clientWidth === 0 || maxScroll <= 14) {
          prevBtn.classList.add('hidden');
          nextBtn.classList.add('hidden');
          return;
        }
        const curPos = mainMax >= upperMax ? mainScroll.scrollLeft : (upperScroll ? upperScroll.scrollLeft : 0);
        prevBtn.classList.toggle('hidden', curPos <= 10);
        nextBtn.classList.toggle('hidden', curPos >= maxScroll - 10);
      }

      panels.forEach(panel => {
        const mainScroll = panel.querySelector('.main-scroll');
        const upperScroll = panel.querySelector('.upper-scroll');
        const prevBtn = panel.querySelector('.table-arrow.prev');
        const nextBtn = panel.querySelector('.table-arrow.next');
        if (!mainScroll) return;

        let syncing = false;
        function syncScroll(src, dst) {
          if (syncing || !dst) return;
          const srcMax = src.scrollWidth - src.clientWidth;
          const dstMax = dst.scrollWidth - dst.clientWidth;
          if (srcMax > 0 && dstMax > 0) {
            syncing = true;
            dst.scrollLeft = Math.round((src.scrollLeft / srcMax) * dstMax);
            requestAnimationFrame(() => { syncing = false; });
          }
          updateTableArrows(panel);
        }

        mainScroll.addEventListener('scroll', () => syncScroll(mainScroll, upperScroll), { passive: true });
        if (upperScroll) {
          upperScroll.addEventListener('scroll', () => syncScroll(upperScroll, mainScroll), { passive: true });
        }

        function stepBoth(dir) {
          const spec = mainScroll.querySelector('.shop-specimen');
          const step = spec ? (spec.getBoundingClientRect().width + 24) : 206;
          mainScroll.scrollBy({ left: dir * step, behavior: 'smooth' });
          if (upperScroll && upperScroll.scrollWidth > upperScroll.clientWidth + 10) {
            const uSpec = upperScroll.querySelector('.shop-specimen');
            const uStep = uSpec ? (uSpec.getBoundingClientRect().width + 24) : 184;
            upperScroll.scrollBy({ left: dir * uStep, behavior: 'smooth' });
          }
        }
        if (prevBtn) prevBtn.addEventListener('click', () => stepBoth(-1));
        if (nextBtn) nextBtn.addEventListener('click', () => stepBoth(1));
        layoutStallShelves(panel);
      });
      window.addEventListener('resize', () => panels.forEach(layoutStallShelves));
      window.addEventListener('pageshow', () => panels.forEach(layoutStallShelves));

      function showStall(btn) {
        const id = btn.dataset.target;
        const accent = btn.dataset.accent || '#2D6A4F';
        const sceneIdx = String(btn.dataset.scene || '0');
        const title = btn.dataset.title || '';
        const href = btn.dataset.href || '#';
        const feed = btn.dataset.feed || 'feeds/all.xml';

        panels.forEach(p => {
          const isActive = p.id === id;
          p.classList.toggle('active', isActive);
          if (isActive) requestAnimationFrame(() => layoutStallShelves(p));
        });
        slats.forEach(b => b.classList.toggle('active', b === btn));
        scenes.forEach(sc => sc.classList.toggle('active', sc.dataset.scene === sceneIdx));
        if (skySun) {
          const pos = SUN_POSITIONS[Number(sceneIdx) % SUN_POSITIONS.length];
          skySun.style.right = pos.right;
          skySun.style.top = pos.top;
        }
        if (coverTop) coverTop.style.setProperty('--stall-accent', accent);
        if (coverSub) {
          coverSub.innerHTML = `<a href="${href}">${title}</a> · <a href="${feed}">Atom</a>`;
        }
        currentTier = Math.max(1, Math.min(4, parseInt(btn.dataset.tier || '2', 10)));
        scheduleCameo(900);
      }

      /* Dual-View Visitor Characters loaded from content/characters.json (backViewSvg at stall + topDownSvg on Market Map) */
      const CHARACTERS = __CHARACTERS_JSON__;

      const SPECIES_TOUCH_PREFIXES = __SPECIES_TOUCH_PREFIXES_JSON__;

      const walker = document.getElementById('market-walker');
      const walkerAvatar = document.getElementById('walker-avatar');
      const walkerBubble = document.getElementById('walker-bubble');
      const mapWalkerAvatar = document.getElementById('map-walker');
      let charIdx = Math.floor(Math.random() * CHARACTERS.length);
      let bubbleTimer = null;

      function renderCharacter() {
        const ch = CHARACTERS[charIdx];
        if (!ch) return;
        walkerAvatar.innerHTML = ch.backViewSvg || ch.svg || '';
        walkerAvatar.title = ch.name + ' (click to swap visitor)';
        if (mapWalkerAvatar && ch.topDownSvg) {
          mapWalkerAvatar.innerHTML = ch.topDownSvg;
          mapWalkerAvatar.title = ch.name;
        }
      }

      function say(text, prefix = '', linkUrl = '') {
        walkerBubble.innerHTML = '';
        if (prefix) {
          const p = document.createElement('span');
          p.className = 'ouch-prefix';
          p.textContent = prefix;
          walkerBubble.appendChild(p);
        }
        const body = document.createElement('span');
        body.textContent = text + ' ';
        walkerBubble.appendChild(body);
        if (linkUrl) {
          const a = document.createElement('a');
          a.href = linkUrl;
          a.textContent = 'Read →';
          a.style.fontFamily = 'var(--font-mono)';
          a.style.fontSize = '0.72rem';
          a.style.fontWeight = '700';
          walkerBubble.appendChild(a);
        }
        walkerBubble.classList.add('show');
        clearTimeout(bubbleTimer);
        bubbleTimer = setTimeout(() => walkerBubble.classList.remove('show'), 6500);
      }

      const CHARACTER_GREETINGS = [
        ['Lovely desert breeze today! Mind the spines.', 'Ooh, fresh prickly editions on the counter!'],
        ['Beep! Parsing spines and footnotes. Ready to browse.', '01001000 01101001! Lovely static HTML today.'],
        ['Hey! Just browsing for something weird to read.', 'Brought my backpack—hope these fit in the basket!'],
        ['Shh… or don\'t! Non-disciplinary books love a bit of noise.', 'Mmm, smells like sun-baked paper and sharp arguments.']
      ];
      let charSwaps = 0;

      renderCharacter();
      walkerAvatar.addEventListener('click', () => {
        charIdx = (charIdx + 1) % CHARACTERS.length;
        charSwaps += 1;
        renderCharacter();
        if (charSwaps >= 20) {
          charSwaps = 0;
          walkerBubble.classList.remove('show');
          clearTimeout(bubbleTimer);
          allModals.forEach(m => { if (m.open) m.close(); });
          if (modalVisitorEgg) modalVisitorEgg.showModal();
          return;
        }
        const pool = CHARACTER_GREETINGS[charIdx] || ['Hello from the Cactus Market!'];
        const line = pool[Math.floor(Math.random() * pool.length)];
        say(line, CHARACTERS[charIdx].name + ':');
      });

      function reactAt(specimenEl, clientX) {
        const rect = specimenEl.getBoundingClientRect();
        const targetX = Math.max(180, Math.min(window.innerWidth - 220, clientX || (rect.left + rect.width / 2)));
        walker.style.left = targetX + 'px';

        walker.classList.remove('hurt-1', 'hurt-2', 'hurt-3', 'hurt-4');
        void walker.offsetWidth;

        if (specimenEl.dataset.domesticated === 'true') {
          walker.classList.add('hurt-1');
          const acq = specimenEl.dataset.acquirer || 'a proper publisher';
          const ending = specimenEl.dataset.ending || 'Professionally de-thorned and relocated.';
          say(ending, `Sigh… SOLD OUT / Domesticated by ${acq}:`, specimenEl.dataset.newUrl || specimenEl.dataset.url);
          return;
        }

        const thorns = Math.max(1, Math.min(4, parseInt(specimenEl.dataset.thorns || '2', 10)));
        walker.classList.add('hurt-' + thorns);

        const spKey = specimenEl.dataset.species || 'cactus';
        const prefixMap = SPECIES_TOUCH_PREFIXES[spKey] || SPECIES_TOUCH_PREFIXES.cactus || {};
        const prefix = prefixMap[String(thorns)] || prefixMap['2'] || '';
        const desc = specimenEl.dataset.desc || specimenEl.dataset.title;
        say(desc, prefix, specimenEl.dataset.url);
      }

      /* Woven SVG Basket + Drag-and-Drop */
      const BASKET_KEY = 'cactus_market_basket_v1';
      const basketTrigger = document.getElementById('basket-trigger');
      const basketCount = document.getElementById('basket-count');
      const basketDrawer = document.getElementById('basket-drawer');
      const basketList = document.getElementById('basket-list');
      const basketDownloadAll = document.getElementById('basket-download-all');
      const basketThanks = document.getElementById('basket-thanks');
      const basketGiftBox = document.getElementById('basket-gift-box');
      const basketGiftFlag = document.getElementById('basket-gift-flag');
      const basketGiftFrom = document.getElementById('basket-gift-from');
      const basketGiftActions = document.getElementById('basket-gift-actions');
      const basketSendGift = document.getElementById('basket-send-gift');
      const basketPreviewGift = document.getElementById('basket-preview-gift');

      function resolveSlug(item) {
        if (item.slug) return item.slug;
        const m = (item.url || '').match(/works\/([^/]+)\//);
        if (m) return m[1];
        if (item.oai && item.oai.includes(':work/')) return item.oai.split(':work/')[1];
        return '';
      }

      function buildGiftUrl(items, absolute = true) {
        const slugs = items.map(resolveSlug).filter(Boolean);
        const params = new URLSearchParams();
        if (slugs.length) params.set('cacti', slugs.join(','));
        const sender = basketGiftFrom ? basketGiftFrom.value.trim() : '';
        if (sender) params.set('from', sender);
        const rel = `gift/index.html?${params.toString()}`;
        if (!absolute) return rel;
        const isLocal = ['localhost', '127.0.0.1'].includes(window.location.hostname);
        const originBase = isLocal ? window.location.origin : 'https://cactuspress.eu';
        return `${originBase}/${rel}`;
      }

      function resolveEpub(item) {
        if (item.epub) return item.epub;
        const m = (item.url || '').match(/oai\/work\/([^/]+)\//);
        return m ? `oai/work/${m[1]}/${m[1]}.epub` : '';
      }

      function loadBasket() {
        try { return JSON.parse(localStorage.getItem(BASKET_KEY) || '[]'); }
        catch { return []; }
      }
      function saveBasket(items) {
        localStorage.setItem(BASKET_KEY, JSON.stringify(items));
        renderBasket();
      }
      function addToBasket(item) {
        const items = loadBasket();
        if (basketThanks) basketThanks.classList.remove('show');
        if (!items.some(i => i.oai === item.oai)) {
          items.push(item);
          saveBasket(items);
          basketTrigger.classList.remove('hop');
          void basketTrigger.offsetWidth;
          basketTrigger.classList.add('hop');
          say('Put "' + item.title + '" in the basket!');
        } else {
          say('"' + item.title + '" is already in your basket!');
        }
      }

      function renderBasket() {
        const items = loadBasket();
        const isGift = Boolean(basketGiftFlag && basketGiftFlag.checked);
        basketCount.textContent = String(items.length);
        basketDownloadAll.disabled = items.length === 0;
        basketDownloadAll.style.display = isGift ? 'none' : 'block';
        basketDownloadAll.textContent = items.length
          ? `Download all EPUBs (${items.length})`
          : 'Download all EPUBs';
        if (basketGiftBox) basketGiftBox.classList.toggle('is-gift', isGift);
        if (basketGiftActions) basketGiftActions.classList.toggle('show', isGift);
        if (basketSendGift) {
          basketSendGift.disabled = items.length === 0;
          basketSendGift.textContent = items.length
            ? `Send Gift Email (${items.length})`
            : 'Send Gift Email';
        }
        if (basketPreviewGift) {
          basketPreviewGift.href = items.length ? buildGiftUrl(items, false) : 'gift/index.html';
          basketPreviewGift.style.display = items.length ? 'block' : 'none';
        }
        if (!items.length) {
          basketList.innerHTML = '<li style="border:none;color:#555;">Drag any potted cactus into the basket to browse later!</li>';
          return;
        }
        basketList.innerHTML = items.map(item => {
          const epub = resolveEpub(item);
          const dlLink = epub ? ` · <a href="${epub}" download style="font-family:var(--font-mono);font-size:0.66rem;">EPUB</a>` : '';
          return `<li><div><a href="${item.url}"><strong>${item.title}</strong></a>${dlLink}<br/><span class="mono" style="font-size:0.64rem;color:#2D5A3D;">${item.oai}</span></div>` +
            `<button type="button" class="basket-remove" data-oai="${item.oai}" aria-label="Remove">✕</button></li>`;
        }).join('');
      }

      basketDownloadAll.addEventListener('click', () => {
        const items = loadBasket();
        if (!items.length) return;
        let triggered = 0;
        items.forEach((item, idx) => {
          const epub = resolveEpub(item);
          if (!epub) return;
          triggered += 1;
          setTimeout(() => {
            const a = document.createElement('a');
            a.href = epub;
            a.download = epub.split('/').pop();
            document.body.appendChild(a);
            a.click();
            a.remove();
          }, idx * 250);
        });
        if (triggered) {
          saveBasket([]);
          if (basketThanks) basketThanks.classList.add('show');
          say(
            `Downloading ${triggered} EPUB${triggered > 1 ? 's' : ''}! Your basket is cleared—come back and let us know how they are growing!`,
            'Thank you for shopping at Cactus Press!'
          );
        }
      });

      const basketDock = document.querySelector('.basket-dock');
      function closeBasket() {
        basketDrawer.classList.remove('open');
        basketTrigger.setAttribute('aria-expanded', 'false');
      }

      basketList.addEventListener('click', (e) => {
        const rm = e.target.closest('.basket-remove');
        if (!rm) return;
        saveBasket(loadBasket().filter(i => i.oai !== rm.dataset.oai));
      });
      basketTrigger.addEventListener('click', (e) => {
        e.stopPropagation();
        const isOpen = basketDrawer.classList.toggle('open');
        basketTrigger.setAttribute('aria-expanded', String(isOpen));
      });
      document.getElementById('basket-close').addEventListener('click', closeBasket);
      document.getElementById('basket-clear').addEventListener('click', () => {
        if (basketThanks) basketThanks.classList.remove('show');
        saveBasket([]);
      });
      document.addEventListener('click', (e) => {
        if (basketDrawer.classList.contains('open') && basketDock && !basketDock.contains(e.target)) {
          closeBasket();
        }
        if (
          walkerBubble.classList.contains('show') &&
          !walkerBubble.contains(e.target) &&
          !walkerAvatar.contains(e.target) &&
          !e.target.closest('.cactus-hit') &&
          !e.target.closest('.horizon-cameo')
        ) {
          walkerBubble.classList.remove('show');
          clearTimeout(bubbleTimer);
        }
      });
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
          if (basketDrawer.classList.contains('open')) closeBasket();
          if (walkerBubble.classList.contains('show')) {
            walkerBubble.classList.remove('show');
            clearTimeout(bubbleTimer);
          }
        }
      });

      /* Drag-and-Drop Wiring */
      document.querySelectorAll('.shop-specimen').forEach(el => {
        const hit = el.querySelector('.cactus-hit');
        if (hit) {
          hit.addEventListener('click', (e) => reactAt(el, e.clientX));
          hit.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); reactAt(el, 0); }
          });
        }
        el.addEventListener('dragstart', (e) => {
          el.classList.add('dragging');
          e.dataTransfer.setData('application/json', JSON.stringify({
            slug: el.dataset.slug,
            oai: el.dataset.oai,
            title: el.dataset.title,
            url: el.dataset.url,
            epub: el.dataset.epub
          }));
          e.dataTransfer.effectAllowed = 'copy';
        });
        el.addEventListener('dragend', () => el.classList.remove('dragging'));
      });

      basketTrigger.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.dataTransfer.dropEffect = 'copy';
        basketTrigger.classList.add('drag-over');
      });
      basketTrigger.addEventListener('dragleave', () => basketTrigger.classList.remove('drag-over'));
      basketTrigger.addEventListener('drop', (e) => {
        e.preventDefault();
        basketTrigger.classList.remove('drag-over');
        try {
          const item = JSON.parse(e.dataTransfer.getData('application/json'));
          if (item && item.oai) addToBasket(item);
        } catch {}
      });

      /* Distant Horizon Bestiary — scales with the active stall's total edginess tier (1..4) */
      const cameoSlot = document.getElementById('cameo-slot');
      const BESTIARY_BY_TIER = {
        1: [
          { id: 'cameo-dolphin', cls: 'play-dolphin', y: 196 },
          { id: 'cameo-seagull', cls: 'play-seagull', y: 145 },
          { id: 'cameo-balloon', cls: 'play-balloon', y: 140 }
        ],
        2: [
          { id: 'cameo-ness', cls: 'play-ness', y: 194 },
          { id: 'cameo-periscope', cls: 'play-periscope', y: 196 },
          { id: 'cameo-dolphin', cls: 'play-dolphin', y: 196 },
          { id: 'cameo-seagull', cls: 'play-seagull', y: 145 }
        ],
        3: [
          { id: 'cameo-ufo', cls: 'play-ufo', y: 142 },
          { id: 'cameo-kraken', cls: 'play-kraken', y: 194 },
          { id: 'cameo-ness', cls: 'play-ness', y: 194 },
          { id: 'cameo-godzilla', cls: 'play-godzilla', y: 194 }
        ],
        4: [
          { id: 'cameo-cthulhu', cls: 'play-cthulhu', y: 192 },
          { id: 'cameo-kraken', cls: 'play-kraken', y: 194 },
          { id: 'cameo-godzilla', cls: 'play-godzilla', y: 194 },
          { id: 'cameo-ufo', cls: 'play-ufo', y: 142 }
        ]
      };
      function triggerRandomCameo() {
        if (!cameoSlot || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        const pool = BESTIARY_BY_TIER[currentTier] || BESTIARY_BY_TIER[2];
        const pick = pool[Math.floor(Math.random() * pool.length)];
        const el = document.getElementById(pick.id);
        if (!el) return;
        const randX = 280 + Math.floor(Math.random() * 880);
        cameoSlot.setAttribute('transform', `translate(${randX}, ${pick.y})`);
        el.classList.remove(pick.cls);
        void el.getBoundingClientRect();
        el.classList.add(pick.cls);
        scheduleCameo(6200 + Math.floor(Math.random() * 4800));
      }

      function scheduleCameo(delayMs) {
        clearTimeout(cameoTimer);
        cameoTimer = setTimeout(triggerRandomCameo, delayMs);
      }
      if (window.location.hash) {
        const targetId = decodeURIComponent(window.location.hash.slice(1));
        const matchBtn = slats.find(b => b.dataset.target === targetId);
        if (matchBtn) showStall(matchBtn);
        else scheduleCameo(1400);
      } else {
        scheduleCameo(1400);
      }

      /* ======================================================================
         Single-Page Physical Object Modals (Newspaper, Tip Jar, Receipt)
         ====================================================================== */
      const modalBotanicalLab = document.getElementById('modal-botanical-lab');
      const modalPrivacy = document.getElementById('modal-privacy');
      const modalCactopedia = document.getElementById('modal-cactopedia');
      const modalNewspaper = document.getElementById('modal-newspaper');
      const modalMarketMap = document.getElementById('modal-market-map');
      const modalCatalogue = document.getElementById('modal-catalogue');
      const modalTips = document.getElementById('modal-tips');
      const modalReceipt = document.getElementById('modal-receipt');
      const modalMemorial = document.getElementById('modal-memorial');
      const modalGuide = document.getElementById('modal-guide');
      const modalBestiaryEgg = document.getElementById('modal-bestiary-egg');
      const modalVisitorEgg = document.getElementById('modal-visitor-egg');
      const allModals = [modalBotanicalLab, modalPrivacy, modalCactopedia, modalNewspaper, modalMarketMap, modalCatalogue, modalTips, modalReceipt, modalMemorial, modalGuide, modalBestiaryEgg, modalVisitorEgg].filter(Boolean);

      function wireModal(dlg) {
        if (!dlg) return;
        dlg.querySelectorAll('[data-close-modal]').forEach(btn => btn.addEventListener('click', () => dlg.close()));
        dlg.addEventListener('click', (e) => {
          if (e.target === dlg) dlg.close();
        });
      }
      allModals.forEach(wireModal);

      /* Secret Easter Egg: Click any horizon creature/monster 3 times to unlock [CREATURE] suggestion modal */
      let cameoClicks = 0;
      document.querySelectorAll('.horizon-cameo').forEach(creature => {
        creature.addEventListener('click', (e) => {
          e.stopPropagation();
          cameoClicks += 1;
          if (cameoClicks === 1) {
            say('Wait… did you just poke a creature on the horizon? (1/3)', 'Horizon Watch:');
          } else if (cameoClicks === 2) {
            say('Careful—one more poke and you will wake the Bestiary Keepers! (2/3)', 'Horizon Watch:');
          } else {
            cameoClicks = 0;
            walkerBubble.classList.remove('show');
            clearTimeout(bubbleTimer);
            allModals.forEach(m => { if (m.open) m.close(); });
            if (modalBestiaryEgg) modalBestiaryEgg.showModal();
          }
        });
      });

      /* 1. Newspaper Dynamic Auto-Pagination + Touch Swipe */
      let newsIdx = 0;
      let newsPages = [];
      let newsTitles = [];
      let sectionFirstPage = {};
      const gazetteBodyWrap = document.getElementById('gazette-body-wrap');
      const gazettePagesHost = document.getElementById('gazette-pages');
      const gazetteSource = document.getElementById('gazette-source');
      const newsPrev = document.getElementById('news-prev');
      const newsNext = document.getElementById('news-next');
      const newsStatus = document.getElementById('news-page-status');
      const LEGACY_PAGE_TO_SECTION = { 0: 'manifesto', 1: 'species', 2: 'cultivars', 3: 'horticulturalists' };

      function showNewsPage(idx) {
        if (!newsPages.length) return;
        newsIdx = Math.max(0, Math.min(newsPages.length - 1, idx));
        newsPages.forEach((p, i) => {
          const active = i === newsIdx;
          p.classList.toggle('active', active);
          if (active) p.scrollTop = 0;
        });
        if (newsPrev) newsPrev.disabled = newsIdx === 0;
        if (newsNext) newsNext.disabled = newsIdx === newsPages.length - 1;
        if (newsStatus) newsStatus.textContent = `${newsIdx + 1} / ${newsPages.length} · ${newsTitles[newsIdx] || ''}`;
      }

      function paginateGazette(target) {
        if (!gazetteBodyWrap || !gazettePagesHost || !gazetteSource) return;
        const maxH = Math.max(180, gazetteBodyWrap.clientHeight - 4);
        const blocks = Array.from(gazetteSource.querySelectorAll('.gazette-block'));
        if (!blocks.length) return;

        gazettePagesHost.innerHTML = '';
        const builtPages = [];

        function startPage() {
          const page = document.createElement('article');
          page.className = 'newspaper-page active';
          gazettePagesHost.appendChild(page);
          return page;
        }

        function finishPage(page) {
          if (!page) return;
          const hortSvg = page.querySelector('.gazette-hort-svg');
          if (hortSvg && page.scrollHeight > maxH) {
            const excess = page.scrollHeight - maxH;
            const curH = hortSvg.getBoundingClientRect().height || 260;
            const nextH = Math.max(130, Math.floor(curH - excess - 6));
            hortSvg.style.maxHeight = `${nextH}px`;
          }
          if (page.scrollHeight > maxH + 2) {
            page.classList.add('allow-scroll');
          }
          page.classList.remove('active');
          builtPages.push(page);
        }

        let currentPage = null;
        blocks.forEach((block, bi) => {
          const clone = block.cloneNode(true);
          clone.dataset.blockIdx = String(bi);
          const forceBreak = block.dataset.pageBreak === 'before';

          if (!currentPage || forceBreak) {
            finishPage(currentPage);
            currentPage = startPage();
            currentPage.appendChild(clone);
          } else {
            currentPage.appendChild(clone);
            if (currentPage.scrollHeight > maxH && currentPage.children.length > 1) {
              currentPage.removeChild(clone);
              finishPage(currentPage);
              currentPage = startPage();
              currentPage.appendChild(clone);
            }
          }
        });
        finishPage(currentPage);

        newsPages = builtPages;
        newsTitles = [];
        sectionFirstPage = {};
        newsPages.forEach((page, pi) => {
          const seenTitles = [];
          Array.from(page.querySelectorAll('.gazette-block')).forEach(b => {
            const k = b.dataset.sectionKey || '';
            const t = b.dataset.sectionTitle || '';
            if (k && !(k in sectionFirstPage)) sectionFirstPage[k] = pi;
            if (t && !seenTitles.includes(t)) seenTitles.push(t);
          });
          newsTitles.push(seenTitles.join(' & '));
        });

        let nextIdx = 0;
        if (target && typeof target === 'object' && target.blockIdx != null) {
          const found = newsPages.findIndex(p => p.querySelector(`.gazette-block[data-block-idx="${target.blockIdx}"]`));
          nextIdx = found >= 0 ? found : Math.min(newsIdx, newsPages.length - 1);
        } else if (typeof target === 'string' && target in sectionFirstPage) {
          nextIdx = sectionFirstPage[target];
        } else if (typeof target === 'number') {
          const mappedKey = LEGACY_PAGE_TO_SECTION[target];
          nextIdx = (mappedKey && mappedKey in sectionFirstPage) ? sectionFirstPage[mappedKey] : target;
        }
        showNewsPage(nextIdx);
      }

      if (gazettePagesHost) {
        gazettePagesHost.addEventListener('click', (e) => {
          const trigger = e.target.closest('[data-open-modal]');
          if (!trigger) return;
          e.preventDefault();
          openPortalModal(trigger.dataset.openModal, parseInt(trigger.dataset.newsPage || '0', 10), true);
        });
      }

      let gazetteResizeTimer = null;
      window.addEventListener('resize', () => {
        if (!modalNewspaper || !modalNewspaper.open) return;
        clearTimeout(gazetteResizeTimer);
        gazetteResizeTimer = setTimeout(() => {
          const curPage = newsPages[newsIdx];
          const firstBlock = curPage ? curPage.querySelector('.gazette-block') : null;
          const blockIdx = firstBlock ? firstBlock.dataset.blockIdx : null;
          paginateGazette({ blockIdx });
        }, 120);
      });

      if (newsPrev) newsPrev.addEventListener('click', () => showNewsPage(newsIdx - 1));
      if (newsNext) newsNext.addEventListener('click', () => showNewsPage(newsIdx + 1));

      if (modalNewspaper) {
        let gStartX = 0, gStartY = 0;
        modalNewspaper.addEventListener('touchstart', (e) => {
          if (e.touches.length === 1) { gStartX = e.touches[0].clientX; gStartY = e.touches[0].clientY; }
        }, { passive: true });
        modalNewspaper.addEventListener('touchend', (e) => {
          if (!e.changedTouches.length) return;
          const dx = e.changedTouches[0].clientX - gStartX;
          const dy = e.changedTouches[0].clientY - gStartY;
          if (Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(dy) * 1.3) {
            showNewsPage(dx < 0 ? newsIdx + 1 : newsIdx - 1);
          }
        }, { passive: true });
      }

      // Interactive Multi-Avenue Bird's-Eye Market Map: walk character along the road right to the clicked stall's storefront
      const mapWorld = document.getElementById('market-map-world');
      const mapWalker = document.getElementById('map-walker');
      const mapPopupTitle = document.getElementById('map-popup-title');
      const mapPopupDesc = document.getElementById('map-popup-desc');
      const mapPopupActions = document.getElementById('map-popup-actions');
      const allMapPlots = Array.from(document.querySelectorAll('#modal-market-map .map-stall-tile'));

      function focusMapPlot(plotEl) {
        if (!plotEl) return;
        allMapPlots.forEach(p => p.classList.toggle('selected-plot', p === plotEl));
        if (mapWalker && mapWorld) {
          const worldRect = mapWorld.getBoundingClientRect();
          const plotRect = plotEl.getBoundingClientRect();
          const laneBlock = plotEl.closest('.map-lane-block');
          const hLane = laneBlock ? laneBlock.querySelector('.map-horiz-lane') : null;
          if (worldRect.width > 0 && hLane) {
            const laneRect = hLane.getBoundingClientRect();
            const isFaceSouth = plotEl.classList.contains('face-south');
            const targetLeft = (plotRect.left - worldRect.left) + plotRect.width / 2;
            const targetTop = (laneRect.top - worldRect.top) + (isFaceSouth ? laneRect.height * 0.34 : laneRect.height * 0.66);
            mapWalker.style.left = `${Math.round(targetLeft)}px`;
            mapWalker.style.top = `${Math.round(targetTop)}px`;
          }
        }
        const plotNum = plotEl.dataset.plot || '';
        const title = plotEl.dataset.title || '';
        const desc = plotEl.dataset.desc || '';
        if (plotEl.dataset.emptyPlot === '1') {
          if (mapPopupTitle) mapPopupTitle.textContent = `${plotNum} · ${title}`;
          if (mapPopupDesc) mapPopupDesc.textContent = desc;
          if (mapPopupActions) {
            mapPopupActions.innerHTML = `<a class="paper-btn" href="${plotEl.dataset.mailto || '#'}">Open Your Stall &rarr;</a>`;
          }
          return;
        }
        const curator = plotEl.dataset.curator || 'Cactus Press';
        const count = plotEl.dataset.count || '0';
        if (mapPopupTitle) mapPopupTitle.textContent = `${plotNum} · ${title} (${count} cacti · ${curator})`;
        if (mapPopupDesc) mapPopupDesc.textContent = desc || 'Curated Cactus Press market stall.';
        if (mapPopupActions) {
          mapPopupActions.innerHTML = `<button type="button" class="paper-btn" id="map-visit-now">Visit Stall &rarr;</button>`;
          const vBtn = document.getElementById('map-visit-now');
          if (vBtn) {
            vBtn.addEventListener('click', () => {
              showStall(plotEl);
              if (modalMarketMap && modalMarketMap.open) modalMarketMap.close();
            });
          }
        }
      }

      allMapPlots.forEach(plotEl => {
        const directBtn = plotEl.querySelector('[data-visit-direct="1"]');
        if (directBtn) {
          directBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            showStall(plotEl);
            if (modalMarketMap && modalMarketMap.open) modalMarketMap.close();
          });
        }
        plotEl.addEventListener('click', () => focusMapPlot(plotEl));
        plotEl.addEventListener('keydown', (e) => {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); focusMapPlot(plotEl); }
        });
      });

      function openNewspaper(pageIdx = 0) {
        if (!modalNewspaper.open) modalNewspaper.showModal();
        requestAnimationFrame(() => paginateGazette(pageIdx));
      }

      /* 2. Close-Up Tip Jar Interactive Highlighting */
      const jarHits = Array.from(document.querySelectorAll('[data-jar-item]'));
      jarHits.forEach(el => {
        el.addEventListener('click', () => {
          const key = el.dataset.jarItem;
          document.querySelectorAll('.jar-items-list li').forEach(li => {
            li.classList.toggle('highlight', li.dataset.jarItem === key);
          });
        });
      });

      const MODAL_HASH_NAMES = new Set([
        'gazette', 'horticulturalists', 'botanical-lab', 'privacy', 'cactopedia',
        'map', 'find', 'tips', 'receipt', 'cultivars', 'guide'
      ]);
      function setModalHash(name) {
        if (!window.history || !window.history.replaceState) return;
        const target = name ? ('#' + name) : window.location.pathname + window.location.search;
        try { window.history.replaceState(null, '', target); } catch (_e) {}
      }
      function openPortalModal(kind, newsPage, syncHash) {
        allModals.forEach(m => { if (m.open) m.close(); });
        let hashKey = '';
        if (kind === 'botanical-lab' && modalBotanicalLab) {
          modalBotanicalLab.showModal();
          const sheet = modalBotanicalLab.querySelector('.lab-sheet');
          if (sheet) sheet.scrollTop = 0;
          hashKey = 'botanical-lab';
        }
        else if (kind === 'privacy' && modalPrivacy) { modalPrivacy.showModal(); hashKey = 'privacy'; }
        else if (kind === 'cactopedia' && modalCactopedia) { modalCactopedia.showModal(); hashKey = 'cactopedia'; }
        else if (kind === 'newspaper') {
          const pg = Number.isFinite(newsPage) ? newsPage : 0;
          openNewspaper(pg);
          hashKey = (pg === 3) ? 'horticulturalists' : 'gazette';
        }
        else if (kind === 'map' && modalMarketMap) {
          modalMarketMap.showModal();
          hashKey = 'map';
          const curActive = document.querySelector('#modal-market-map .map-stall-tile.active') || allMapPlots[0];
          if (curActive) requestAnimationFrame(() => focusMapPlot(curActive));
        }
        else if (kind === 'catalogue' && modalCatalogue) {
          modalCatalogue.showModal();
          hashKey = 'find';
          ensureSearchIndexLoaded();
        }
        else if (kind === 'tips') { modalTips.showModal(); hashKey = 'tips'; }
        else if (kind === 'receipt') { modalReceipt.showModal(); hashKey = 'receipt'; }
        else if (kind === 'memorial' && modalMemorial) { modalMemorial.showModal(); hashKey = 'cultivars'; }
        else if (kind === 'guide' && modalGuide) { modalGuide.showModal(); hashKey = 'guide'; }
        if (syncHash !== false && hashKey) setModalHash(hashKey);
      }

      allModals.forEach(m => {
        m.addEventListener('close', () => {
          const curHash = (window.location.hash || '').replace(/^#/, '').toLowerCase();
          if (MODAL_HASH_NAMES.has(curHash)) setModalHash('');
        });
      });

      document.querySelectorAll('[data-open-modal]').forEach(el => {
        el.addEventListener('click', (e) => {
          e.preventDefault();
          openPortalModal(el.dataset.openModal, parseInt(el.dataset.newsPage || '0', 10), true);
        });
      });

      // Support shareable modal deep links like https://cactuspress.eu/#horticulturalists
      const initModalHash = (window.location.hash || '').replace(/^#/, '').toLowerCase();
      if (initModalHash === 'horticulturalists') openPortalModal('newspaper', 3, false);
      else if (initModalHash === 'gazette') openPortalModal('newspaper', 0, false);
      else if (initModalHash === 'find') openPortalModal('catalogue', 0, false);
      else if (initModalHash === 'cultivars') openPortalModal('memorial', 0, false);
      else if (MODAL_HASH_NAMES.has(initModalHash)) openPortalModal(initModalHash, 0, false);

      if (basketGiftFlag) basketGiftFlag.addEventListener('change', renderBasket);
      if (basketGiftFrom) basketGiftFrom.addEventListener('input', renderBasket);
      if (basketSendGift) {
        basketSendGift.addEventListener('click', () => {
          const items = loadBasket();
          if (!items.length) return;
          const giftUrl = buildGiftUrl(items, true);
          const sender = basketGiftFrom ? basketGiftFrom.value.trim() : '';
          const listTxt = items.map(i => `- ${i.title}`).join('\r\n');
          const subj = sender
            ? `${sender} sent you a prickly gift box from Cactus Press!`
            : 'Someone sent you a prickly gift box from Cactus Press!';
          const body =
            `Hello! Handle with gloves — you've been gifted ${items.length} wild cactus ${items.length === 1 ? 'edition' : 'editions'} from Cactus Press:\r\n\r\n` +
            `${listTxt}\r\n\r\n` +
            `Open your Gift Box (unwrap & download EPUBs, or load them straight into your Cactus Basket):\r\n` +
            `${giftUrl}\r\n\r\n` +
            `Mind the spines!\r\n` +
            (sender ? `— ${sender} (via Cactus Press · https://cactuspress.eu)\r\n` : '— Via Cactus Press (https://cactuspress.eu)\r\n');
          window.location.href = `mailto:?subject=${encodeURIComponent(subj)}&body=${encodeURIComponent(body)}`;
          say('Gift email drafted! Your friend can open their reused cardboard box via the link.', 'Gift Ready:');
        });
      }

      /* Rebuild Basket from URL (?basket=slug1,slug2,...) */
      const urlParams = new URLSearchParams(window.location.search);
      const basketParam = urlParams.get('basket');
      if (basketParam) {
        const wantedSlugs = basketParam.split(',').map(s => s.trim()).filter(Boolean);
        const bySlug = {};
        document.querySelectorAll('.shop-specimen[data-slug]').forEach(el => {
          const sl = el.dataset.slug;
          if (sl && !bySlug[sl]) {
            bySlug[sl] = {
              slug: sl,
              oai: el.dataset.oai,
              title: el.dataset.title,
              url: el.dataset.url,
              epub: el.dataset.epub
            };
          }
        });
        const rebuilt = wantedSlugs.map(sl => bySlug[sl]).filter(Boolean);
        if (rebuilt.length) {
          saveBasket(rebuilt);
          basketDrawer.classList.add('open');
          basketTrigger.setAttribute('aria-expanded', 'true');
          say(`Loaded ${rebuilt.length} gifted ${rebuilt.length === 1 ? 'cactus' : 'cacti'} straight into your basket!`, 'Basket Rebuilt:');
        }
        urlParams.delete('basket');
        const cleanQs = urlParams.toString();
        const cleanUrl = window.location.pathname + (cleanQs ? '?' + cleanQs : '') + window.location.hash;
        window.history.replaceState({}, '', cleanUrl);
      }

      /* Zero-Server Attractions Catalogue (Lazy-loaded from search-index.json on first FIND open) */
      let SEARCH_INDEX = [];
      let searchIndexLoaded = false;
      let searchIndexLoading = false;
      const catQ = document.getElementById('cat-q');
      const catSpecies = document.getElementById('cat-species');
      const catStall = document.getElementById('cat-stall');
      const catBleed = document.getElementById('cat-bleed');
      const catStatus = document.getElementById('cat-status');
      const catCount = document.getElementById('cat-count');
      const catResults = document.getElementById('cat-results');

      function populateCatalogueStalls() {
        if (!catStall || !SEARCH_INDEX.length || catStall.dataset.populated === '1') return;
        const seenStalls = new Map();
        SEARCH_INDEX.forEach(item => {
          (item.stalls || []).forEach(st => { if (st.id && !seenStalls.has(st.id)) seenStalls.set(st.id, st.name); });
        });
        seenStalls.forEach((name, id) => {
          const opt = document.createElement('option');
          opt.value = id;
          opt.textContent = name;
          catStall.appendChild(opt);
        });
        catStall.dataset.populated = '1';
      }

      async function ensureSearchIndexLoaded() {
        if (searchIndexLoaded) {
          renderCatalogue();
          return;
        }
        if (searchIndexLoading) return;
        searchIndexLoading = true;
        if (catCount) catCount.textContent = 'Loading catalogue…';
        try {
          const res = await fetch('search-index.json', { cache: 'default' });
          if (!res.ok) throw new Error('HTTP ' + res.status);
          const data = await res.json();
          SEARCH_INDEX = Array.isArray(data) ? data : [];
          searchIndexLoaded = true;
          populateCatalogueStalls();
          renderCatalogue();
        } catch (err) {
          if (catCount) catCount.textContent = 'Could not load search-index.json';
          if (catResults) catResults.innerHTML = '<div class="mono" style="font-size:0.78rem;">Catalogue index unavailable offline. Open via HTTP server or browse the market stalls directly.</div>';
        } finally {
          searchIndexLoading = false;
        }
      }

      function renderCatalogue() {
        if (!catResults) return;
        const q = (catQ ? catQ.value : '').trim().toLowerCase();
        const spFilter = catSpecies ? catSpecies.value : '';
        const stFilter = catStall ? catStall.value : '';
        const blFilter = catBleed ? catBleed.value : '';
        const statusFilter = catStatus ? catStatus.value : '';
        const matches = SEARCH_INDEX.filter(item => {
          const sp = item.speciesType || 'cactus';
          if (spFilter && sp !== spFilter) return false;
          if (stFilter && !(item.stalls || []).some(s => s.id === stFilter)) return false;
          if (blFilter && item.edginessLevel !== blFilter) return false;
          if (statusFilter === 'wild' && item.isCultivar) return false;
          if (statusFilter === 'cultivar' && !item.isCultivar) return false;
          if (q) {
            const hay = [
              item.title,
              item.author,
              item.oai,
              item.description,
              item.abstract || '',
              sp,
              item.trailText || '',
              ...(item.keywords || []),
              ...(item.stalls || []).map(s => s.name),
            ].join(' ').toLowerCase();
            if (!hay.includes(q)) return false;
          }
          return true;
        });
        if (catCount) catCount.textContent = `Showing ${matches.length} of ${SEARCH_INDEX.length} wild specimens`;
        catResults.innerHTML = matches.length ? matches.map(item => {
          const primaryStall = (item.stalls && item.stalls[0]) ? item.stalls[0] : { id: 'all', name: 'All Specimens' };
          const spKey = item.speciesType || 'cactus';
          const spLabel = (item.speciesLabel || (spKey === 'vine' ? 'Wild Vine' : 'Wild Cactus')).toUpperCase();
          const spExtra = item.trailCount ? ` · ${item.trailCount} CUTTINGS` : '';
          const spStyle = spKey === 'cactus'
            ? 'background:#FFF3B0;color:#161614;border:1px solid #161614;padding:0.04rem 0.32rem;font-weight:700;margin-right:0.3rem;'
            : 'background:#2D6A4F;color:#FAF9F5;padding:0.04rem 0.32rem;font-weight:700;margin-right:0.3rem;';
          const spBadge = `<span style="${spStyle}">${spLabel}${spExtra}</span>`;
          return (
            `<article class="cat-card">` +
            `<div class="cat-card-meta">${spBadge}${item.oai} · ${(item.edginessLabel || item.edginessLevel).toUpperCase()} · ${item.wordCount} words${item.isCultivar ? ' · CULTIVAR' : ''}</div>` +
            `<h3 class="cat-card-title">${item.title}</h3>` +
            `<p class="cat-card-desc">${item.description}</p>` +
            `<div class="cat-card-meta">By ${item.author} · Stall: ${primaryStall.name}</div>` +
            `<div class="cat-card-actions">` +
            `<a class="paper-btn" href="${item.url}">Read</a>` +
            `<button type="button" class="paper-btn" data-cat-locate="stall-${primaryStall.id}">Locate on Map</button>` +
            `</div></article>`
          );
        }).join('') : '<div class="mono" style="font-size:0.78rem;">No matching wild specimens found.</div>';

        catResults.querySelectorAll('[data-cat-locate]').forEach(btn => {
          btn.addEventListener('click', () => {
            const targetId = btn.dataset.catLocate;
            if (modalCatalogue && modalCatalogue.open) modalCatalogue.close();
            if (modalMarketMap) {
              modalMarketMap.showModal();
              const plot = allMapPlots.find(p => p.dataset.target === targetId) || allMapPlots[0];
              if (plot) requestAnimationFrame(() => focusMapPlot(plot));
            }
          });
        });
      }
      [catQ, catSpecies, catStall, catBleed, catStatus].forEach(el => {
        if (el) el.addEventListener('input', renderCatalogue);
        if (el) el.addEventListener('change', renderCatalogue);
      });

      /* Interactive Multi-Species Botanical Lab Self-Assessment Logic */
      const labSpeciesBtns = Array.from(document.querySelectorAll('[data-lab-species]'));
      const labCactusGroup = document.getElementById('lab-cactus-specimen');
      const labVineGroup = document.getElementById('lab-vine-specimen');
      const labVineLeaves = document.getElementById('lab-vine-leaves');
      const labVineBloom = document.getElementById('lab-vine-bloom');
      const labVineTape = document.getElementById('lab-vine-tape');
      const labWeedGroup = document.getElementById('lab-weed-specimen');
      const labWeedBloom = document.getElementById('lab-weed-bloom');
      const labWeedDisguise = document.getElementById('lab-weed-disguise');
      const labChks = Array.from(document.querySelectorAll('.lab-chk'));
      const labBubbleL = document.getElementById('lab-bubble-left');
      const labBubbleR = document.getElementById('lab-bubble-right');
      const labMustache = document.getElementById('lab-fake-mustache');
      const labSpines = document.getElementById('lab-wild-spines');
      const labBloom = document.getElementById('lab-wild-bloom');
      const labLamp = document.getElementById('lab-lamp-cone');
      const labBenchStatus = document.getElementById('lab-bench-status');
      const labScoreText = document.getElementById('lab-score-text');
      const labStamp = document.getElementById('lab-wild-stamp');
      const labSubmitLink = document.getElementById('lab-submit-link');
      const labInTitle = document.getElementById('lab-in-title');
      const labInAuthor = document.getElementById('lab-in-author');
      const labInRej = document.getElementById('lab-in-rejection');

      let currentLabSpecies = 'cactus';

      const LAB_SPECIES_COPY = {
        cactus: {
          checks: {
            wild: '<strong>1. Documented Encounter in the Wild (Required):</strong> Rejected, desk-rejected, or received bewildered reviews from a conventional journal, publisher, or committee.',
            unruly: '<strong>2. Non-Disciplinary &amp; Unruly:</strong> Refuses to fit neatly inside one polite academic silo or commercial genre.',
            ai: '<strong>3. Human &amp; AI Legible:</strong> Ready to include plain-language tone notes so synthetic readers grasp the irony.',
            open: '<strong>4. Open Roots (CC BY 4.0):</strong> Zero paywalls; carries a canonical OAI root pointing back to Cactus Press.',
            bleed: '<strong>5. Ready for Bleed Reports:</strong> Open to human &amp; AI readers rating how hard it pricks on the 4-level Bleed Scale.',
          },
          reactions: {
            wild: ['Aha! Genuine rejection scars! Definitely NOT a garden cultivar!', 'off'],
            unruly: ['Magnificent! My disciplinary caliper just snapped in half!', 'right'],
            ai: ['Such promising results—our synthetic lab intern is nodding enthusiastically!', 'left'],
            open: ['Zero paywalls detected! What a fine, unruly wild specimen!', 'right'],
            bleed: ['Alert the archives! Spines measure 98% authentic wildness!', 'left'],
          },
          missingPrimary: 'Hold on—without a rejection, that mustache looks suspiciously glued on...',
          suspectedStatus: 'SUSPECTED GARDEN CACTUS',
          verifiedStatus: 'VERIFIED WILD CACTUS!',
          placeholderEvidence: 'Rejecting Venue + 1-line quote (Encounter in the Wild)',
          introBubble: 'Lab Taxonomist: Place Wild Cactus on the bench for inspection...',
        },
        vine: {
          checks: {
            wild: '<strong>1. Multiple Connected Papers / Interventions (Required):</strong> Your core argument was stretched across multiple external papers, chapters, talks, or interventions.',
            unruly: '<strong>2. Self-Censorship &amp; Pruning Documented:</strong> You can name what each venue forced you to trim, soften, or hide.',
            ai: '<strong>3. Bespoke Full-Picture Synthesis:</strong> Ready to write a standalone introduction stating the complete, unpruned thesis head-on.',
            open: '<strong>4. Human &amp; AI Legible:</strong> Ready to include plain-language tone &amp; handling notes so synthetic readers grasp the full picture and what was pruned.',
            bleed: '<strong>5. Open Roots (CC BY 4.0):</strong> Synthesis published with zero paywalls and a canonical OAI root (external cuttings may remain anywhere).',
            extra: '<strong>6. Ready for Tangle Reports:</strong> Open to human &amp; AI readers rating how deeply the threads entangle on the 4-level Tangle Scale.',
          },
          reactions: {
            wild: ['Off come the fake glasses and bowler hat! Genuine stretched Wild Vine across multiple connected works!', 'off'],
            unruly: ['Every pruning scar accounted for—the hidden shape is emerging!', 'right'],
            ai: ['A bespoke Full-Picture Synthesis! Readers will finally see the whole tangle!', 'left'],
            open: ['Such promising results—our synthetic lab intern is nodding enthusiastically!', 'right'],
            bleed: ['Open synthesis anchored to canonical OAI roots—splendid!', 'left'],
            extra: ['Prepare a fresh terracotta pot & rustic stake! Ready for the Tangle Scale!', 'right'],
          },
          missingPrimary: 'Hold on—without multiple connected papers, those fake glasses and bowler hat look awfully suspicious...',
          suspectedStatus: 'HOUSEPLANT IN DISGUISE',
          verifiedStatus: 'VERIFIED WILD VINE!',
          placeholderEvidence: 'Connected Papers / Interventions + What Was Pruned',
          introBubble: 'Lab Taxonomist: Place your tangled specimen on the bench for inspection...',
        },
        weed: {
          checks: {
            wild: '<strong>1. Cracks &amp; Walls Where It Sprouted (Required):</strong> Name the stale disciplinary wall and the crack where this idea sprouted (e.g. a position paper, backwater workshop, or peer-reviewed extended abstract lost without proceedings or identifiers).',
            unruly: '<strong>2. Original Vision &amp; Experience:</strong> Brings fresh life to stale assumptions—even when reviewers ask <em>&ldquo;Who said that?&rdquo;</em> as if an academic cannot voice an original opinion.',
            ai: '<strong>3. Human &amp; AI Legible:</strong> Includes plain-language tone notes so both human and synthetic readers see why this rescued sprout matters.',
            open: '<strong>4. Rescued &amp; Transplanted (CC BY 4.0):</strong> Original abstract or expanded work given open soil, a permanent OAI identifier, and all the space it needs to grow.',
            bleed: '<strong>5. Ready for Crack Reports:</strong> Open to human &amp; AI readers rating how wide it splits the concrete on the 4-level Crack Scale.',
          },
          reactions: {
            wild: ['Off fly the fake nose, thick glasses, and mustache! A genuine ruderal chasmophyte breaking right through the slab!', 'off'],
            unruly: ['Who said that? YOU did—from real experience and vision! The pavement is groaning!', 'right'],
            ai: ['Our synthetic lab intern just logged a pioneer species sighting!', 'left'],
            open: ['Rescued from an email thread with zero proceedings—now in open soil with a permanent OAI!', 'right'],
            bleed: ['Confirmed Ruderal Chasmophyte! Ready for the Crack Scale!', 'left'],
          },
          missingPrimary: 'Hold on—tell us which concrete wall and crack this weed sprouted from, or that fake nose and thick glasses look awfully suspicious...',
          suspectedStatus: 'LAWN WEED IN DISGUISE',
          verifiedStatus: 'VERIFIED WILD WEED!',
          placeholderEvidence: 'Cracks & Walls (Stale Assumption + Crack Venue; optional eradication attempt)',
          introBubble: 'Lab Taxonomist: Place your ruderal chasmophyte on the bench for inspection...',
        },
      };

      const labTestGrid = document.getElementById('lab-test-grid');
      const labExtraRow = document.getElementById('lab-extra-row');
      function activeLabChks() {
        return labChks.filter(c => currentLabSpecies === 'vine' || c.dataset.labKey !== 'extra');
      }
      function setLabSpecies(sp, shouldScroll = false) {
        currentLabSpecies = (sp === 'vine' || sp === 'weed') ? sp : 'cactus';
        const copy = LAB_SPECIES_COPY[currentLabSpecies];
        labSpeciesBtns.forEach(btn => {
          const isAct = btn.dataset.labSpecies === currentLabSpecies;
          btn.classList.toggle('active', isAct);
          btn.setAttribute('aria-pressed', isAct ? 'true' : 'false');
        });
        if (labCactusGroup) labCactusGroup.style.display = currentLabSpecies === 'cactus' ? '' : 'none';
        if (labVineGroup) labVineGroup.style.display = currentLabSpecies === 'vine' ? '' : 'none';
        if (labWeedGroup) labWeedGroup.style.display = currentLabSpecies === 'weed' ? '' : 'none';
        if (labExtraRow) labExtraRow.style.display = currentLabSpecies === 'vine' ? '' : 'none';
        Object.keys(copy.checks).forEach(k => {
          const span = document.querySelector(`[data-lab-text="${k}"]`);
          if (span) span.innerHTML = copy.checks[k];
        });
        if (labInRej) labInRej.placeholder = copy.placeholderEvidence;
        labChks.forEach(c => { c.checked = false; });
        showLabBubble('left', copy.introBubble);
        updateBotanicalLab();
        if (shouldScroll && labTestGrid) {
          labTestGrid.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }
      labSpeciesBtns.forEach(btn => btn.addEventListener('click', () => setLabSpecies(btn.dataset.labSpecies, true)));

      function showLabBubble(side, text) {
        const el = side === 'right' ? labBubbleR : labBubbleL;
        if (!el) return;
        el.textContent = text;
        el.classList.remove('show');
        void el.offsetWidth;
        el.classList.add('show');
      }

      function updateBotanicalLab(changedKey = null, isChecked = false) {
        const copy = LAB_SPECIES_COPY[currentLabSpecies];
        const visibleChks = activeLabChks();
        const total = visibleChks.length;
        const checkedKeys = visibleChks.filter(c => c.checked).map(c => c.dataset.labKey);
        const count = checkedKeys.length;
        const hasWild = checkedKeys.includes('wild');

        labChks.forEach(c => c.closest('.lab-check-item').classList.toggle('checked', c.checked));
        if (labScoreText) labScoreText.textContent = `Wildness Check: ${count} / ${total}`;
        if (labLamp) labLamp.setAttribute('opacity', String((0.14 + (count / total) * 0.4).toFixed(2)));
        if (labSpines) labSpines.setAttribute('opacity', String((0.35 + (count / total) * 0.65).toFixed(2)));
        if (labVineLeaves) labVineLeaves.setAttribute('opacity', String((0.45 + (count / total) * 0.55).toFixed(2)));

        // Pop off the fake mustache (Cactus) or bowler hat & fake glasses (Vine) once primary requirement is checked!
        if (labMustache) {
          labMustache.style.opacity = hasWild ? '0' : '1';
          labMustache.style.transform = hasWild ? 'translateY(-28px) rotate(18deg)' : 'translateY(0)';
        }
        if (labVineTape) {
          labVineTape.style.opacity = hasWild ? '0' : '1';
          labVineTape.style.transform = hasWild ? 'translateY(-26px) rotate(-14deg)' : 'translateY(0)';
        }
        if (labWeedDisguise) {
          labWeedDisguise.style.opacity = hasWild ? '0' : '1';
          labWeedDisguise.style.transform = hasWild ? 'translateY(-26px) rotate(16deg)' : 'translateY(0)';
        }
        if (labBloom) labBloom.setAttribute('opacity', count === total ? '1' : '0');
        if (labVineBloom) labVineBloom.setAttribute('opacity', count === total ? '1' : '0');
        if (labWeedBloom) labWeedBloom.setAttribute('opacity', count === total ? '1' : '0');

        if (changedKey && isChecked) {
          if (!hasWild && changedKey !== 'wild') {
            showLabBubble('left', copy.missingPrimary);
          } else {
            const pair = copy.reactions[changedKey];
            if (pair) showLabBubble(pair[1] === 'right' ? 'right' : 'left', pair[0]);
          }
        } else if (changedKey && !isChecked) {
          showLabBubble('left', 'Hmm... putting the calipers back down. Let us re-examine.');
        }

        const allDone = count === total;
        if (labStamp) labStamp.classList.toggle('stamped', allDone);
        if (labBenchStatus) {
          if (allDone) {
            labBenchStatus.textContent = copy.verifiedStatus;
            labBenchStatus.setAttribute('fill', '#2D6A4F');
            showLabBubble('right', `${copy.verifiedStatus} Stamp the dossier and send it straight to the Mailroom!`);
          } else if (hasWild) {
            labBenchStatus.textContent = `PROMISING SPECIMEN (${count}/${total})`;
            labBenchStatus.setAttribute('fill', '#2D5A3D');
          } else {
            labBenchStatus.textContent = copy.suspectedStatus;
            labBenchStatus.setAttribute('fill', '#C81D25');
          }
        }

        if (labSubmitLink) {
          labSubmitLink.classList.toggle('ready', allDone);
          if (allDone) {
            const titleVal = (labInTitle && labInTitle.value.trim()) || '<Your Specimen Title>';
            const authorVal = (labInAuthor && labInAuthor.value.trim()) || '<Your Name>';
            const rejVal = (labInRej && labInRej.value.trim()) || `<${copy.placeholderEvidence}>`;
            const evidenceField = currentLabSpecies === 'vine'
              ? 'Trail-Of-Cuttings'
              : (currentLabSpecies === 'weed' ? 'Crack-Provenance' : 'Encounter-In-The-Wild');
            const subj = `[WORK] ${titleVal}`;
            const body =
              `Title: ${titleVal}\r\n` +
              `Author: ${authorVal}\r\n` +
              `Species-Type: ${currentLabSpecies}\r\n` +
              `Lab-Self-Assessment: ${copy.verifiedStatus} (${total}/${total})\r\n` +
              `${evidenceField}: ${rejVal}\r\n` +
              `License: CC BY 4.0 + Handle With Caution\r\n` +
              `AI-Readers-Welcome: yes\r\n\r\n` +
              `Notes-For-Lab-Editors:\r\n(Attach your manuscript .md/.tex/.pdf and any rejection note, vine trail cuttings, or tone notes for human & AI readers!)\r\n`;
            labSubmitLink.href = `mailto:__CONTACT_EMAIL__?subject=${encodeURIComponent(subj)}&body=${encodeURIComponent(body)}`;
            labSubmitLink.textContent = '✉ Submit Verified Wild Specimen ([WORK])';
          } else {
            labSubmitLink.href = '#';
            labSubmitLink.textContent = `Check all ${total} requirements to unlock WILD submission (${count}/${total})`;
          }
        }
      }
      labChks.forEach(c => c.addEventListener('change', () => updateBotanicalLab(c.dataset.labKey, c.checked)));
      [labInTitle, labInAuthor, labInRej].forEach(el => { if (el) el.addEventListener('input', () => updateBotanicalLab()); });

      const btnClearLS = document.getElementById('btn-clear-local-storage');
      if (btnClearLS) {
        btnClearLS.addEventListener('click', () => {
          try { localStorage.clear(); } catch (_) {}
          renderBasket();
          const n = document.getElementById('privacy-clear-note');
          if (n) n.textContent = 'Local storage cleared!';
        });
      }

      renderBasket();
    });
