# Keittokirja

## Sovelluksen toiminnot

- Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen.
- Käyttäjä pystyy lisäämään, muokkaamaan ja poistamaan reseptejä.
- Käyttäjä näkee sovellukseen lisätyt reseptit.
- Käyttäjä pystyy etsimään reseptejä hakusanalla.
- Sovelluksessa on käyttäjäsivut, jotka näyttävät tilastoja ja käyttäjän lisäämät reseptit.
- Käyttäjä pystyy valitsemaan reseptille yhden tai useamman luokittelun (ruokalaji ja valmistusaika).
- Käyttäjä pystyy selaamaan saman luokan reseptejä klikkaamalla reseptin luokkaa.
- Käyttäjä pystyy antamaan reseptille arvion (arvosana ja kommentti). Reseptin sivulla näkyy annetut arviot ja arvioiden keskiarvo.

## Sovelluksen nykyinen tilanne

- Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään.
- Käyttäjä pystyy lisäämään, muokkaamaan ja poistamaan reseptejä.
- Käyttäjä näkee lisätyt reseptit ja pystyy etsimään niitä hakusanalla.
- Sovelluksessa on käyttäjäsivut, jotka näyttävät käyttäjän reseptit sekä tilastoja resepteistä ja arvioista.
- Käyttäjä pystyy valitsemaan reseptille ruokalajin ja valmistusajan.
- Käyttäjä pystyy selaamaan saman luokan reseptejä klikkaamalla reseptin luokkaa.
- Käyttäjä pystyy antamaan toisen käyttäjän reseptille arvion (arvosana ja kommentti). Reseptin sivulla näkyvät arviot ja niiden keskiarvo.

## Sovelluksen asennus

Luo virtuaaliympäristö ja ota se käyttöön:

```
$ python3 -m venv venv
$ source venv/bin/activate
```

Asenna `flask`-kirjasto:

```
$ pip install flask
```

Luo tietokannan taulut:

```
$ sqlite3 database.db < schema.sql
$ sqlite3 database.db < init.sql
```

Käynnistä sovellus:

```
$ flask run
```
Sovellus avautuu selaimessa osoitteessa http://127.0.0.1:5000