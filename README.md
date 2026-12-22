# Plutonium

Virenscanner für Android. Er vergleicht Apps und Dateien auf dem Gerät mit den Signaturen mehrerer öffentlicher Quellen.

Entwickelt von Luca Mayer. Dies ist eine geänderte Fassung von [Hypatia](https://github.com/MaintainTeam/Hypatia)
(Commit c0f9897, nach Version 3.18).

Geändert im Dezember 2026:
- neues Dashboard mit Protokollfenster
- alle Signaturquellen werden gleichzeitig genutzt und einzeln geprüft
- Trefferverwaltung und Quarantäne mit Wiederherstellen
- neues App-Symbol, Anpassung an Android 16
- automatischer Schutz mit wählbarer Häufigkeit und Uhrzeit (täglich, alle 12 Stunden, wöchentlich oder sofort)
- Protokoll als Leiste, die man nach oben wischt

## Bauen
`./gradlew :app:testDebugUnitTest :app:assembleDebug`

Für die Store-Version `publisher.properties` ausfüllen, dann `./gradlew :app:bundleRelease`.

## Lizenz
GNU Affero General Public License, Version 3 oder später, siehe [LICENSE](LICENSE).

Copyright 2017–2024 Divested Computing Group, Copyleft 2025 MaintainTeam Organization.
Die ursprünglichen Beschreibungen liegen in `hypatia-readme`.
