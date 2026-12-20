# Handoff HomeCloudSetup · Contratto aggiornamenti v1

Verificato contro HomeCloudSetup `7b099fa0e459a7528e8a735a32642edec37b4c95`, in sola lettura. Riferimenti `update_agent.py`, `update_trust.py`, `update_bundle.py`, `homecloud_update.py`. Il candidato integra la [PR #1](https://github.com/selcebaffuta/HomeCloudServers/pull/1) nella [PR #2](https://github.com/selcebaffuta/HomeCloudServers/pull/2). Gli schemi pubblici restano alla versione `1`.

## Formati e controlli

| Oggetto | Percorso e contratto |
| --- | --- |
| Piano | `GET /v1/{canale}/debian-{12,13}-arm64.json` con `schema`, `product=homecloud`, `sequence`, `published_at`, `expires_at`, `platform`, `homecloud`, `linux`. `platform` include `os_id`, `os_version` e `architecture`. `homecloud` include `commit`, `release_sequence`, `bundle_url`, `bundle_sha256`, `bundle_size`. `linux` include `requires_homecloud_commit`, `packages` e `reboot_required`. I pacchetti sono univoci, ordinati e limitati a 64, con `name`, `version`, `reason=runtime\|security`. |
| Trust | `GET /v1/{canale}/trust.json`. `schema`, `product=homecloud-trust`, `sequence`, `published_at`, `expires_at`, `root_key_id`, `release_keys`. Le chiavi sono identificate dallo SHA-256 dei byte PEM, con algoritmo `rsa-sha256` e stato `active` o `revoked`. Lista ordinata, da 1 a 8 chiavi, almeno una attiva e revoche persistenti. Setup richiede una root preinstallata per usare trust. |
| Firma | `GET` sul rispettivo URL con suffisso `.sig`, firma binaria detached sui byte esatti del JSON. Il publisher verifica RSA PKCS#1 v1.5 con SHA-256 tramite OpenSSL. Setup verifica con `openssl dgst -sha256 -verify` usando la release key configurata o attivata da trust. Trust usa una root distinta dalle release key. |
| Bundle | `GET /releases/{sha256}.tar.gz`. URL canonico HTTPS 443 sullo stesso origin per il publisher, host autorizzato per Setup. SHA-256 e `bundle_size` sui byte compressi, massimo 1 GiB. Il limite di piano è 256 KiB e quello di firma è 64 KiB. Setup verifica anche l'archivio estratto e `update-manifest.json`/`.sig`, con `schema`, `algorithm`, `key_id`, `files`. Firma interna e piano devono poter essere verificati con la stessa release key selezionata dal client. Il publisher tratta il bundle come un blob e non qualifica i file estratti. |

Piano con validità massima di 31 giorni, trust di 366 giorni. Gli orari sono UTC con tolleranza fino a 10 minuti nel futuro per `published_at`. La scadenza è esclusiva. Il target della pubblicazione è la tupla Debian/12 o 13/arm64. Il modello di Raspberry Pi e il profilo di prodotto non sono firmati come campi del piano. Setup confronta la tupla con quella locale prima di registrare la sequence e qualifica separatamente il payload e la policy runtime. Pi4/Pi5, formato e spazio disponibile dell'unità devono essere verificati nella qualifica del bundle sul dispositivo.

## Sequenze, pubblicazione ed errori

- `sequence` del piano è un intero positivo fino a `2^63-1`. Il publisher richiede un valore strettamente crescente per canale e piattaforma quando i byte cambiano. Un ritentativo accetta lo stesso contenuto già verificato. Setup registra il massimo piano autenticato e il suo digest, anche se il download o l'attivazione falliscono. Un valore inferiore, o lo stesso valore con digest diverso, viene rifiutato.
- `release_sequence` rappresenta la versione del runtime. Un nuovo commit deve farla crescere rispetto al canale corrente e rispetto al runtime installato. Lo stesso commit mantiene la stessa `release_sequence`. Setup controlla la policy installata prima e dopo l'attivazione, poi applica soltanto le versioni APT esplicite già consentite.
- `sequence` di trust ha un contatore separato. Publisher e Setup verificano firma, monotonia e revoche irreversibili. Le vecchie release key **pubbliche** vanno conservate nel publisher per autenticare lo storico. Nella verifica corrente Setup usa solo la keyring attiva quando il trust è configurato.
- Pubblicare prima su `staging`, collaudare poi promuovere gli stessi byte. Il CLI richiede `--expected-plan-sha256`; il publisher confronta il digest sotto lock e ricontrolla firma, scadenza, piattaforma, hash, dimensione e monotonia. Stable conserva il proprio floor. Coordinare le sequenze tra i due canali perché lo stato di Setup non ha un watermark separato per canale.
- Il publisher rende durevoli bundle, storico e audit di promozione prima dello switch. Prepara e sincronizza i due nuovi file prima di esporli. Un `ENOSPC` durante questa preparazione lascia la coppia precedente intatta. I rename restano due operazioni singolarmente atomiche, con sync della directory. Due GET concorrenti o un'interruzione tra rename possono osservare una coppia mista. Firma mancante, coppia incoerente, hash errato e size errata falliscono prima dell'attivazione. Setup non ritenta immediatamente nello stesso ciclo. Il controllo successivo può riprovare con gli stessi byte ancora validi. Vedere il [runbook di recupero](disaster-recovery.md) se la coppia è persa, scaduta o staging è già avanzato.
- `homecloud_update.py` prepara payload e catalogo, esegue il passaggio e controlla la salute. Nelle fixture il fallimento di health check o dello switch catalogo ripristina i riferimenti precedenti. Su perdita di alimentazione le operazioni tra payload, catalogo, servizi e stato restano distinte. Le migrazioni applicative e l'effetto sul dispositivo sono da qualificare.

## Incompatibilità e gate per Setup

- Raspberry Pi OS 12 mantiene `raspbian-12` nel client e non ha un endpoint v1 corrispondente. Il client legge `ID` e `VERSION_ID` da `/etc/os-release`. Un host Pi OS 13 è compatibile con il percorso Debian 13 se presenta `debian/13` e `arm64`. Tenere disabilitato il flusso per `raspbian-12` finché i due repository non concordano un target canonico.
- Staging/stable sono nel percorso e nella configurazione operativa, fuori del JSON firmato. Un dispositivo senza watermark può ancora accettare un piano precedente, firmato e non scaduto, se passa i controlli locali. La protezione dipende dal floor persistente e dalla `release_sequence` già installata. Una versione futura dovrà definire canale e bootstrap autenticati se richiesti.
- Il passaggio dagli agenti legacy con singola chiave ad agenti con trust root richiede una migrazione autenticata prima di una revoca. Il bundle HomeCloud non sostituisce il codice privilegiato Setup. Il publisher espone piani APT, non un mirror di pacchetti.
- **UPD-01** supera le verifiche di origine in CI e il contratto v1 in laboratorio software. Restano aperti E2E su appliance, prove di perdita di alimentazione e migrazione delle policy. Liveness `/healthz` controlla solo la disponibilità del file statico. Installer con systemd, rinnovo certificato e ripristino operativo necessitano un collaudo Debian separato.

## Prova ripetibile

Da HomeCloudServers con il checkout Setup allo SHA sopra e Python 3.11 o successivo:

```sh
HOMECLOUD_SETUP_CONTRACT=1 PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=services/update-origin/src:../HomeCloudSetup \
  python3 -m unittest discover -s services/update-origin/tests -p test_setup_contract.py -v
```

Il test usa trust e release key effimere, verifica piani realmente promossi per Debian 12/13 con i verificatori Setup e controlla hash, dimensione e rigetto della firma errata. Il downloader usa una risposta sintetica. TLS, cache e richieste concorrenti si verificano separatamente nei test Nginx con collegamenti HTTPS reali in loopback. I 34 casi delle quattro suite Setup sono stati eseguiti in sola lettura con Python 3.13.18 e fixture temporanee. La CI GitHub del candidato non richiede accesso al repository privato HomeCloudSetup.
