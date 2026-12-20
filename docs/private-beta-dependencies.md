# HomeCloudServers · Dipendenze beta privata

## Baseline e risultato

Il 20 dicembre 2026 `npm audit --package-lock-only` ha riprodotto il risultato dell'audit su `93889a424c7cfe6f0309829379e3c0fdcc792448`. I conteggi npm riguardano pacchetti, comprese le segnalazioni derivate dalle transitive.

| Ambito | Critiche | Alte | Moderate | Basse | Totale prima → dopo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lock completo | 2 → 0 | 3 → 0 | 8 → 0 | 0 → 0 | 13 → 0 |
| Lock con `--omit=dev` | 1 → 0 | 2 → 0 | 1 → 0 | 0 → 0 | 4 → 0 |

SHA-256 di `package-lock.json` prima `636afc7c2999c0b34c87c33af0a46b6658b0ede1ff0134ac4ea0c577f89266ba`, dopo `24dd27c8163241c1b997b3d8d7c0723e5cd3e654ae4b267f605567c76d29844e`. Nessun override o aggiornamento forzato. React e React DOM passano da 19.2.0 a 19.2.9 sulla stessa linea. `eslint-config-next` segue Next 16.5.3. ESLint 9.39.5 resta per i peer dichiarati da `eslint-plugin-import`, `eslint-plugin-jsx-a11y` e `eslint-plugin-react`, che durante la prova di ESLint 10 hanno generato conflitti. ESLint 9 è fuori supporto e rimane un rischio di manutenzione circoscritto alla toolchain. [Versioni ESLint](https://eslint.org/version-support/), [release Next 16.5.3](https://github.com/vercel/next.js/releases/tag/v16.5.3).

## Pacchetti segnalati

Le versioni nelle colonne sono risolte dal lock. La prima correzione è indicata quando identificabile dal range npm. Per ogni pacchetto aggiornato, la versione adottata supera l'intero range segnalato. La raggiungibilità è una valutazione documentale sulla configurazione e sul prodotto.

| Pacchetto e catena | Ambito e gravità massima | Prima → adottata | Correzione e impatto nel prodotto |
| --- | --- | --- | --- |
| `next` diretto | Produzione, critica | 16.3.3 → 16.5.3 | Vedi tabella seguente. App Router, prerender e Open Graph sono in uso. |
| `sharp` via Next, opzionale nativa | Produzione, alta | 0.35.4 → 0.35.6 | 0.35.5 corregge l'advisory librsvg. Il sito distribuisce l'ottimizzatore predefinito senza sorgenti remote configurate, SVG abilitati o un flusso di upload. [GHSA-wq5f-xc86-pv6w](https://github.com/advisories/GHSA-wq5f-xc86-pv6w) |
| `source-map-js` via PostCSS | Produzione e build, alta | 1.2.1 → 1.3.0 | 1.2.2. Le mappe sono prodotte dalla toolchain a partire dai sorgenti del sito. Nessun input pubblico verso il parser è emerso. [GHSA-68fv-2mgg-jv7q](https://github.com/advisories/GHSA-68fv-2mgg-jv7q) |
| `semver` via Sharp, Babel, resolver e TypeScript ESLint | Produzione e sviluppo, moderata | 6.3.1 → 6.3.2, 7.8.5 → 7.8.6 | Correzioni rispettive 6.3.2 e 7.8.6. I range provengono da librerie e metadati della toolchain. Nessun range fornito via richiesta. [GHSA-rfgr-cjwv-66j6](https://github.com/advisories/GHSA-rfgr-cjwv-66j6) |
| `cross-spawn` via ESLint | Sviluppo, critica | 7.0.6 → 7.1.2 | Le correzioni Windows sono in 7.1.0 per [GHSA-ghv9-86vm-4v8m](https://github.com/advisories/GHSA-ghv9-86vm-4v8m) (critica) e [GHSA-m6qr-m48x-3xhh](https://github.com/advisories/GHSA-m6qr-m48x-3xhh) (alta), in 7.1.1 per [GHSA-w3gc-668g-rf8f](https://github.com/advisories/GHSA-w3gc-668g-rf8f) (alta). Il percorso riguarda la toolchain su Windows. Runner Linux e server pubblico rimangono fuori da quel percorso. |
| `zod` via `eslint-plugin-react-hooks` | Sviluppo, alta | 4.6.5 → 4.6.7 | 4.6.6. Rischio di esaurimento memoria durante la validazione di collezioni nella toolchain. Nessuna validazione Zod nelle route del sito. [GHSA-mrhx-c7xc-m3w5](https://github.com/advisories/GHSA-mrhx-c7xc-m3w5) |
| `minimatch` via `@typescript-eslint/typescript-estree` | Sviluppo, moderata | 10.2.6 → 11.0.19 | 11.0.1 per [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249). La correzione del secondo advisory richiede una versione successiva a 11.0.7. I glob appartengono alla configurazione locale di lint. Le copie 3.x non rientrano nei range riportati. [GHSA-c859-jr93-m5j4](https://github.com/advisories/GHSA-c859-jr93-m5j4) |
| `typescript-eslint`, `@typescript-eslint/eslint-plugin`, `parser`, `type-utils`, `typescript-estree`, `utils` via `eslint-config-next` | Sviluppo, moderate derivate | 8.70.0 → 8.76.0 per tutti e sei | Il range npm derivato termina a 8.72.2. La famiglia 8.76.0 risolve `minimatch` 11.0.19 e `semver` 7.8.6 mantenendo allineati parser, plugin e utility. |

### Advisory del runtime Next

Per tutte le righe Next è una dipendenza diretta di produzione. La versione installata era 16.3.3 e la versione corretta disponibile e collaudata è 16.5.3. Il range originale di npm determina il limite riportato. Per le voci con limite inclusivo il candidato supera tale limite.

| Advisory | Gravità | Limite vulnerabile | Raggiungibilità e impatto prima della correzione |
| --- | --- | --- | --- |
| [GHSA-vcvr-r3jv-pc5j](https://github.com/advisories/GHSA-vcvr-r3jv-pc5j) | Critica | `<16.3.6` | Open Graph usa `ImageResponse`. Il PNG è prerenderizzato con contenuto costante e senza input utente. Il percorso di generazione esiste, senza ingresso di dati pubblici osservato. |
| [GHSA-3w37-wq28-93x7](https://github.com/advisories/GHSA-3w37-wq28-93x7) | Moderata | `<16.3.8` | Nessun Draft Mode o `use cache` nel sito. |
| [GHSA-4jqv-mc3x-m676](https://github.com/advisories/GHSA-4jqv-mc3x-m676) | Moderata | `<16.3.8` | SSG pubblico usato nelle pagine prodotto. Pertinente per integrità e disponibilità del sito self-hosted. |
| [GHSA-39w2-rjm5-chcv](https://github.com/advisories/GHSA-39w2-rjm5-chcv) | Bassa | `<16.3.8` | Riguarda `next dev`. Il processo pubblico usa `next start`. |
| [GHSA-f87g-xv8r-7p7x](https://github.com/advisories/GHSA-f87g-xv8r-7p7x) | Moderata | `<16.3.8` | Metadata immagine al livello root e route prodotto dinamica. Nessun generatore per parametro o contenuto riservato. |
| [GHSA-mcj8-r9mp-w47p](https://github.com/advisories/GHSA-mcj8-r9mp-w47p) | Moderata | `<16.3.8` | Lo SSG pubblico è nel perimetro del framework. Impatto potenziale sulla correttezza o disponibilità delle risposte. |
| [GHSA-cjq9-62q9-8jv4](https://github.com/advisories/GHSA-cjq9-62q9-8jv4) | Alta | `<16.3.8` | Ottimizzatore integrato nel server pur senza consumer `next/image`. Nessuna origine remota configurata. Aggiornamento pertinente alla superficie HTTP del framework. |
| [GHSA-2464-fhr4-w9xw](https://github.com/advisories/GHSA-2464-fhr4-w9xw) | Critica | `<=16.4.0` | Ottimizzatore distribuito. `dangerouslyAllowSVG` non abilitato e nessun caricamento di asset da parte degli utenti. |
| [GHSA-p3m5-59mp-jv5r](https://github.com/advisories/GHSA-p3m5-59mp-jv5r) | Alta | `<=16.4.0` | App Router attivo, nessuna Server Action definita dal prodotto. |
| [GHSA-h694-7cp9-m8p3](https://github.com/advisories/GHSA-h694-7cp9-m8p3) | Moderata | `<16.3.8` | Nessuna funzione `use cache` nidificata. |
| [GHSA-673q-mjm6-r5xr](https://github.com/advisories/GHSA-673q-mjm6-r5xr) | Critica | `<=16.4.0` | Nessuna funzione `use cache` che ritorni typed array. |
| [GHSA-mfr8-8qww-v76h](https://github.com/advisories/GHSA-mfr8-8qww-v76h) | Moderata | `<=16.4.4` | Nessun uso di `unstable_cache` o `use cache`. |
| [GHSA-vc7v-qv4w-wrv8](https://github.com/advisories/GHSA-vc7v-qv4w-wrv8) | Moderata | `<=16.4.4` | Nessun `use cache` nidificato. |
| [GHSA-7qx7-33qx-rqx2](https://github.com/advisories/GHSA-7qx7-33qx-rqx2) | Moderata | `<=16.4.4` | L'ottimizzatore HTTP è incluso. Nessun contenuto SVG caricato dagli utenti o origini remote abilitate. |
| [GHSA-f3mh-rxg3-f5g2](https://github.com/advisories/GHSA-f3mh-rxg3-f5g2) | Moderata | `<=16.4.4` | Nessuna route Edge o cookie di sessione applicativo. |
| [GHSA-pc58-hwjq-p385](https://github.com/advisories/GHSA-pc58-hwjq-p385) | Moderata | `<=16.4.4` | Nessuna route inoltra risposte upstream. |
| [GHSA-rhh4-g77r-r9qj](https://github.com/advisories/GHSA-rhh4-g77r-r9qj) | Moderata | `<=16.4.4` | Nessun `use cache` con argomenti binari. |

## Riproduzione e distinta distribuita

Partire da un checkout pulito dello SHA testato dalla [PR #2](https://github.com/selcebaffuta/HomeCloudServers/pull/2). Il sito usa Node 24.24.0, npm 11.21.3, lock npm v3 con integrità e dipendenze native opzionali per piattaforma. Impostare `NEXT_PUBLIC_SITE_URL=https://www.homecloud.test` e `NEXT_TELEMETRY_DISABLED=1` per riprodurre la CI.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm audit --package-lock-only --audit-level=high --json
npm audit --package-lock-only --omit=dev --audit-level=high --json
npm sbom --omit=dev --sbom-format=cyclonedx
npm run lint && npm run typecheck && npm test && npm run build && npm run test:smoke
```

L'artefatto CI `website-supply-chain` include CycloneDX delle dipendenze presenti nell'albero Linux, entrambi gli audit e il digest del lock. Include Next, React, React DOM, SWC Linux, Sharp, libvips e transitive runtime. I binari e pacchetti opzionali possono differire su host di altra piattaforma. Il lock e il pin del runtime riproducono l'installazione e la build verificata. Non è stato misurato l'output byte per byte.

L'origine distribuisce il codice Python del repository e la configurazione Nginx. Il publisher usa la libreria standard e `/usr/bin/openssl`. L'installer Debian copia i sorgenti direttamente, quindi il backend di build opzionale `setuptools>=68` nel `pyproject.toml` resta fuori dall'installazione. Debian 12/13 forniscono tramite i repository firmati `nginx`, `openssl`, `python3`, librerie di sistema e unità `systemd`. CI stampa le versioni esatte installate. Le immagini slim e gli aggiornamenti APT seguono le correzioni della distribuzione, quindi la riproducibilità delle versioni Debian richiede il registro dei pacchetti della specifica esecuzione. `npm audit` copre il sito. L'inventario Debian copre separatamente Nginx, OpenSSL, Python, CA e librerie di sistema.

## Runtime dell'origine

Al 20 dicembre, i pacchetti Nginx Debian testati per compatibilità erano `1.22.1-9+deb12u12` su Bookworm e `1.26.3-3+deb13u12` su Trixie. Entrambi sono ancora segnalati per `CVE-2026-141128`. Il percorso TLS 1.3 è attivo nell'origine e il guasto riguarda la disponibilità dei worker. Per l'esposizione beta usare un pacchetto con la correzione. La matrice separata verifica `1.30.9-1~bookworm` e `1.30.9-1~trixie`, da APT firmato con le chiavi ufficiali fissate e ristrette a quel repository nel container CI. L'installer continua a usare le dipendenze predisposte dall'operatore. [Debian CVE-2026-141128](https://security-tracker.debian.org/tracker/CVE-2026-141128), [advisory Nginx](https://nginx.org/en/security_advisories.html), [pacchetti Nginx](https://nginx.org/en/linux_packages.html).

Gli altri cinque advisory Nginx aperti su Debian stock in quella verifica sono `CVE-2026-141138`, `CVE-2026-141135`, `CVE-2026-141133`, `CVE-2026-141132` e `CVE-2026-137663`. Il virtual host ha root letterale, file statici e TLS su TCP. I percorsi coinvolti richiedono MP4, HTTP/3 con OCSP, root dinamiche esposte, backend FastCGI/uWSGI/SCGI con header specifici, o subrequest. Il pacchetto stabile 1.30.9 include le correzioni per tutti e sei. [Tracker Debian Nginx](https://security-tracker.debian.org/tracker/source-package/nginx), [release Nginx 1.30.9](https://github.com/nginx/nginx/releases/tag/release-1.30.9).

Debian fornisce OpenSSL `3.0.22-1~deb12u2` e `3.5.10-1~deb13u1` nei job osservati. Le voci aperte del tracker riguardano soprattutto percorsi di API che l'origine non usa, tra cui DTLS, CMS su EC e DANE. Il publisher usa OpenSSL per verificare firme sul contenuto delimitato. Gli advisory CPython su decompressione, server TLS, parsing HTTP e cookie riguardano soprattutto componenti assenti dal processo publisher, che non serve richieste né estrae bundle. Le directory di lavoro e gli input pubblicati seguono ownership e permessi restrittivi. I tracker rimangono il riferimento per i pacchetti di sistema e per un eventuale cambiamento del perimetro del server. I test su container non qualificano il sistema Debian effettivamente scelto per l'esposizione. [Tracker Debian OpenSSL](https://security-tracker.debian.org/tracker/source-package/openssl), [CPython 3.11](https://security-tracker.debian.org/tracker/source-package/python3.11), [CPython 3.13](https://security-tracker.debian.org/tracker/source-package/python3.13).
