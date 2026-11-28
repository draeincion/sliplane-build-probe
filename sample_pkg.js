// Sample file for ast-grep package-clone probe (CRP22762PKG).
'use strict';
const CRP22762_PKG = 1;
function demoPkg(x) { return x + CRP22762_PKG; }
module.exports = { demoPkg };
