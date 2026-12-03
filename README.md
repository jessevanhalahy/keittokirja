# Keittokirja

## Sovelluksen toiminnot

- Käyttäjä pystyy luomaan tunnuksen ja kirjautumaan sisään sovellukseen.
- Käyttäjä pystyy lisäämään, muokkaamaan ja poistamaan reseptejä.
- Käyttäjä näkee sovellukseen lisätyt reseptit.
- Käyttäjä pystyy etsimään reseptejä hakusanalla reseptin nimestä tai aineksista.
- Sovelluksessa on käyttäjäsivut, jotka näyttävät käyttäjän reseptit sekä tilastoja resepteistä ja arvioista.
- Käyttäjä pystyy valitsemaan reseptille luokittelut (ateria, ruokalaji ja valmistusaika).
- Käyttäjä pystyy selaamaan saman luokan reseptejä hakusivulla tai reseptin luokkaa klikkaamalla.
- Käyttäjä pystyy antamaan toisen käyttäjän reseptille arvion (arvosana ja kommentti). Reseptin sivulla näkyvät arviot ja niiden keskiarvo.
- Käyttäjä voi antaa samalle reseptille yhden arvion ja poistaa oman arvionsa.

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

Luo tietokannan taulut ja lisää alkutiedot:

```
$ sqlite3 database.db < schema.sql
$ sqlite3 database.db < init.sql
```

Käynnistä sovellus:

```
$ flask run
```

Sovellus avautuu selaimessa osoitteessa http://127.0.0.1:5000.
