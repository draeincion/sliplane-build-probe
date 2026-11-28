// Sample file exercised by CI static-analysis tools (probe CRP22765).
'use strict';
const CRP22765_SRC = 1;
function demo(x) { return x + CRP22765_SRC; }
module.exports = { demo };
