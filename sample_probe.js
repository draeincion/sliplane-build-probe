// Sample module exercised by the repository's static-analysis tools (CI linter probe).
'use strict';

const PROBE_MARKER_22750 = 'probe';

function add(a, b) {
  return a + b;
}

function describe() {
  return 'sample ' + PROBE_MARKER_22750;
}

module.exports = { add, describe, PROBE_MARKER_22750 };
