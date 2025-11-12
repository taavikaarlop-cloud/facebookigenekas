# Facebook Postituste Generaator

Automaatne tööriist Facebook postituste piltide genereerimiseks veebilehe URL-idest. Genereerib optimeeritud 1200x630px pildid, mis kasutavad jaegel.ee kodulehe tumeda teema disaini.

**Veebirakendus + käsurea tööriist**

## Funktsioonid

- **Veebirakendus**: Kasuta brauseris localhost:5000 aadressil
- **Galerii**: Vaata kõiki varem genereeritud postitusi
- **Automaatne sisu ekstraktimine**: Ekstraktib veebilehelt pealkirja, kirjelduse, pildi ja kuupäeva
- **Professionaalne disain**: Kasutab jaegel.ee tumeda teema värvipaletti (#121212 taust, #F68D40 oranž aktsent)
- **Optimeeritud Facebook'i jaoks**: 1200x630px suurus, ideaalne OG:image standardile
- **Veakäsitlus**: Töötab ka siis, kui mõned elemendid puuduvad
- **Lihtne kasutada**: Veebirakendus või käsurea tööriist

## Installeerimine

1. **Klooni või laadi alla projekt**

2. **Installi sõltuvused**:
```bash
pip install -r requirements.txt
```

Või käsitsi:
```bash
pip install requests beautifulsoup4 Pillow lxml
```

3. **Kontrolli installatsiooni**:
```bash
python generate_post.py --help
```

## Kasutamine

### VARIANT 1: Veebirakendus (SOOVITATUD)

**Käivita veebiserver:**
```bash
python app.py
```

**Ava brauser:**
```
http://localhost:5000
```

**Funktsioonid veebirakenduses:**
- 🎨 Visuaalne kasutajaliides jaegel.ee disainis
- 📝 Sisesta URL vormi väljale
- 👀 Vaata genereeritud pilti koheselt brauseris
- 💾 Laadi alla PNG vormingus
- 📸 Galerii - vaata kõiki varem loodud postitusi
- 📱 Täielikult responsiivne disain

**Screenshot:**
```
┌─────────────────────────────────────────┐
│  Facebook Postituste Generaator         │
│  ──────────────────────────────────     │
│                                          │
│  Sisesta veebilehe URL                   │
│  ┌────────────────────┐  ┌──────────┐  │
│  │ https://...        │  │ Genereeri │  │
│  └────────────────────┘  └──────────┘  │
│                                          │
│  ✓ Postitus genereeritud edukalt!       │
│                                          │
│  [Genereeritud pilt kuvatakse siin]     │
│                                          │
│  [Laadi alla PNG]  [Genereeri uus]     │
└─────────────────────────────────────────┘
```

### VARIANT 2: Käsurida

**Põhikasutus:**

```bash
python generate_post.py --url "https://example.com/article"
```

See genereerib pildi ja salvestab selle automaatselt `output/` kausta ajatempliga nimega.

### Kohandatud väljundi nimi

```bash
python generate_post.py --url "https://example.com/article" --output "minu_postitus.png"
```

### Näited

**Näide 1: Uudise postitus**
```bash
python generate_post.py --url "https://www.postimees.ee/article123"
```

Väljund:
```
⏳ Laen ja analüüsin veebilehte...
✓ Leitud: Uus tehnoloogia muudab...
⏳ Genereerin pilti...
✓ Postitus genereeritud edukalt: output/facebook_post_20231112_143022.png
```

**Näide 2: Blogipostitus**
```bash
python generate_post.py --url "https://blog.example.com/amazing-post" --output "blog_post.png"
```

## Ekstraktitavad elemendid

Skript püüab ekstraktida järgmist infot:

1. **Pealkiri** (prioriteedi järjekorras):
   - Open Graph `og:title` meta tag
   - `<title>` tag
   - Esimene `<h1>` element

2. **Kirjeldus** (prioriteedi järjekorras):
   - Open Graph `og:description` meta tag
   - Meta `description` tag
   - Esimene pikem `<p>` element

3. **Pilt** (prioriteedi järjekorras):
   - Open Graph `og:image` meta tag
   - Esimene oluline pilt (mitte logo/ikoon)

4. **Kuupäev** (prioriteedi järjekorras):
   - `article:published_time` meta tag
   - `<time>` element

## Disaini spetsifikatsioon

Genereeritud pildid kasutavad jaegel.ee kodulehe disaini:

| Element | Väärtus |
|---------|---------|
| Suurus | 1200x630px |
| Taust | #121212 (tume hall) |
| Tekst | #FFFFFF (valge) |
| Aktsent | #F68D40 (oranž) |
| Font | Arial (fallback system font) |
| Paigutus | Minimalistlik, palju valgust |

### Disaini elemendid:
- Oranž aktsent riba üleval
- Ümardatud nurkadega pilt (kui saadaval)
- Pealkiri (max 2 rida, 56pt)
- Kirjeldus (max 3 rida, 32pt)
- Kuupäev alumises vasakus nurgas
- jaegel.ee branding alumises paremas nurgas

## Veakäsitlus

Skript jätkab isegi siis, kui:
- Pilt ei ole saadaval (genereerib ainult tekstiga pildi)
- Kuupäev puudub (jätab kuupäeva välja)
- Kirjeldus puudub (kasutab ainult pealkirja)

Kriitilised vead (skript peatub):
- URL ei ole kättesaadav
- Pealkiri puudub täielikult
- Internetiühenduse probleem

## Väljundi struktuur

```
project/
├── app.py                          # Flask veebirakendus
├── generate_post.py                # Käsurea tööriist
├── requirements.txt                # Python sõltuvused
├── README.md                       # Dokumentatsioon
├── templates/                      # HTML templated
│   ├── index.html                 # Pealeht
│   └── gallery.html               # Galerii
├── static/                         # Staatilised failid
│   ├── style.css                  # CSS stiilid
│   ├── script.js                  # JavaScript
│   └── generated/                 # Genereeritud pildid (veebirakendus)
│       ├── facebook_post_20231112_143022.png
│       └── ...
└── output/                         # Genereeritud pildid (CLI)
    ├── facebook_post_20231112_143022.png
    └── ...
```

## Nõuanded

### Parimad tulemused

1. **Kasuta veebilehti, millel on Open Graph tagid** - need annavad kõige parema kvaliteediga infot
2. **Kontrolli genereeritud pilti** enne Facebooki postitamist
3. **Kohandatud väljundi nimi** aitab piltide organiseerimiseks

### Probleemide lahendamine

**Probleem**: Font ei kuvata korrektselt
- **Lahendus**: Windows kasutab Arial fonti vaikimisi. Linux/Mac kasutajad võivad vajada fontide installimist või skripti muutmist.

**Probleem**: Pilt ei laadi
- **Lahendus**: Mõned veebilehed blokeerivad automatiseeritud päringuid. Skript jätkab ilma pildita.

**Probleem**: Kirjeldus on liiga pikk
- **Lahendus**: Skript lõikab automaatselt 200 tähemärgi järel ja piiritleb 3 reaga.

## Tehnilised detailid

### Sõltuvused

- **Flask**: Veebirakenduse raamistik
- **requests**: HTTP päringud veebilehtedele
- **beautifulsoup4**: HTML parsing ja sisu ekstraktimine
- **Pillow (PIL)**: Pildi genereerimine ja manipuleerimine
- **lxml**: Kiirem HTML parser BeautifulSoup'i jaoks

### Python versioon

Testitud Python 3.8+

### Jõudlus

Keskmine genereerimisaeg:
- Ilma pildita: ~2-3 sekundit
- Pildiga: ~5-7 sekundit (sõltuvalt pildi suurusest)

## Litsents

Kasuta vabalt oma projektides!

## Kontakt

Küsimuste või probleemide korral:
- Veebileht: https://jaegel.ee
- Kirjuta issue GitHubi

## Tulevased täiendused

Võimalikud täiendused:
- [ ] Mitme stiili tugi (hele/tume režiim)
- [ ] Trafilatura integratsioon parema teksti ekstraktimiseks
- [ ] Video thumbnail'ide tugi
- [ ] Automaatne Twitter/LinkedIn suuruste genereerimine
- [ ] Pakett-töötlus (mitme URL-i korraga)
- [ ] PDF eksport
- [ ] API endpoint'id

## Versiooniajalugu

### v2.0.0 (2024-11-12)
- ✨ Flask veebirakendus
- 🎨 Visuaalne kasutajaliides jaegel.ee disainis
- 📸 Galerii funktsioon
- 💾 Pildi allalaadimine brauserist
- 📱 Responsiivne disain

### v1.0.0 (2024-11-12)
- Esialgne versioon
- Põhifunktsioonid: URL ekstraktimine, pildi genereerimine
- jaegel.ee tumeda teema disain
- Veakäsitlus ja error handling
