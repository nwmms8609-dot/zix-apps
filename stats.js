/* Zix Apps - anonymous aggregate counters.
   A visitor can only add 1 to a counter. Nothing about an individual
   visitor is stored: no IP address, no cookie, no per-visitor record -
   only running totals. Reading the numbers requires the owner's verified
   Google account (enforced by the Realtime Database rules, not here). */
(function () {
  var FIREBASE = {
    apiKey: "AIzaSyABtKYw5uoc656xFC8MJEYanhZ801OHDzY",
    authDomain: "zix-nt.firebaseapp.com",
    databaseURL: "https://zix-nt-default-rtdb.europe-west1.firebasedatabase.app",
    projectId: "zix-nt",
    storageBucket: "zix-nt.firebasestorage.app",
    messagingSenderId: "919857074992",
    appId: "1:919857074992:web:579bc5dea73f248e44aef5"
  };
  var SDK = "https://www.gstatic.com/firebasejs/10.12.5/";
  var GEO = "https://ipwho.is/";
  var ready = null;

  /* ---- fixed key lists (the database rules accept only these) ---- */
  var TAG_KEYS = {
    "wa-status": "p_wa_status",
    "wa-group": "p_wa_group",
    "wa-dm": "p_wa_dm",
    "tt-bio": "p_tt_bio",
    "tt-video": "p_tt_video",
    "ig-bio": "p_ig_bio",
    "ig-story": "p_ig_story",
    "tg": "p_tg_channel",
    "fb": "p_fb_group",
    "yt": "p_yt_desc"
  };
  var BASE_KEYS = {
    direct: 1, internal: 1, whatsapp: 1, tiktok: 1, instagram: 1,
    facebook: 1, google: 1, youtube: 1, telegram: 1, twitter: 1, other: 1
  };
  var AREA_KEYS = {
    telaviv: 1, center: 1, haifa: 1, north: 1, jerusalem: 1,
    south: 1, judea: 1, abroad: 1, unknown: 1
  };
  var NET_KEYS = {
    cellcom: 1, partner: 1, pelephone: 1, hot: 1, bezeq: 1,
    golan: 1, yes: 1, xfone: 1, other: 1, unknown: 1
  };

  function loadScript(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.onload = resolve;
      s.onerror = reject;
      document.head.appendChild(s);
    });
  }

  function boot() {
    if (!ready) {
      ready = loadScript(SDK + "firebase-app-compat.js")
        .then(function () { return loadScript(SDK + "firebase-database-compat.js"); })
        .then(function () {
          var app = firebase.apps && firebase.apps.length ? firebase.app() : firebase.initializeApp(FIREBASE);
          return app.database();
        });
    }
    return ready;
  }

  function bump(path) {
    boot().then(function (db) {
      db.ref("stats/" + path).set(firebase.database.ServerValue.increment(1)).catch(function () {});
    }).catch(function () {});
  }

  function bumpTraffic(path) {
    boot().then(function (db) {
      db.ref("traffic/" + path).set(firebase.database.ServerValue.increment(1)).catch(function () {});
    }).catch(function () {});
  }

  function oncePerSession(key) {
    try {
      if (sessionStorage.getItem(key)) return false;
      sessionStorage.setItem(key, "1");
      return true;
    } catch (e) {
      return true;
    }
  }

  function sessGet(k) {
    try { return sessionStorage.getItem(k); } catch (e) { return null; }
  }
  function sessSet(k, v) {
    try { sessionStorage.setItem(k, v); } catch (e) {}
  }

  function slug(v) {
    return String(v || "").toLowerCase().replace(/\.(html?|apk)$/i, "").replace(/[^a-z0-9_-]/g, "");
  }

  function pageKey() {
    var parts = location.pathname.split("/");
    var last = parts[parts.length - 1] || "";
    if (!last || /^index\.html?$/i.test(last)) return "index";
    return slug(last);
  }

  function apkKey(href) {
    if (!href) return null;
    var clean = String(href).split("#")[0].split("?")[0];
    var file = clean.split("/").pop() || "";
    if (!/\.apk$/i.test(file)) return null;
    return slug(file);
  }

  /* ---- where the visit came from ---- */
  function urlTag() {
    try {
      var q = new URL(location.href).searchParams;
      var v = (q.get("s") || q.get("src") || q.get("utm_source") || "").toLowerCase().trim();
      return v;
    } catch (e) {
      return "";
    }
  }

  function referrerSource() {
    var host = "";
    try { host = new URL(document.referrer || "").hostname.toLowerCase(); } catch (e) { host = ""; }
    if (!host) return "direct";
    if (host === location.hostname.toLowerCase()) return "internal";
    if (/(^|\.)wa\.me$|whatsapp\.(com|net)$/.test(host)) return "whatsapp";
    if (/(^|\.)tiktok\.com$/.test(host)) return "tiktok";
    if (/(^|\.)instagram\.com$/.test(host)) return "instagram";
    if (/(^|\.)facebook\.com$|(^|\.)fb\.(com|me)$/.test(host)) return "facebook";
    if (/(^|\.)google\.[a-z.]+$/.test(host)) return "google";
    if (/(^|\.)youtube\.com$|(^|\.)youtu\.be$/.test(host)) return "youtube";
    if (/(^|\.)t\.me$|(^|\.)telegram\.(me|org)$/.test(host)) return "telegram";
    if (/(^|\.)twitter\.com$|(^|\.)x\.com$|(^|\.)t\.co$/.test(host)) return "twitter";
    return "other";
  }

  function knownSource(k) {
    if (!k) return false;
    if (BASE_KEYS[k]) return true;
    for (var t in TAG_KEYS) { if (TAG_KEYS[t] === k) return true; }
    return false;
  }

  function source() {
    var cached = sessGet("zxs");
    if (knownSource(cached)) return cached;
    var tag = urlTag();
    var key = tag && TAG_KEYS[tag] ? TAG_KEYS[tag] : referrerSource();
    if (!knownSource(key)) key = "other";
    sessSet("zxs", key);
    return key;
  }

  /* ---- when (Israel time) ---- */
  function israelTime() {
    var d = new Date();
    var hour = d.getHours();
    var dow = d.getDay();
    try {
      var parts = new Intl.DateTimeFormat("en-US", {
        timeZone: "Asia/Jerusalem", hour: "2-digit", hour12: false, weekday: "short"
      }).formatToParts(d);
      parts.forEach(function (p) {
        if (p.type === "hour") hour = parseInt(p.value, 10) % 24;
        if (p.type === "weekday") {
          var i = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].indexOf(p.value);
          if (i >= 0) dow = i;
        }
      });
    } catch (e) {}
    return { hour: hour, dow: dow };
  }

  /* ---- approximate area and network (aggregate buckets only) ---- */
  function mapArea(j) {
    var cc = String(j.country_code || "").toUpperCase();
    if (!cc) return "unknown";
    if (cc !== "IL") return "abroad";
    var s = (String(j.region || "") + " " + String(j.city || "")).toLowerCase();
    if (/tel[- ]?aviv|תל[- ]?אביב/.test(s)) return "telaviv";
    if (/jerusalem|ירושל/.test(s)) return "jerusalem";
    if (/haifa|חיפ/.test(s)) return "haifa";
    if (/judea|samaria|west bank|יהודה/.test(s)) return "judea";
    if (/north|zafon|galil|צפון|גליל/.test(s)) return "north";
    if (/south|darom|negev|דרום|נגב/.test(s)) return "south";
    if (/center|central|merkaz|מרכז|sharon|השרון/.test(s)) return "center";
    return "unknown";
  }

  function mapNet(j) {
    var c = j.connection || {};
    var s = String(c.isp || c.org || "").toLowerCase();
    if (!s) return "unknown";
    if (s.indexOf("cellcom") >= 0) return "cellcom";
    if (s.indexOf("partner") >= 0) return "partner";
    if (s.indexOf("pelephone") >= 0) return "pelephone";
    if (s.indexOf("golan") >= 0) return "golan";
    if (s.indexOf("bezeq") >= 0) return "bezeq";
    if (/(^|[^a-z])hot([^a-z]|$)|hot ?mobile|hotnet/.test(s)) return "hot";
    if (/(^|[^a-z])yes([^a-z]|$)/.test(s)) return "yes";
    if (/xfone|we-?com|012/.test(s)) return "xfone";
    return "other";
  }

  function geo() {
    var cached = sessGet("zxg");
    if (cached) return Promise.resolve(cached.split("|"));
    return new Promise(function (resolve) {
      var done = false;
      var ctrl = null;
      try { ctrl = new AbortController(); } catch (e) {}
      function finish(a, n) {
        if (done) return;
        done = true;
        if (!AREA_KEYS[a]) a = "unknown";
        if (!NET_KEYS[n]) n = "unknown";
        sessSet("zxg", a + "|" + n);
        resolve([a, n]);
      }
      var timer = setTimeout(function () { finish("unknown", "unknown"); }, 4000);
      if (ctrl) setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, 4000);
      try {
        fetch(GEO, ctrl ? { signal: ctrl.signal, cache: "no-store", credentials: "omit" } : { cache: "no-store", credentials: "omit" })
          .then(function (r) { return r.json(); })
          .then(function (j) {
            clearTimeout(timer);
            if (!j || j.success === false) return finish("unknown", "unknown");
            finish(mapArea(j), mapNet(j));
          })
          .catch(function () { clearTimeout(timer); finish("unknown", "unknown"); });
      } catch (e) {
        clearTimeout(timer);
        finish("unknown", "unknown");
      }
    });
  }

  /* ---- counting ---- */
  var p = pageKey();
  if (p && oncePerSession("zxv:" + p)) bump(p + "/visits");

  var src = source();

  if (oncePerSession("zxt")) {
    bumpTraffic("src/" + src + "/visits");
    var t = israelTime();
    bumpTraffic("when/" + t.dow + "/" + t.hour + "/visits");
    geo().then(function (g) {
      bumpTraffic("area/" + g[0] + "/visits");
      bumpTraffic("net/" + g[1] + "/visits");
    });
  }

  document.addEventListener("click", function (ev) {
    var node = ev.target;
    while (node && node !== document && !(node.tagName && node.tagName.toLowerCase() === "a")) node = node.parentNode;
    if (!node || node === document) return;
    var key = apkKey(node.getAttribute ? node.getAttribute("href") : "");
    if (!key) return;
    bump(key + "/downloads");
    bumpTraffic("src/" + src + "/downloads");
  }, true);
})();
