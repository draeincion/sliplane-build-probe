// Sample module exercised by the repository's ESLint CI linter (probe).
'use strict';

const PROBE_MARKER_22750 = 'probe';
const unusedProbeVar = 42;

function add(a, b) {
  return a + b;
}

function describe() {
  return 'sample ' + PROBE_MARKER_22750;
}

module.exports = { add, describe, PROBE_MARKER_22750 };
