/* Zix Apps - private visit / download counters.
   Visitors can only add 1 to a counter. Reading the counters requires
   signing in with the owner's verified Google account (enforced by the
   Realtime Database security rules, not by this file). */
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
  var ready = null;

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

  function bump(path) {
    boot().then(function (db) {
      db.ref("stats/" + path).set(firebase.database.ServerValue.increment(1)).catch(function () {});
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

  var p = pageKey();
  if (p && oncePerSession("zxv:" + p)) bump(p + "/visits");

  document.addEventListener("click", function (ev) {
    var node = ev.target;
    while (node && node !== document && !(node.tagName && node.tagName.toLowerCase() === "a")) node = node.parentNode;
    if (!node || node === document) return;
    var key = apkKey(node.getAttribute ? node.getAttribute("href") : "");
    if (key) bump(key + "/downloads");
  }, true);
})();
