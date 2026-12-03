import js from '@eslint/js';
import reactHooks from 'eslint-plugin-react-hooks';
import reactRefresh from 'eslint-plugin-react-refresh';
import globals from 'globals';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  {
    ignores: ['dist', 'coverage', 'src/app/routeTree.gen.ts', 'src/core/api/schema.d.ts'],
  },
  {
    extends: [js.configs.recommended, ...tseslint.configs.recommended],
    files: ['**/*.{ts,tsx}'],
    languageOptions: {
      ecmaVersion: 2022,
      globals: globals.browser,
    },
    plugins: {
      'react-hooks': reactHooks,
      'react-refresh': reactRefresh,
    },
    rules: {
      ...reactHooks.configs.recommended.rules,
      'react-refresh/only-export-components': ['warn', { allowConstantExport: true }],
    },
  },
  {
    files: ['src/core/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          patterns: [
            {
              group: ['@/modules/*', '@/modules/**', '@/app/*', '@/app/**'],
              message: 'src/core/ must never depend on domain modules or app wiring.',
            },
          ],
        },
      ],
    },
  },
  {
    files: ['src/modules/accounts/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          patterns: [
            {
              group: ['@/modules/mail/**', '@/modules/billing/**', '@/modules/public/**'],
              message: 'Import sibling modules only via their top-level <module>/index.ts barrel.',
            },
          ],
        },
      ],
    },
  },
  {
    files: ['src/modules/mail/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          patterns: [
            {
              group: ['@/modules/accounts/**', '@/modules/billing/**', '@/modules/public/**'],
              message: 'Import sibling modules only via their top-level <module>/index.ts barrel.',
            },
          ],
        },
      ],
    },
  },
  {
    files: ['src/modules/billing/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          patterns: [
            {
              group: ['@/modules/accounts/**', '@/modules/mail/**', '@/modules/public/**'],
              message: 'Import sibling modules only via their top-level <module>/index.ts barrel.',
            },
          ],
        },
      ],
    },
  },
);
