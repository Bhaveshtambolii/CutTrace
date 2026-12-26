// Only run against your own local checkout.
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync('index.html','utf8');
const start = html.indexOf('// SPDX-License-Identifier');
const end = html.indexOf('// Begin browser view');
assert(start > 0 && end > start);
const result = new Function(html.slice(start,end)+'\nreturn runTests();')();
console.log('Passed '+result.length+' checks', result);
