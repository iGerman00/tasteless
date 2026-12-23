const js = require('@eslint/js');
const globals = require('globals');

module.exports = [
  { ignores: ['docs/data.js'] },
  js.configs.recommended,
  { files: ['docs/*.js'], languageOptions: { sourceType: 'script', globals: globals.browser } },
  { files: ['tests/*.js', 'tools/*.js', '*.config.js'], languageOptions: { sourceType: 'commonjs', globals: { ...globals.node, ...globals.browser } } },
  { rules: { eqeqeq: ['error', 'always', { null: 'ignore' }], 'prefer-const': 'error', 'no-var': 'error' } },
];
