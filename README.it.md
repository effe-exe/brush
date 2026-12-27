<p align="center"><img src="assets/banner.webp" alt="Brush. 3D that looks made by hand. A sleepy moka pot nods off and wakes with a jump." width="100%"></p>

# Brush

**[In English](README.md)**

Una skill che insegna a Claude, o a un altro agente che sa eseguire codice, a fare immagini e animazioni 3D in Blender che
sembrano fatte a mano. Tu descrivi la cosa, l'agente la costruisce, guarda ogni render e lo corregge.

<p><img src="assets/pisola-moka.jpg" alt="Una moka stanca" width="24%"> <img src="assets/pasta.jpg" alt="Tre paste con un carattere" width="24%"> <img src="assets/spia-handheld.jpg" alt="Una console trasparente con un occhio" width="24%"> <img src="assets/concalma-keyboard.jpg" alt="Una piccola tastiera" width="24%"></p>

## Due look

- **Painted**: le pennellate sono attaccate alla mesh. Una key light calda, una rim light fredda, tutto il resto al buio.
- **Printed**: zero luci. Halftone, outline che trema e colore fuori registro stanno negli shader.

## Come funziona

<img src="assets/wireframe-clay-shading.jpg" alt="La stessa console in wireframe, clay render e shading finito" width="100%">

L'agente scrive codice: costruisce le forme, le controlla nel clay render e poi aggiunge lo shading. Ti resta una scena vera, da girare, illuminare e cambiare.

## Quattro oggetti da aprire

Sono in [`objects/`](objects), con texture e font già dentro. Serve **Blender 5.2 o più recente**: F12 per il render, Ctrl F12 per l'animazione.

## Installa la skill

```bash
git clone https://github.com/effe-exe/brush
mkdir -p ~/.claude/skills && cp -r brush/skills/brush ~/.claude/skills/
```

Nell'app di Claude aggiungi [brush.zip](dist/brush.zip) alle skill, nelle impostazioni. Poi scrivi `/brush` e la tua idea:

> *Un tostapane nel look printed. È offeso perché nessuno mangia più il pane. Mostrami prima il clay render.*

L'agente ha bisogno di Blender 5 o più recente, oppure di Python 3.13 con `pip install bpy numpy scikit-image`.

## Crediti e licenza

Di [effe.exe](https://effedotexe.com), scritta insieme a Claude. Skill e oggetti sono [CC BY 4.0](LICENSE): usali e
cambiali, anche per lavoro, e scrivi di chi sono. La scrittura è [Gochi Hand](skills/brush/fonts/GochiHand-OFL.txt) di Juan Pablo del Peral, licenza SIL OFL 1.1.
