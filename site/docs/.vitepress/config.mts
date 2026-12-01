import { defineConfig } from 'vitepress'

function normalizeBase(raw: string | undefined): string {
  const trimmed = (raw ?? '/ar-rh-proof-skeleton/').trim()
  if (!trimmed || trimmed === '/') {
    return '/'
  }
  const withLeading = trimmed.startsWith('/') ? trimmed : `/${trimmed}`
  return withLeading.endsWith('/') ? withLeading : `${withLeading}/`
}

const base = normalizeBase(process.env.VITEPRESS_BASE)

export default defineConfig({
  base,
  title: 'Riemann Hypothesis Proof Explainer',
  description:
    'Concept-first, multi-level explainer grounded in the Lean 4 formal proof of the Riemann Hypothesis.',
  cleanUrls: true,
  appearance: false,
  // VitePress 1.6.4's viewport link-prefetch handler assumes an HTML anchor's
  // `pathname`; inline SVG links crash it, so keep the site console-clean.
  router: {
    prefetchLinks: false,
  },
  markdown: {
    math: true,
  },
  themeConfig: {
    siteTitle: 'RH Proof Explainer',
    nav: [
      { text: 'Home', link: '/' },
      { text: 'Proof Journey', link: '/stages/00_statement/proof-journey' },
      {
        text: 'Stages',
        items: [
          {
            text: 'Stage 00 — Formal Statement',
            link: '/stages/00_statement/overview',
          },
          {
            text: 'Stage 01 — The Theorem & Its Reduction',
            link: '/stages/01_reduction/overview',
          },
          {
            text: 'Stage 02 — Derivatives of Theta Functions',
            link: '/stages/02_derivatives/overview',
          },
          {
            text: 'Stage 03 — Upper Bound (Theorem A)',
            link: '/stages/03_upper_bound/overview',
          },
          {
            text: 'Stage 04 — Spanning (Theorem B)',
            link: '/stages/04_spanning/overview',
          },
          {
            text: 'Stage 05 — Determinant (Theorem C, Pt 1)',
            link: '/stages/05_determinant/overview',
          },
          {
            text: 'Stage 06 — One Lift (Theorem C, Pt 2)',
            link: '/stages/06_one_lift/overview',
          },
          {
            text: 'Stage 07 — Congruences & Galois (Theorem C, Pt 3)',
            link: '/stages/07_congruences/overview',
          },
        ],
      },
      { text: 'Concepts', link: '/concepts/' },
      {
        text: 'Upstream Lean Repo',
        link: 'https://github.com/leanprover-community/riemann-hypothesis',
      },
    ],
    // Path-keyed multi-sidebar: stage reading, concept browsing, and a compact
    // landing fallback stay separate so docFooter never bleeds across journeys.
    sidebar: {
      '/stages/': [
        { text: 'Concept Index', link: '/concepts/' },
      {
        text: 'Stage 00 — Formal Statement',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/00_statement/overview' },
          { text: 'Full Proof Journey & 20-Step Map', link: '/stages/00_statement/proof-journey' },
          { text: 'Main Theorems & Challenges', link: '/stages/00_statement/main-theorems' },
          { text: 'Statement Definitions', link: '/stages/00_statement/statement-definitions' },
          { text: 'Formal Conjectures Equivalence', link: '/stages/00_statement/formal-conjectures' },
        ],
      },
      {
        text: 'Stage 01 — The Theorem & Its Reduction',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/01_reduction/overview' },
          { text: 'One-Sided Criterion & GRH', link: '/stages/01_reduction/one-sided-criterion' },
          { text: 'Main Inequality & Theorems A/B', link: '/stages/01_reduction/main-inequality' },
          { text: 'Twisted Lattices & Product Formula', link: '/stages/01_reduction/twisted-lattices' },
        ],
      },
      {
        text: 'Stage 02 — Derivatives of Theta Functions',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/02_derivatives/overview' },
          { text: 'Formal Groups & Divisibility', link: '/stages/02_derivatives/formal-group-and-divisibility' },
          { text: 'Tight Frames & Integral Vacuum', link: '/stages/02_derivatives/tight-frames-and-integral-vacuum' },
          { text: 'Sharpness: Bound Attained', link: '/stages/02_derivatives/sharpness-bound-attained' },
        ],
      },
      {
        text: 'Stage 03 — Upper Bound (Theorem A)',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/03_upper_bound/overview' },
          { text: 'Iterated Seesaw Identity', link: '/stages/03_upper_bound/seesaw-identity' },
          { text: 'Short Columns & Archimedean Size', link: '/stages/03_upper_bound/short-columns-and-archimedean-size' },
          { text: 'Local Divisibility & Elementary Divisors', link: '/stages/03_upper_bound/local-divisibility-and-elementary-divisors' },
        ],
      },
      {
        text: 'Stage 04 — Spanning (Theorem B)',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/04_spanning/overview' },
          { text: 'Multiplicity Equality & Spanning', link: '/stages/04_spanning/equal-multiplicities-and-spanning' },
          { text: 'Unfolding & Second Moments', link: '/stages/04_spanning/unfolding-and-second-moments' },
          { text: 'Kloosterman Sieve & Remaining Terms', link: '/stages/04_spanning/main-term-sieve-and-remaining-terms' },
        ],
      },
      {
        text: 'Stage 05 — Determinant (Theorem C, Pt 1)',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/05_determinant/overview' },
          { text: 'Exchange & One Square', link: '/stages/05_determinant/exchange-and-one-square' },
          { text: 'Chain Determinant & Auxiliary Forms', link: '/stages/05_determinant/chain-determinant-and-auxiliary-forms' },
          { text: 'Regular Twists & Theorem C', link: '/stages/05_determinant/regular-twists-and-theorem-c' },
        ],
      },
      {
        text: 'Stage 06 — One Lift (Theorem C, Pt 2)',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/06_one_lift/overview' },
          { text: 'Three Exchanges & Gluing Maps', link: '/stages/06_one_lift/three-exchanges-and-gluing-maps' },
          { text: 'False Lifts & Twisted L-Values', link: '/stages/06_one_lift/false-lifts-and-twisted-l-values' },
          { text: 'Lift Volume Height', link: '/stages/06_one_lift/lift-volume-height' },
        ],
      },
      {
        text: 'Stage 07 — Congruences & Galois (Theorem C, Pt 3)',
        collapsed: true,
        items: [
          { text: 'Overview', link: '/stages/07_congruences/overview' },
          { text: 'Crystalline Lifting & Local Defect', link: '/stages/07_congruences/crystalline-lifting-and-local-defect' },
          { text: 'Main Summands & Twisting Theorem', link: '/stages/07_congruences/main-summands-and-twisting-theorem' },
          { text: 'Ribet Denominators & Regular Twists', link: '/stages/07_congruences/ribet-denominators-and-regular-twists' },
        ],
      },
      ],
      '/concepts/': [
        { text: 'All Concept Cards', link: '/concepts/' },
      {
        text: 'Stage 00 — Formal Statement',
        collapsed: true,
        items: [
          { text: 'analytic continuation', link: '/concepts/analytic-continuation' },
          { text: 'arithmetic height', link: '/concepts/arithmetic-height' },
          { text: 'complex plane', link: '/concepts/complex-plane' },
          { text: 'critical line', link: '/concepts/critical-line' },
          { text: 'critical strip', link: '/concepts/critical-strip' },
          { text: 'Dirichlet character', link: '/concepts/dirichlet-character' },
          { text: 'Dirichlet L-function', link: '/concepts/dirichlet-l-function' },
          { text: 'formal verification', link: '/concepts/formal-verification' },
          { text: 'infinite series', link: '/concepts/infinite-series' },
          { text: 'prime number', link: '/concepts/prime-number' },
          { text: 'primitive character', link: '/concepts/primitive-character' },
          { text: 'Riemann Hypothesis', link: '/concepts/riemann-hypothesis' },
          { text: 'Riemann zeta function', link: '/concepts/riemann-zeta-function' },
          { text: 'trivial zero', link: '/concepts/trivial-zeros' },
          { text: 'twisted lattice', link: '/concepts/twisted-lattice' },
        ],
      },
      {
        text: 'Stage 01 — The Theorem & Its Reduction',
        collapsed: true,
        items: [
          { text: 'Gram determinant', link: '/concepts/gram-determinant' },
          { text: 'Landau\'s lemma', link: '/concepts/landaus-lemma' },
          { text: 'Poincaré map', link: '/concepts/poincare-map' },
          { text: 'quadratic twist', link: '/concepts/quadratic-twist' },
          { text: 'von Mangoldt function', link: '/concepts/von-mangoldt-function' },
        ],
      },
      {
        text: 'Stage 02 — Derivatives of Theta Functions',
        collapsed: true,
        items: [
          { text: 'complex multiplication', link: '/concepts/complex-multiplication' },
          { text: 'elliptic theta function', link: '/concepts/elliptic-theta-function' },
          { text: 'formal group law', link: '/concepts/formal-group-law' },
          { text: 'Schur jet', link: '/concepts/schur-jet' },
          { text: 'theta normal form', link: '/concepts/theta-normal-form' },
          { text: 'tight frame', link: '/concepts/tight-frame' },
        ],
      },
      {
        text: 'Stage 03 — Upper Bound (Theorem A)',
        collapsed: true,
        items: [
          { text: 'elementary divisor', link: '/concepts/elementary-divisor' },
          { text: 'Frobenius cycle', link: '/concepts/frobenius-cycle' },
          { text: 'Hecke operator', link: '/concepts/hecke-operator' },
          { text: 'seesaw duality', link: '/concepts/seesaw-duality' },
          { text: 'theta correspondence', link: '/concepts/theta-correspondence' },
          { text: 'Weyl gauge', link: '/concepts/weyl-gauge' },
        ],
      },
      {
        text: 'Stage 04 — Spanning (Theorem B)',
        collapsed: true,
        items: [
          { text: 'Bessel orbital integral', link: '/concepts/bessel-orbital-integral' },
          { text: 'central idempotent', link: '/concepts/central-idempotent' },
          { text: 'Hilbert–Schmidt norm', link: '/concepts/hilbert-schmidt-norm' },
          { text: 'Kloosterman sieve', link: '/concepts/kloosterman-sieve' },
          { text: 'link lattice', link: '/concepts/link-lattice' },
          { text: 'trace comparison', link: '/concepts/trace-comparison' },
        ],
      },
      {
        text: 'Stage 05 — Determinant (Theorem C, Pt 1)',
        collapsed: true,
        items: [
          { text: 'auxiliary spanning form', link: '/concepts/auxiliary-spanning-form' },
          { text: 'Hecke L-value ratio', link: '/concepts/hecke-l-value-ratio' },
          { text: 'idle direction repayment', link: '/concepts/idle-direction-repayment' },
          { text: 'Rallis inner product formula', link: '/concepts/rallis-inner-product' },
          { text: 'regular twist family', link: '/concepts/regular-twist-family' },
          { text: 'Siegel–Weil exchange', link: '/concepts/siegel-weil-exchange' },
          { text: 'theta square law', link: '/concepts/theta-square-law' },
        ],
      },
      {
        text: 'Stage 06 — One Lift (Theorem C, Pt 2)',
        collapsed: true,
        items: [
          { text: 'carrier form', link: '/concepts/carrier-form' },
          { text: 'character theta lift', link: '/concepts/character-theta-lift' },
          { text: 'divided-lattice gluing', link: '/concepts/divided-lattice-gluing' },
          { text: 'false-lift period', link: '/concepts/false-lift-period' },
          { text: 'lift comparison operator', link: '/concepts/lift-comparison-operator' },
        ],
      },
      {
        text: 'Stage 07 — Congruences & Galois (Theorem C, Pt 3)',
        collapsed: true,
        items: [
          { text: 'anticyclotomic Selmer twisting', link: '/concepts/anticyclotomic-selmer-twisting' },
          { text: 'crystalline dual defect', link: '/concepts/crystalline-dual-defect' },
          { text: 'Galois main summand', link: '/concepts/galois-main-summand' },
          { text: 'Kummer chart cup orthogonality', link: '/concepts/kummer-chart-cup-orthogonality' },
          { text: 'Ribet clearing operator', link: '/concepts/ribet-clearing-operator' },
          { text: 'Taylor–Wiles prime triangle', link: '/concepts/taylor-wiles-prime-triangle' },
        ],
      },
      ],
      '/': [
        {
          text: 'Start',
          items: [
            { text: 'Home', link: '/' },
            { text: 'Concept Index', link: '/concepts/' },
          ],
        },
        {
          text: 'Stages',
          items: [
            { text: 'Stage 00 — Formal Statement', link: '/stages/00_statement/overview' },
            { text: 'Stage 01 — The Theorem & Its Reduction', link: '/stages/01_reduction/overview' },
            { text: 'Stage 02 — Derivatives of Theta Functions', link: '/stages/02_derivatives/overview' },
            { text: 'Stage 03 — Upper Bound (Theorem A)', link: '/stages/03_upper_bound/overview' },
            { text: 'Stage 04 — Spanning (Theorem B)', link: '/stages/04_spanning/overview' },
            { text: 'Stage 05 — Determinant (Theorem C, Pt 1)', link: '/stages/05_determinant/overview' },
            { text: 'Stage 06 — One Lift (Theorem C, Pt 2)', link: '/stages/06_one_lift/overview' },
            { text: 'Stage 07 — Congruences & Galois (Theorem C, Pt 3)', link: '/stages/07_congruences/overview' },
          ],
        },
      ],
    },
    outline: {
      level: [2, 3],
      label: 'On this page',
    },
    docFooter: {
      prev: 'Previous',
      next: 'Next',
    },
    socialLinks: [
      {
        icon: 'github',
        link: 'https://github.com/Foxfire1st/rh-proof-skeleton',
        ariaLabel: 'Riemann Hypothesis Proof Explainer repository on GitHub',
      },
      {
        icon: 'github',
        link: 'https://github.com/leanprover-community/riemann-hypothesis',
        ariaLabel: 'Upstream Lean 4 riemann-hypothesis repository on GitHub',
      },
    ],
  },
})
