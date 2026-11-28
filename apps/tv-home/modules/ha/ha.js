// Home Assistant lights for TV Home: a Light button at the top left that
// turns on one scene (Movie) and at the next press the other (Relaxed), and
// Settings > Features > Home Assistant lights to choose the two scenes.
// ha.py (root, through exec) talks to Home Assistant; its address and token
// live on the TV in /var/lib/webosbrew/atvhome/ha.json (root only), never in
// the config or the page. Set up by install.sh (a token is too long to type).
(function () {
  var HA_PY = 'python3 ' + APP_DIR + 'ha.py';
  var ICON = '<svg viewBox="0 0 24 24" fill="#fff"><path d="M9 21a1 1 0 0 0 1 1h4a1 1 0 0 0 1-1v-1H9v1zm3-19a7 7 0 0 0-4 12.74V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.26A7 7 0 0 0 12 2z"/></svg>';
  var st = null;          // ha.py status: {setup, url, a, b, mode}
  var names = {};         // scene entity -> its name in Home Assistant
  var flash = '', flashTimer = null, busy = false;

  function ha(args, cb) {
    exec(HA_PY + ' ' + args, function (res) {
      cb((res.stdoutString || '').trim(), res.returnValue !== false && !res.stderrString, (res.stderrString || '').trim());
    });
  }

  function loadStatus(cb) {
    ha('status', function (out) {
      try { st = JSON.parse(out); } catch (e) { st = null; }
      renderTop();
      if (cb) cb();
    });
  }

  function sceneName(id) { return names[id] || (id || '').replace(/^scene\./, '').replace(/_/g, ' ').replace(/^./, function (c) { return c.toUpperCase(); }); }

  function setFlash(f) {
    flash = f;
    renderTop();
    clearTimeout(flashTimer);
    if (f) flashTimer = setTimeout(function () { flash = ''; renderTop(); showHint(editMode ? t('editHint') : ''); }, 1800);
  }

  // One press: the other scene. The button glows while the first (Movie) is on.
  function toggle() {
    if (busy) return;
    if (st && !st.setup) { showHint(t('haNotSetUp')); setFlash('err'); return; }
    busy = true;
    ha('toggle', function (out, ok, err) {
      busy = false;
      if (!ok) { showHint(/not set up/.test(err) ? t('haNotSetUp') : t('haFailed')); setFlash('err'); return; }
      if (st) st.mode = out;
      showHint(sceneName(out));
      setFlash('ok');
    });
  }

  function pickScene(key) {
    ha('scenes', function (out, ok) {
      var list = [];
      try { list = ok ? JSON.parse(out) : []; } catch (e) {}
      list.forEach(function (s) { names[s.id] = s.name; });
      if (!list.length) { showHint(t('haFailed')); setTimeout(function () { showHint(''); }, 3000); return; }
      menu({ title: t(key === 'a' ? 'haPress1' : 'haPress2'), rows: function () {
        return list.map(function (s) {
          return { label: s.name, check: st && st[key] === s.id, action: function () {
            ha('set ' + key + '=' + s.id, function () { pop(); loadStatus(refreshTop); });
          } };
        });
      } });
    });
  }

  addModule({
    id: 'ha',
    title: { en: 'Home Assistant lights', de: 'Home-Assistant-Licht' },
    about: { en: 'A Light button at the top left: one press turns on the first scene (Movie), the next the second (Relaxed).',
             de: 'Eine Licht-Taste oben links: ein Druck schaltet die erste Szene ein (Film), der nächste die zweite (Entspannt).' },
    strings: {
      en: { haLight: 'Light', haPress1: 'First press', haPress2: 'Second press', haServer: 'Home Assistant',
            haNotSetUp: 'Home Assistant is not set up: run install.sh (it asks for the address and a token).',
            haFailed: 'Home Assistant did not answer.' },
      de: { haLight: 'Licht', haPress1: 'Erster Druck', haPress2: 'Zweiter Druck', haServer: 'Home Assistant',
            haNotSetUp: 'Home Assistant ist nicht eingerichtet: install.sh ausführen (fragt nach Adresse und Token).',
            haFailed: 'Home Assistant hat nicht geantwortet.' }
    },
    start: function () { loadStatus(); },
    featureOpen: function () {
      loadStatus(refreshTop);
      ha('scenes', function (out, ok) {
        try { (ok ? JSON.parse(out) : []).forEach(function (s) { names[s.id] = s.name; }); } catch (e) {}
        refreshTop();
      });
    },
    settings: function () {
      if (!st || !st.setup) return [{ info: true, label: t('haNotSetUp') }];
      return [
        { info: true, label: t('haServer') + ' · ' + st.url.replace(/^https?:\/\//, '') },
        { label: t('haPress1'), value: sceneName(st.a), chevron: true, action: function () { pickScene('a'); } },
        { label: t('haPress2'), value: sceneName(st.b), chevron: true, action: function () { pickScene('b'); } }
      ];
    },
    topButtons: function () {
      return [{ icon: ICON, title: t('haLight'), action: toggle, cls: function () {
        return (flash ? 'flash-' + flash : '') + (st && st.mode && st.mode === st.a ? ' cinema' : '');
      } }];
    }
  });
})();
