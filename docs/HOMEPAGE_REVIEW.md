# KAORI Website Home Page — Visual Review Contract

## Authority

- OXY7O/KAORI/docs/product/README.md
- OXY7O/KAORI/docs/design/KAORI_DESIGN_SYSTEM.md
- OXY7O/KAORI/docs/design/components/DARK_MODE.md
- Approved Option 3 editorial infrastructure storytelling concept (light + dark).

## Page scope

Single public informational Home Page at `https://kaori.cloud` only. It is not a live source of operational truth and does not require KAORI authentication. All **Open Application** CTAs navigate to the separate KAORI application at `https://app.kaori.cloud` (authority `OXY7O/KAORI#2210`), rather than back to the landing page.

## Structure

1. Public navigation with theme toggle
2. Hero — Meet KAORI. Operate with Clarity. (official KAORI acronym)
3. Evidence-first / provider-authoritative operating principles
4. Platform capability domains
5. Domain-filterable integration ecosystem examples (illustrative, scalable)
6. External authority → KAORI normalized context, workflows, evidence and governance → operational clarity
7. Clearly-marked conceptual product experience
8. Curiosity-led CTA and project-first community footer (updated by #338)

## Safety / accuracy

- Never present a mocked number as a KAORI performance metric or integration coverage claim.
- Example vendor technology names are not a per-provider readiness guarantee.
- UI concept and hero illustration must be labeled as such.
- Never embed real environment IPs, credentials, audit records, cluster identities, company data or sensitive screenshots.
- Product descriptions are inherited from the KAORI product authority. Not open source.

## Visual acceptance pending

**Historical foundational checklist (#3):** These were the original homepage
visual acceptance obligations, not a current release status dashboard. The
maintainer subsequently accepted signed `v0.1.4-rc.1` on public
`https://kaori.cloud` with version/digest-bound
[Human UAT evidence](https://github.com/OXY7O/kaori-website/issues/288#issuecomment-7079043214).
Future RCs and changed experiences still require their own acceptance.

- Desktop >=1280 light/dark
- Tablet 768–1024 light/dark
- Mobile 375–430 light/dark
- Keyboard navigation, theme toggle persistence, WCAG text contrast, focus visible, reduced-motion preference
- No horizontal overflow or clipping, browser runtime and screenshot review
- Public website canonical/OG URL points to `https://kaori.cloud`; Open Application links point to `https://app.kaori.cloud` and do not self-link
- Verify CTA destinations after application hostname and apex DNS/TLS publication; no broken destination links
- Human acceptance after staging integration

Developer source/build checks are distinct from release verification. At the
original homepage #3 checkpoint, foundational prerequisite #2 had entered
staging while that release's browser verification and human acceptance were
still pending. Do not read this historical statement as cancelling the later
release-specific v0.1.4-rc.1 Human Acceptance recorded under #288.

## Approved brand alignment implementation — issue #27

The maintainer approved full-section website mockups and required parity with the existing KAORI Application iconography and login visual language. This work retains the approved **editorial public website**: neutral-first surfaces with genuine light/dark parity, four capability domains, illustrative integration examples, capability-first architecture and explicitly conceptual product preview.

- Official logo: `public/branding/kaori-logo.svg` matches the application's canonical `app/static/images/kaori-logo.svg`.
- Historical operations-fabric artwork (retired from the Website under #136): the former `public/branding/kaori-operations-fabric.svg` was copied **unchanged** from the KAORI Application's `app/static/images/kaori-login-operations-fabric.svg`. The Website copy is no longer used and is removed; the Application remains its own source of truth.
- Iconography: semantic Lucide-style paths via `src/components/Icon.astro` with the same stroke vocabulary as the KAORI Application, never invented provider logo glyphs.
- Capability/technology cards and diagrams are editorial explanations, **not live operational widgets**. Never fabricate inventory counts, SLIs, security posture or integration status.
- All public application links target `https://app.kaori.cloud`; private application repository links are withheld from the public footer. Both light and dark modes retain the Violet/Inter family identity.

**Release checks still required:** 1366/1440 desktop, 768/1024 tablet, 375/390/430 mobile, keyboard navigation/focus and 200% zoom, no clipping, explicit concept text, real browser CTA tests, all three domain health checks, distinct signed source SHA/digest and human review. Successful code checks do not by themselves prove Visual QA or final acceptance.

## Homepage RC follow-up: full-page audit remediation — #36

Maintainer screenshot review approved a targeted visual refinement, not a wholesale platform redesign. Authority remains KAORI product direction and Violet design system. All new homepage copy describes **capabilities and architecture**, without claiming a given provider or future capability is GA.

- **Hero:** canonical brand identity, `Meet KAORI. Operate with Clarity.`, and the official acronym **Knowledge, Automation, Operations, Resilience & Intelligence**. Replace the framed login artwork with a cohesive accessible diagram of the four operating pillars. The concept disclaimer remains visible.
- **Light/dark:** root `data-theme` selected by the existing initial mode bootstrap and toggle must visibly drive header, Hero, principle strip, capability section, filtered integration catalog, architecture cards, illustrative workspace, CTA, footer and text. Avoid dark fixed surfaces in light mode; ensure contrast in both modes.
- **Principles:** retain the compact four-column editorial strip, increase readable font sizes and differentiate Source authority from Governed by design icons.
- **Capabilities:** preserve domain-first grouping; smaller decorative orb and improved typography without implying cards are interactive.
- **Integrations:** dynamic examples list separated from provider capability authority, with accessible domain filters, matching results count and scalable progressive disclosure. Do not imply illustrated providers are live/connected; adding additional examples must not require redesign.
- **Architecture:** external systems authoritative; KAORI normalizes, orchestrates, correlates, commits evidence, governs; output is shared context and clarity. Diagram must not describe KAORI as passive middleware.
- **Experience:** accessible illustration rather than fake data screenshot; committed evidence, relationships and governed workflows; no invented performance or counts.
- **CTA:** curiosity-led `Discover how KAORI works.` paired with clear link to authorized app and architecture.
- **Footer (historical):** the original acceptance specified personal owner/contact attribution. That presentation is superseded by #338; keep the existing OXY7 ORBITAL project attribution and use official project channels.

**Mandatory real-browser gate before human acceptance:** check loaded CSS and initial theme/persistence (light/dark) across all sections, 1366/1440 desktop, 768/1024 tablet, 375/390/430 mobile, 200% zoom, no horizontal overflow, accessible category filtering/keyboard/ARIA pressed, reduced-motion and contrast. Browser PASS requires actual evidence beyond Astro build or HTTPS readiness. A successful signed RC/host deploy allows review but does not close #3 automatically.

## Maintainer-approved focused artwork and ecosystem refinement — #41

Follow-up to the live RC.5 browser review. **This approval concerns the exact picture and copy direction, not a final UAT acceptance or main promotion.**

- The Hero's right-hand visual uses the maintainer-approved generated KAORI Connected Operations Hub illustration rather than the previous CSS-built diagram. The approved image was **cropped only to remove the now-unwanted lower caption**, then resized and compressed as `public/branding/kaori-connected-operations-hub.webp` (800 × 519, 12,444 bytes). Binary Git blob `217f093c6c04c2201a4f01a26e8e6bb7edce68a8`, SHA-256 `5efdb04159f06d4572b5181c774e67bf9b8420f405512a105d1ee951c032846a`. No new drawing was generated. Non-decorative alt text names KAORI, Visibility, Control, Intelligence, and Assurance.
- The standalone visible `Concept illustration · Not a live infrastructure view` caption is intentionally removed. Do not claim the diagram represents live infrastructure activity elsewhere in text.
- Replace the detached `Capability-first · Provider-second` token with a branded Violet statement, `Capabilities lead. Tools connect.`, explaining source authority without naming providers as necessarily GA-integrated.
- Hide `X of Y examples` marketing counters while keeping semantic `aria-live` announcements for category filtering; retain accessible filters and progressive disclosure.
- Introduce a concise Violet-dot ecosystem statement instead of the technical, apologetic availability disclaimer. The public copy must not imply all provider examples are connected or GA-supported; integration readiness remains governed in KAORI.
- Historical #41 removed the redundant personal contact CTA. #338 supersedes the remaining personal contact presentation; it must not be restored in new builds.

Before acceptance: confirm the artwork actually loads from the **signed deployed digest** in Firefox/Chromium and light/dark, with no caption leakage or stretching; category/filter behavior, readable Violet panel, the then-current footer navigation on mobile/desktop, and the existing app/edge readiness. Static build and HTTPS health do not prove a visual PASS.

## RC.6 post-deployment visual review — six copy and contrast fixes (#46)

Maintainer's six screenshot findings require a **targeted** change, preserving the accepted visual system and approved hero WebP. Do not infer browser Visual QA PASS from a successful code build.

1. **Hero:** supporting text must form two intentional lines on normal desktop widths (1366/1440), retaining explicit committed-evidence and external-authority intent; tablet/mobile should reflow naturally.
2. **Integration outlook:** concise and credible sentence with Violet dot, one line on large desktops, normal wrap on narrower viewports.
3. **Violet statement card:** screenshot confirms **FAIL** in light mode: dark supporting copy blends into violet background. The root cause is the general `.section-heading-row p:not(.eyebrow)` rule outranking `.ecosystem-principle p`; apply an explicit high-contrast text override to the _nested_ panel paragraph, without global `!important` or new theme taxonomy.
4. **Architecture:** two-line desktop copy preserving domain context, governed workflows, committed evidence and external authoritative boundaries.
5. **Product experience:** two desktop lines expressing evidence and governed-workflow concepts without claiming live data; preview still identifies itself as illustrative.
6. **Footer:** two concise rows — official five-term acronym and OXY7 ORBITAL attribution — with measured bold Violet accents, not entire paragraph in Violet.

**Recheck visually after signed deployment:** desktop 1366/1440 light/dark line counts and readability, keyboard/focus and text zoom, tablet 768/1024, mobile 375/390/430, all CTA targets, no overflow. Existing app and automation edge availability and the signed image identity must stay intact. Human acceptance #3 remains required.

## Mobile homepage visual polish — #91 (2026-10-19)

New maintainer screenshots from public `kaori.cloud` showed an orphan acronym separator, Hero copy `evidence.It`, visually clipped mobile capability artwork and narrow descriptions, plus disproportionately spaced mobile sections. This bounded visual remediation preserves the approved Option 3 editorial structure, KAORI Violet tokens, official brand assets, provider-authoritative claims, and the existing conceptual Product Experience; it does not claim live application screenshots.

- Explicitly separate Hero and architecture sentence spans on sub-1100px layouts, following the admitted Product Experience whitespace regression pattern (#53 / PR #89).
- At <=540px present each capability card as a mobile grid: canonical icon/tag and fully contained orbit artwork in the header row, with the title and readable description across full card width below. Do not hide clipping with page-level overflow, modify domain content or add fake status indicators.
- Use a shared wrap-safe acronym presentation for the Hero and footer so individual terms and their separator stay together. Preserve official five-term acronym and approved selective Violet emphasis.
- Keep product CTA naming and destination consistent (`Open Application` → `https://app.kaori.cloud`), improve small-screen typography, spacing and supporting-note readability without introducing a second design system.
- Extend the existing Playwright 12-project viewport/light-dark suite with actual rendered sentence-spacing, acronym-term, application destination and mobile card bounds/font-size checks. These tests complement—not replace—real screenshot, keyboard, screen-reader and 200% zoom acceptance.

**Required admission and release evidence:** source/formatter/Astro/build Developer Check on exact PR SHA; reviewed merge into `kaori/staging`; same-SHA Full Admission, Container and Browser Quality Evidence; inspect six viewport widths in both themes, iOS Safari and zoom manually where available; issue-authorized new immutable signed candidate, scan/SBOM/provenance and guarded public deployment; maintainer Human Acceptance of the deployed visual baseline before `main`. A CI PASS does not prove public runtime promotion or visually accepted layout. Existing #53 sanitized real-product media remains separately gated on approval.

## Focused mobile visual refinement — #100 (2026-10-19)

Maintainer reviewed six screenshots from the signed RC.1 public mobile homepage and approved focused composition improvements (not adoption of mockup images or a homepage redesign). Authority remains the existing KAORI Violet/Inter/neutral-first system, official copy, external-system authority and conceptual Product Experience. This work follows #91 and the CSS-cascade/CLS regression finding #95; it must **not** overwrite the accepted immutable `v0.1.1-rc.1` tag/image.

- **Hero/Footer acronym:** five original KAORI terms in a deliberate 3+2 mobile CSS grid, no leading middle dot on the second row. Use one shared presentation rule for both and keep the desktop wrap pattern unchanged; final mobile CSS source order must override the prior generic `flex: 1` without `!important`.
- **How KAORI Works:** refine scenario card, arrow rhythm and concept disclaimer spacing, without suggesting a live connected workflow.
- **Technology Ecosystem:** tighten mobile title/description and approved Violet context panel while keeping provider-authoritative claims and high-contrast text.
- **Filters/Cards:** change mobile filters from wrap to one scrollable touch- and keyboard-reachable row; preserve accessible `aria-pressed`, category behavior, 44px button targets, six static illustrative examples and responsive cards. The horizontal overflow is limited to its own filter element, never the document.
- **Product Experience:** consistent mobile full-width `Open Application` CTA and existing Lucide lock icon with readable authentication note. The URL stays `https://app.kaori.cloud`; UI illustration remains conceptual.

**Quality contract:** exact-head Draft+Ready Developer Checks; exact merged staging Full Admission, Container Admission, Browser Quality Evidence (including the new mobile geometry regression); 360/390/768/1024/1280/1440 light/dark, plus supplemental 320px and 200% zoom manual QA, Safari/keyboard, no horizontal document overflow, existing LCP <=2500ms and conservative non-input cumulative lab shift <=0.1 (not field Core Web Vitals). Visual and human acceptance are separate.

**Release boundary:** publish a **new** unique signed candidate (proposed `v0.1.1-rc.2` after admission and tag readback), separately authorize Release Deployment, then explicitly reattach the new healthy container to the existing registered `edge-public` site following resolved #98 / prevention #99. Manual deployment's private loopback health is insufficient proof of public HTTPS publication. Preserve `app.kaori.cloud` and `auto.kaori.cloud` and collect actual public screenshots before Human Acceptance, `main` promotion or a stable release. This source change alone does not deploy.

## Desktop Product Experience auth-note alignment — #104 (2026-10-19)

Maintainer's deployed RC.2 desktop screenshot shows a lock icon above the authentication supporting text. The root cause is responsive CSS ownership: `#experience .small-note` used shared flex/inline icon alignment only inside `max-width:540px`, leaving desktop with an ordinary block paragraph. Move existing flex alignment/icon sizing into base `.experience-section .small-note` so desktop/tablet/mobile use one accessible horizontal icon-and-copy pattern without changing approved wording or CTA destination.

Add an actual Playwright geometry contract across all 12 existing viewport/theme projects: the icon and first line begin at the same vertical position, text starts after the lock, and the note stays within its containing box. Existing 96/96 browser admission and CLS/LCP laboratory thresholds remain unchanged; a fresh exact-head Draft/Ready Developer Check and merged-SHA Full Admission/Container/Browser Evidence are still mandatory.

**Release boundary:** public gateway incident #98 and preventive public-edge opt-in #99 are separate authorities. Full Admission #66 passed the workflow change, but the existing deployed `v0.1.1-rc.2` immutable image is unchanged and the maintainer reported 502/503. Reattach the existing RC.2 site using the reviewed operator script before attributing the public outage to the new visual CSS. For a future signed RC, only explicit owner-approved public mode may replace the public website, with shared-edge preflight before replacement and mandatory reattachment / three-domain HTTPS verification afterward. Full TLS/Host/SNI, real browser light/dark QA, rollback and Human Acceptance remain required before main/stable promotion.

## Standalone KAORI Docs destination — issue #117 (2026-11-03)

The website is the public product introduction, `https://docs.kaori.cloud/` is the independently governed Docusaurus documentation site, and `https://app.kaori.cloud` is the separately authenticated application. The site header desktop navigation, mobile disclosure navigation and footer Resources now expose a scoped external Docs destination while keeping **Open Application** the primary CTA.

- Label the Docs link as **in preparation** while standalone Docs #36's v0.3 product coverage, #15's version routes and KAORI #4196's public edge/HTTPS readiness remain unaccepted. A functional Docs root is **not** evidence of accepted product guide publication or a stable Docs `v0.3.0` release.
- Do not link to an internal engineering-docs route, unpublished release notes, hypothetical `/v0.3/` articles, or an Astro `/docs/` path. Website artifact versioning and historical stable releases remain independent of Application/Docs release targets.
- The navigation link opens a separate destination without replacing current user context and uses `noopener noreferrer`; mobile navigation retains the existing `details` disclosure, keyboard/focus and light/dark behavior.
- Browser automation asserts the three Docs link destinations, honest status copy and external-link safety at every existing viewport/theme; it **does not** prove remote HTTPS availability. Before any public exposure, independently verify anonymous `https://docs.kaori.cloud/` GET/TLS, Website and App availability, 360/390/768/1024/1280/1440 light/dark, 200% zoom, keyboard/focus/overflow, signed candidate/deployed SHA and explicit maintainer Human Acceptance.
- This issue changes Website source only. It neither publishes Docs content nor modifies DNS, TLS, shared reverse proxy, container releases or application routing. Source/build PASS is not public browser UAT or authorization for promotion to `main`.

## Maintainer asset provenance and retirement — issue #136 (2026-11-09)

The KAORI maintainer confirmed the origin and current use of the Website's three reviewed assets:

- **Active brand logo:** `public/branding/kaori-logo.svg` was designed by the KAORI team; the logo and KAORI mark remain protected brand identity, not automatically licensed with Website source code.
- **Active Hero illustration:** `public/branding/kaori-connected-operations-hub.webp` originated from KAORI-led exploration with ChatGPT/AI-assisted image generation. Existing #41 review records the approved artwork and its later caption crop, resize, and WebP compression; the production Website references it from `src/components/HeroVisual.astro` and `src/layouts/BaseLayout.astro`.
- **Retired Website artwork:** `public/branding/kaori-operations-fabric.svg` was designed by the KAORI team and previously copied from the Application. It is no longer used by the current Website frontend and is removed **from the Website repository only**. This historical note is retained for audit traceability, and no Application assets are changed.

This is a **maintainer-reported creation/provenance record**, not independent proof of exclusive copyright or a legal clearance of AI generation inputs, service terms, third-party rights, or trademark grants. The proposed Apache-2.0 scope is for **rights-cleared Website source code only**; branding, imagery, and third-party assets require their own explicit scope and attribution. Upstream [KAORI rights audit #4212](https://github.com/OXY7O/KAORI/issues/4212) remains **NO-GO** for relicensing and general external contribution launch until its historical exposure review and per-repository human authorization are completed. No `LICENSE`, `NOTICE`, deployment, release, or production rights are changed by this asset-retirement step.

## Project-first community footer — #338

The maintainer approved replacing personal owner/contact presentation with the **Community** column on 2026-12-04. Keep the existing Violet layout, OXY7 ORBITAL attribution, analytics privacy controls, copyright and verified deployed release label. Route general conversation to the central KAORI Discussions, Website feedback to the Website issue tracker, security findings to the existing private advisory route, and contribution/governance to the approved repository policies. Contributor activity is attributed by GitHub, not by an invented maintainer roster. The controlled external contribution boundary under KAORI #4212/#4217 remains unchanged. Application and Docs alignment is deferred; no implementation in either repository is authorized by this Website issue.

Verify the new navigation and absence of personal contact markup through the existing browser regression, both themes and all canonical viewport widths. Human acceptance of a signed deployed candidate remains mandatory.
