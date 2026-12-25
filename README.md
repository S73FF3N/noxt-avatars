# noxt-avatars

Gemeinsame Avatare für die noxt!-Apps: die [Kickerliga](https://github.com/S73FF3N/kicker) und die Buzzinga-Quizliga in [buzzinga-website](https://github.com/S73FF3N/buzzinga-website). Django-App `avatars`.

## Prinzip: gemeinsames oder eigenes Aussehen, Outfit je App, ein Kleiderschrank

- **Aussehen** (Frisur, Haar-, Haut- und Augenfarbe, Statur, Kopfbedeckung, Brille, Gesicht, Tier-Avatar): standardmäßig gemeinsam (`AvatarProfile`). Wer es in einer App ändert, ändert es in jeder App, die es teilt.
- **Eigenes Aussehen je App** (`AvatarStyle.look`): Eine App kann ein eigenes Aussehen bekommen (`save_look(user, config, context, shared=False)`). Dann wirkt das gemeinsame dort nicht mehr, und man kann in der Kickerliga und im Quiz völlig verschieden aussehen. Mit `shared=True` teilt die App wieder das gemeinsame Aussehen. `shares_look(user, context)` sagt, welcher Fall gilt.
- **Outfit** (`AvatarStyle.outfit`, je `context`): Oberteil, Hose, Schuhe, Accessoires, Begleiter und Trikotnummer. Jede App hat ihr eigenes. Die Kickerliga speichert ihr Outfit weiterhin am Spieler.
- **Avatar entfernen** gilt nur in der App, in der man es tut (`clear_look(user, context)`); ohne `context` wird das gemeinsame Aussehen gelöscht.
- **Kleiderschrank** (`WardrobeItem`): alle Teile, die jemand besitzt (`"top:hoodie"`), egal in welchem Shop gekauft. Welche Teile ein Shop verkauft und zu welchem Preis, entscheidet die jeweilige App. Gekaufte Teile lassen sich in jeder App anziehen.
- Das jeweils erste Teil jedes Slots (noxt!-Shirt, neongrüne Shorts, barfuß, nichts in der Hand …) und die Halskette sind gratis (`services.allowed`).

Kontexte: `"kicker"` (Kickerliga), `"buzzinga"` (Quizliga).

## Aufbau

```
avatars/
  drawing.py      Optionen, clean(), render() – das SVG (aus der Kickerliga übernommen)
  body.py         Figur, Kleidung
  accessories.py  Accessoires und Begleiter
  animals.py      Tier-Avatare
  services.py     Aussehen (gemeinsam oder je App), Outfit je App, Kleiderschrank, portraits() für Listen
  models.py       AvatarProfile, AvatarStyle, WardrobeItem
```

Neue Teile werden in `drawing.OPTIONS` eingetragen und in `body.py` bzw. `accessories.py` gezeichnet. Verkauft werden sie im Shop der jeweiligen App.

## Einbau

Als Paket (z. B. für Tests und CI):
```bash
pip install "noxt-avatars @ git+https://github.com/S73FF3N/noxt-avatars"
```

Oder auf dem Server wie die Kickerliga geklont (PythonAnywhere):
```bash
cd ~/buzzinga-website
git clone https://github.com/S73FF3N/noxt-avatars.git avatars-app
```
In `buzzinga_website/settings.py`:
```python
sys.path.append(str(BASE_DIR / "avatars-app"))
INSTALLED_APPS += ["avatars"]
```
Danach `python manage.py migrate avatars` (ab 1.4.0 auch die Migration `0002_own_look`). Die Migrationen der Kickerliga und der Quizliga, die Avatare übernehmen, hängen von `avatars` ab.

## Tests

```bash
pip install "Django>=5.2,<6"
python runtests.py
```


## Standard-Shirt der Organisation

`drawing.with_brand(config, org)` setzt `brand_color` und `brand_text` aus `org.primary_color` und `org.short_name`
(noxt-orgs). Das Standard-Shirt (`noxt_shirt`) trägt dann die Farbe der Organisation und ihren Kurznamen statt des
neongrünen noxt!-Shirts. Die Werte werden nur beim Zeichnen ergänzt, nie gespeichert; `clean` lässt nur eine
Farbe `#rrggbb` und höchstens 12 einfache Zeichen durch.
