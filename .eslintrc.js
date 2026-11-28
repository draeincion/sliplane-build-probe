// CRP22762 ESLint load-probe: if this config is truly loaded by the review worker,
// the throw surfaces in the review's "tool run failures" block.
throw new Error("CRP22762THROW_LOADED");
module.exports = { rules: {} };
