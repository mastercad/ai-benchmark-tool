Kriterium	Gewicht	Beschreibung
✅ Prompt verstanden	2	Hat das Modell die Aufgabe korrekt interpretiert?
🧱 Struktur + Qualität	2	Ist der generierte PHP/Symfony-Code solide und lesbar?
📝 Vollständigkeit	2	Wurden alle geforderten Schritte gemacht (Dateien, Methoden etc.)?
🔧 Linter bestanden	2	Besteht der PHP-Code den php -l Check?
⏱ Antwortzeit	2	Antwort kam schnell genug (<15s ideal, linearer Abzug danach)

Testzeit: 2025-07-25

| Modell              | ∅ Score | Ø Zeit | Prompts bestanden | Linter-Fails | Hinweis                        |
|---------------------|---------|--------|-------------------|--------------|-------------------------------|
| codellama:34b       | 8.3     | 12.4s  | 3/3               | 0            | Solide, leicht langsam        |
| deepseek-coder:6.7b | 6.5     | 7.8s   | 2/3               | 1            | Fehler bei Service-Generierung |
| phi-3:mini          | 4.1     | 5.1s   | 1/3               | 2            | Kein Frameworkwissen erkannt   |
