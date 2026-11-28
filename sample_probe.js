// Sample file exercised by CI static-analysis tools (probe).
'use strict';
const CRP22762_SRC = 1;
function demo(x) { return x + CRP22762_SRC; }
module.exports = { demo };
