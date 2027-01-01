// Main site JS: cookie dialog, sidebar, TOC click handlers, scroll behavior, KaTeX init.
(function () {
  'use strict';

  // Utility
  function setCookieAccepted() {
    // Check if we are on a secure connection (HTTPS)
    var secure = window.location.protocol === 'https:' ? '; Secure' : '';
    document.cookie = "cookieaccepted=1; expires=Thu, 18 Dec 2030 12:00:00 UTC; path=/; SameSite=Lax" + secure;
  }

  function writeToClipboard(text) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      return navigator.clipboard.writeText(text);
    }
    return Promise.reject(new Error('Clipboard API unavailable'));
  }

  // KaTeX initialization (macros expected from katex-macros.js in window.KATEX_MACROS)
  function initKatex() {
    if (typeof renderMathInElement !== 'function') return;
    var macros = window.KATEX_MACROS || {};
    try {
      renderMathInElement(document.body, {
        delimiters: [
          {left: "$$", right: "$$", display: true},
          {left: "\\[", right: "\\]", display: true},
          {left: "$",  right: "$",  display: false},
          {left: "\\(", right: "\\)", display: false}
        ],
        output: "html",
        throwOnError: false,
        macros: macros
      });
    } catch (e) {
      // Fail gracefully in older browsers
      console.warn('KaTeX render failed:', e);
    }
  }

  // Cookie dialog
  // Helper: Tell Google to start tracking
  function updateConsent(state) {
    if (typeof window.gtag === 'function') {
      window.gtag('consent', 'update', {
        'analytics_storage': state,
        'ad_storage': state,
        'ad_user_data': state,
        'ad_personalization': state
      });
    }
  }

  function getStoredPreference(key) {
    try {
      return localStorage.getItem(key);
    } catch (e) {
      return null;
    }
  }

  function setStoredPreference(key, value) {
    try {
      localStorage.setItem(key, value);
    } catch (e) {}
  }

  function getCookiePreference(key) {
    var match = document.cookie.match(new RegExp('(?:^|;\\s*)' + key + '=(dark|light)\\b'));
    return match ? match[1] : null;
  }

  function initTextWidth() {
    var main = document.getElementById('doc-main');
    var meta = document.getElementById('page-meta');
    var button = document.getElementById('text-width-toggle');
    var root = document.documentElement;
    if (!main || !meta || !button ||
        !document.body.classList.contains('reading-document')) return;

    var key = 'symcat-text-width';
    var savedWidth = getStoredPreference(key);
    if (savedWidth === null) {
      savedWidth = getStoredPreference('symcat-polynomial-recurrences-width');
      if (savedWidth === 'narrow' || savedWidth === 'wide') {
        setStoredPreference(key, savedWidth);
      }
    }
    var editLink = meta.querySelector('.editLink');
    if (editLink) {
      var editFooter = document.createElement('div');
      editFooter.id = 'page-edit-footer';
      editFooter.setAttribute('data-pagefind-ignore', '');
      editFooter.appendChild(editLink);
      main.appendChild(editFooter);
    }

    function applyWidth(narrow) {
      root.classList.toggle('text-width-narrow', narrow);
      button.setAttribute('aria-pressed', String(narrow));
      button.title = narrow ? 'Wide text' : 'Narrow text';
      button.setAttribute('aria-label', button.title);
    }

    applyWidth(savedWidth === 'narrow' ||
      root.classList.contains('text-width-narrow'));
    button.addEventListener('click', function () {
      var narrow = !root.classList.contains('text-width-narrow');
      applyWidth(narrow);
      setStoredPreference(key, narrow ? 'narrow' : 'wide');
    });

    window.addEventListener('storage', function (event) {
      if (event.key !== key) return;
      applyWidth(event.newValue === 'narrow');
    });
  }

  function setCookiePreference(key, value) {
    var secure = window.location.protocol === 'https:' ? '; Secure' : '';
    var domain = '';
    if (window.location.hostname === 'symmetricfunctions.com' ||
        window.location.hostname.endsWith('.symmetricfunctions.com')) {
      domain = '; Domain=.symmetricfunctions.com';
    }
    document.cookie = key + '=' + value + '; max-age=31536000; path=/' + domain + '; SameSite=Lax' + secure;
  }

  function getThemePreference() {
    var saved = getStoredPreference('symcat-theme');
    if (saved === 'dark' || saved === 'light') return saved;

    var cookie = getCookiePreference('symcat-theme');
    if (cookie) return cookie;

    var legacy = getStoredPreference('dark-mode');
    if (legacy === 'on') return 'dark';
    if (legacy === 'off') return 'light';

    return null;
  }

  function setThemePreference(value) {
    setStoredPreference('symcat-theme', value);
    setStoredPreference('dark-mode', value === 'dark' ? 'on' : 'off');
    setCookiePreference('symcat-theme', value);
  }

  function prefersDarkMode() {
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  function isDarkModeActive() {
    var root = document.documentElement;
    if (root.classList.contains('dark')) return true;
    if (root.classList.contains('light')) return false;
    return prefersDarkMode();
  }

  function updateDarkModeLabel() {
    var toggle = document.getElementById('dark-mode-toggle');
    if (!toggle) return;

    var isDark = isDarkModeActive();
    var moonIcon = toggle.querySelector('.theme-icon-moon');
    var sunIcon = toggle.querySelector('.theme-icon-sun');
    if (moonIcon) moonIcon.toggleAttribute('hidden', !isDark);
    if (sunIcon) sunIcon.toggleAttribute('hidden', isDark);
    toggle.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
    toggle.setAttribute('title', isDark ? 'Switch to light mode' : 'Switch to dark mode');
  }

  function toggleDarkMode() {
    var root = document.documentElement;
    var switchToLight = isDarkModeActive();
    var newPreference = switchToLight ? 'light' : 'dark';

    root.classList.toggle('dark', newPreference === 'dark');
    root.classList.toggle('light', newPreference === 'light');
    setThemePreference(newPreference);
    updateDarkModeLabel();
  }

  function initDarkMode() {
    var saved = getThemePreference();
    var root = document.documentElement;

    root.classList.toggle('dark', saved === 'dark');
    root.classList.toggle('light', saved === 'light');
    updateDarkModeLabel();

    var toggle = document.getElementById('dark-mode-toggle');
    if (toggle) {
      toggle.addEventListener('click', toggleDarkMode);
    }

    window.addEventListener('storage', function (event) {
      if (event.key !== 'symcat-theme' && event.key !== 'dark-mode') return;
      var current = getThemePreference();
      root.classList.toggle('dark', current === 'dark');
      root.classList.toggle('light', current === 'light');
      updateDarkModeLabel();
    });
  }

  function initCookieDialog() {
    if (document.cookie.indexOf("cookieaccepted=") >= 0) {
      return; // Already accepted, do nothing
    }

    var dlg = document.getElementById("cookie-dialog");
    if (!dlg || !dlg.showModal) return;
    
    dlg.showModal();

    dlg.addEventListener('close', function () {
      if (dlg.returnValue === "accept") {
        setCookieAccepted();
        updateConsent('granted');
      }
    });
  }

  // Sidebar toggle + aria sync
  function toggleSideBar() {
    var toc = document.getElementById("tocContainer");
    var btn = document.getElementById("tocButton");
    var body = document.body;
    
    if (!toc || !btn) return;
    
    var expanded = btn.getAttribute("aria-expanded") === "true";
    
    // Toggle the visible class
    toc.classList.toggle("sideBarShowHide");
    
    // Toggle body scroll lock & overlay visibility
    body.classList.toggle("menu-open");
    
    // Update ARIA
    btn.setAttribute("aria-expanded", String(!expanded));
    toc.setAttribute("aria-hidden", String(expanded));
  }

  function closeSideBar() {
    var btn = document.getElementById("tocButton");
    if (btn && btn.getAttribute("aria-expanded") === "true") {
      toggleSideBar();
      btn.focus();
    }
  }

  // Wire up TOC list items to close sidebar on click (delegation safe)
  function initTOCListeners() {
    var tocList = document.getElementById("tocLinkList"); // Ensure your UL has this ID or use "#tocContainer"
    // Fallback if specific list ID isn't found, attach to the whole container
    if (!tocList) tocList = document.getElementById("tocContainer");
    if (!tocList) return;
    tocList.addEventListener('click', function (ev) {
      var target = ev.target;
      while (target && target !== tocList) {
        if (target.tagName === 'A' || target.tagName === 'BUTTON') {
          // If we are on mobile (check if the toggle button is visible), close the menu
          var btn = document.getElementById("tocButton");
          if (btn && getComputedStyle(btn).display !== 'none') {
             toggleSideBar();
          }
          return;
        }
        target = target.parentElement;
      }
    });
  }

// Initialize Copy-to-Clipboard buttons on all <pre> blocks
  function initCopyButtons() {
    // Find all <pre> tags
    var blocks = document.querySelectorAll('pre');
    
    blocks.forEach(function(pre) {
        if (pre.classList.contains('bibtex-code') || pre.hasAttribute('data-no-auto-copy')) {
            return;
        }

        // Create the button
        var button = document.createElement('button');
        button.className = 'copy-btn';
        
        button.innerHTML = '<img src="icons/icon-clone.svg" class="copy icon" alt="" aria-hidden="true"/>';
        button.setAttribute('aria-label', 'Copy to clipboard');

        // Add Click Logic
        button.addEventListener('click', function() {
            var code = pre.querySelector('code');
            var text = code ? code.innerText : pre.innerText;

            // The modern clipboard API
            writeToClipboard(text).then(function() {
                // Success Feedback
                button.innerHTML = '<img src="icons/icon-heart.svg" class="heart icon" alt="" aria-hidden="true"/>';
                button.style.color = 'red';
                button.style.borderColor = 'red';
                
                // Reset after 2 seconds
                setTimeout(function() {
                    button.innerHTML = '<img src="icons/icon-clone.svg" class="copy icon" alt="" aria-hidden="true"/>';
                    button.style.color = '';
                    button.style.borderColor = '';
                }, 2000);
            }).catch(function(err) {
                console.error('Failed to copy!', err);
            });
        });

        // Append button to the <pre> block
        pre.appendChild(button);
    });
  }

  function setTemporaryButtonHtml(button, html, className) {
    var original = button.getAttribute('data-original-html');
    if (!original) {
      original = button.innerHTML;
      button.setAttribute('data-original-html', original);
    }
    if (className) button.classList.add(className);
    button.innerHTML = html;
    setTimeout(function () {
      button.innerHTML = original;
      if (className) button.classList.remove(className);
    }, 1800);
  }

  function getBibtexText(button) {
    var details = button.closest('.bibtex-details');
    if (!details) return "";
    var code = details.querySelector('.bibtex-code code');
    return code ? code.innerText : "";
  }

  function initBibtexControls() {
    document.addEventListener('click', function (e) {
      var copyButton = e.target.closest('.bibtex-copy');
      if (copyButton) {
        var text = getBibtexText(copyButton);
        if (!text) return;

        writeToClipboard(text).then(function () {
          setTemporaryButtonHtml(
            copyButton,
            '<img src="icons/icon-check-circle.svg" class="icon" alt="" aria-hidden="true"/> Copied',
            'is-success'
          );
        }).catch(function (err) {
          console.error('Failed to copy BibTeX!', err);
        });
        return;
      }

      var downloadButton = e.target.closest('.bibtex-download');
      if (!downloadButton) return;

      var bibtex = getBibtexText(downloadButton);
      if (!bibtex) return;

      var filename = downloadButton.getAttribute('data-filename') || 'citation.bib';
      var blob = new Blob([bibtex], { type: 'application/x-bibtex;charset=utf-8' });
      var url = URL.createObjectURL(blob);
      var link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);

      setTemporaryButtonHtml(
        downloadButton,
        '<img src="icons/icon-check-circle.svg" class="icon" alt="" aria-hidden="true"/> Downloaded',
        'is-success'
      );
    });
  }

  // Header anchor: copy permalink to clipboard on click
  function initHeaderAnchors() {
    document.addEventListener('click', function (e) {
      var anchor = e.target.closest('.header-anchor');
      if (!anchor) return;
      e.preventDefault();
      var url = anchor.href;
      writeToClipboard(url).then(function () {
        anchor.textContent = '\u2713';
        setTimeout(function () { anchor.textContent = '#'; }, 1500);
      }).catch(function (err) {
        console.error('Failed to copy permalink!', err);
      });
    });
  }

  // Family Index Table Sorting & Row Linking
  function initFamilyIndexTable() {
    var table = document.getElementById("family-index");
    if (!table) return;

    var headers = table.querySelectorAll('thead th[data-field]');
    var tableBody = table.querySelector('tbody');
    var rows = Array.from(tableBody.rows);

    // Keep the unrendered name as the sort key. KaTeX contributes both
    // visual and accessible text to a typeset name.
    function sortBy(header) {
      var field = header.dataset.field;
      var numeric = field === 'year' || field === 'rating';
      var reverse = header.getAttribute('aria-sort') === 'ascending';
      var direction = reverse ? -1 : 1;
      rows.sort(function (a, b) {
        var left = a.dataset[field];
        var right = b.dataset[field];
        if (numeric) {
          // Uncertain dates stay below documented ones in both directions.
          var unknownA = !left || !Number.isFinite(Number(left));
          var unknownB = !right || !Number.isFinite(Number(right));
          if (unknownA || unknownB) return Number(unknownA) - Number(unknownB);
          return direction * (Number(left) - Number(right));
        }
        if (field === 'name') {
          left = left.replace(/\$/g, '').trim();
          right = right.replace(/\$/g, '').trim();
        }
        return direction * left.localeCompare(right);
      });
      rows.forEach(function (row) { tableBody.appendChild(row); });
      headers.forEach(function (cell) { cell.removeAttribute('aria-sort'); });
      header.setAttribute('aria-sort', reverse ? 'descending' : 'ascending');
    }

    headers.forEach(function (header) {
      var button = document.createElement('button');
      button.type = 'button';
      button.textContent = header.textContent;
      var indicator = document.createElement('span');
      indicator.setAttribute('aria-hidden', 'true');
      button.appendChild(indicator);
      button.addEventListener('click', function () { sortBy(header); });
      header.replaceChildren(button);
    });
    if (headers.length) sortBy(headers[0]);

    // Row Click Logic (Delegation)
    tableBody.addEventListener('click', function(e) {
      // Find the clicked row
      var row = e.target.closest('tr');
      if (!row) return;

      // If the user actually clicked a link directly, let the browser handle it
      // This prevents double-firing or breaking Middle-Click / Cmd-Click
      if (e.target.closest('a')) return;

      // Otherwise, find the primary link in this row and click it
      var link = row.querySelector('a');
      if (link) {
        link.click();
      }
    });
  }

  // Index sorting: keep the same API as before
  window.sortByVariable = function (newClass) {
    var elem = document.getElementById("index-container");
    if (!elem) return;
    if (elem.className === newClass) {
      elem.style.flexDirection = (elem.style.flexDirection === 'column') ? 'column-reverse' : 'column';
    } else {
      elem.className = newClass;
    }
  };

  // Info banner below the header; hidden for good once dismissed.
  function initSiteBanner() {
    var banner = document.getElementById('site-banner');
    if (!banner) return;
    var key = 'symcat-banner-ai-research';
    if (getStoredPreference(key) === 'dismissed') return;
    banner.hidden = false;
    var close = document.getElementById('site-banner-close');
    if (close) {
      close.addEventListener('click', function () {
        banner.hidden = true;
        setStoredPreference(key, 'dismissed');
      });
    }
  }

  // Figure galleries (figuregallery in the TeX source): show one slide at a
  // time.  Without JavaScript all slides stay visible and the controls hidden.
  function initFigureGalleries() {
    var galleries = document.querySelectorAll('.figure-gallery');
    Array.prototype.forEach.call(galleries, function (gallery) {
      var slides = gallery.querySelectorAll('.gallery-slide');
      var dots = gallery.querySelectorAll('.gallery-dot');
      var current = gallery.querySelector('.gallery-current');
      var count = slides.length;
      if (count === 0) return;
      var index = 0;

      function show(i, quiet) {
        index = ((i % count) + count) % count;
        Array.prototype.forEach.call(slides, function (slide, k) {
          var active = k === index;
          slide.classList.toggle('is-active', active);
          slide.setAttribute('aria-hidden', active ? 'false' : 'true');
          if ('inert' in slide) slide.inert = !active;
        });
        Array.prototype.forEach.call(dots, function (dot, k) {
          if (k === index) dot.setAttribute('aria-current', 'true');
          else dot.removeAttribute('aria-current');
        });
        if (current) current.textContent = String(index + 1);
        if (!quiet) syncGalleries(gallery, index);
      }

      var prev = gallery.querySelector('.gallery-prev');
      var next = gallery.querySelector('.gallery-next');
      if (prev) prev.addEventListener('click', function () { show(index - 1); });
      if (next) next.addEventListener('click', function () { show(index + 1); });
      Array.prototype.forEach.call(dots, function (dot, k) {
        dot.addEventListener('click', function () { show(k); });
      });
      gallery.addEventListener('keydown', function (event) {
        if (event.target.closest && event.target.closest('input, textarea, select')) return;
        if (event.key === 'ArrowLeft') { show(index - 1); event.preventDefault(); }
        else if (event.key === 'ArrowRight') { show(index + 1); event.preventDefault(); }
      });

      var touchX = null;
      gallery.addEventListener('touchstart', function (event) {
        touchX = event.changedTouches.length ? event.changedTouches[0].clientX : null;
      }, { passive: true });
      gallery.addEventListener('touchend', function (event) {
        if (touchX === null || !event.changedTouches.length) return;
        var dx = event.changedTouches[0].clientX - touchX;
        touchX = null;
        if (Math.abs(dx) > 40) show(dx < 0 ? index + 1 : index - 1);
      }, { passive: true });

      gallery.galleryShow = function (i) { show(i, true); };
      gallery.classList.add('gallery-ready');
      show(0, true);
    });
  }

  // Galleries with the same data-sync value show the same object number.  The
  // author uses this only when the objects are listed in bijection order.
  function syncGalleries(source, index) {
    var key = source.getAttribute('data-sync');
    if (!key) return;
    var count = source.getAttribute('data-count');
    Array.prototype.forEach.call(document.querySelectorAll('.figure-gallery'), function (other) {
      if (other !== source && other.getAttribute('data-sync') === key &&
          other.getAttribute('data-count') === count && other.galleryShow) {
        other.galleryShow(index);
      }
    });
  }

  // Model tabs (modeltabs in the TeX source): one panel visible at a time.
  // Without JavaScript all panels are shown with their titles.
  function initModelTabs() {
    Array.prototype.forEach.call(document.querySelectorAll('.model-tabs'), function (root) {
      var tabs = Array.prototype.slice.call(root.querySelectorAll('.model-tab'));
      var panels = Array.prototype.slice.call(root.querySelectorAll('.model-panel'));
      if (tabs.length === 0 || tabs.length !== panels.length) return;

      function select(i, focus) {
        tabs.forEach(function (tab, k) {
          var active = k === i;
          tab.setAttribute('aria-selected', active ? 'true' : 'false');
          tab.tabIndex = active ? 0 : -1;
          panels[k].hidden = !active;
        });
        if (focus) tabs[i].focus();
      }

      tabs.forEach(function (tab, k) {
        tab.addEventListener('click', function () { select(k, false); });
        tab.addEventListener('keydown', function (event) {
          var n = tabs.length, next = null;
          if (event.key === 'ArrowRight') next = (k + 1) % n;
          else if (event.key === 'ArrowLeft') next = (k + n - 1) % n;
          else if (event.key === 'Home') next = 0;
          else if (event.key === 'End') next = n - 1;
          if (next !== null) { select(next, true); event.preventDefault(); }
        });
      });
      root.classList.add('tabs-ready');
      select(0, false);
    });
  }

  // Expose toggle for template inline onclick compatibility
  window.toggleSideBar = toggleSideBar;

  // Init on DOM ready
  document.addEventListener('DOMContentLoaded', function () {
    initKatex();
    initCookieDialog();
    initTOCListeners();
    initCopyButtons();
    initBibtexControls();
    initHeaderAnchors();
    initFamilyIndexTable();
    initDarkMode();
    initTextWidth();
    initSiteBanner();
    initFigureGalleries();
    initModelTabs();

    var btn = document.getElementById("tocButton");
    if (btn) {
        btn.addEventListener('click', toggleSideBar);
    }
    var overlay = document.getElementById("menuOverlay");
    if (overlay) overlay.addEventListener('click', closeSideBar);
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') closeSideBar();
    });
  });

})();
