# noxt-avatars

Gemeinsame Avatare für die noxt!-Apps: die [Kickerliga](https://github.com/S73FF3N/kicker) und die Buzzinga-Quizliga in [buzzinga-website](https://github.com/S73FF3N/buzzinga-website). Django-App `avatars`.

## Prinzip: ein Gesicht, zwei Outfits, ein Kleiderschrank

- **Aussehen** (`AvatarProfile`): Frisur, Haar-, Haut- und Augenfarbe, Statur, Kopfbedeckung, Brille, Gesicht und Tier-Avatar. Einmal pro Person, in allen Apps gleich. Wer es in einer App ändert, ändert es überall.
- **Outfit** (`AvatarStyle`, je `context`): Oberteil, Hose, Schuhe, Accessoires, Begleiter und Trikotnummer. Jede App hat ihr eigenes. Die Kickerliga speichert ihr Outfit weiterhin am Spieler; sie nutzt von hier nur das Aussehen und den Kleiderschrank.
- **Kleiderschrank** (`WardrobeItem`): alle Teile, die jemand besitzt (`"top:hoodie"`), egal in welchem Shop gekauft. Welche Teile ein Shop verkauft und zu welchem Preis, entscheidet die jeweilige App. Gekaufte Teile lassen sich in jeder App anziehen.
- Das jeweils erste Teil jedes Slots (noxt!-Shirt, neongrüne Shorts, barfuß, nichts in der Hand …) und die Halskette sind gratis (`services.allowed`).

## Aufbau

```
avatars/
  drawing.py      Optionen, clean(), render() – das SVG (aus der Kickerliga übernommen)
  body.py         Figur, Kleidung
  accessories.py  Accessoires und Begleiter
  animals.py      Tier-Avatare
  services.py     Aussehen, Outfit je App, Kleiderschrank, portraits() für Listen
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
Danach `python manage.py migrate avatars`. Die Migrationen der Kickerliga und der Quizliga, die Avatare übernehmen, hängen von `avatars` ab.

## Tests

```bash
pip install "Django>=5.2,<6"
python runtests.py
```
