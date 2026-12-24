# Blue Meridian Yachts

**English** | [Русский](README.ru.md)

A landing page for a fictional shipyard that builds motor yachts to order. Visitors look around the yacht, choose its colours and request a meeting.

**[Open the site](https://daniilmedvin.github.io/blue-meridian-yachts/)**

![First screen: a motor yacht on the sea at dawn](docs/images/hero.webp)

- Scrolling moves the camera around the yacht while dawn turns into day. Waves rise along the hull and leave foam.
- The yacht comes apart into decks, cabins, engines, frames and hull. Each layer has a short explanation.
- In the configurator you choose the hull colour, deck wood and time of day. The choice goes into the meeting form.
- A walk leads from the stern to the bridge, and you can drag to look around.
- Phones get ready-made frames instead of 3D, so the page stays light. The configurator still shows every combination, and a button there loads the 3D yacht.
- The same frames are used with reduced motion and on weak devices.

| Layers | Configurator |
|---|---|
| ![The yacht taken apart into five layers](docs/images/layers.webp) | ![Pearl hull at night](docs/images/config.webp) |

| Bridge | Phone |
|---|---|
| ![View from the helm over the bow](docs/images/walk.webp) | <img src="docs/images/mobile.webp" alt="First screen on a phone" width="260"> |

The yacht is generated in Blender by the scripts in `model/`; `model/build.sh` rebuilds it.

This is a demo: the shipyard, the yacht and its history are made up, and the form sends nothing. The site is in Russian.

Workshop photos from Wikimedia Commons: [shipwright's workshop](https://commons.wikimedia.org/wiki/File:Werkstatt_eines_Schiffszimmerers_im_Altonaer_Museum_IMG_5128_edit.jpg) by Christoph Braun (CC0), [planked hull](https://commons.wikimedia.org/wiki/File:Heemstede_Boatsman_workshop_-_new_boat_for_Het_Spaarne,_Fall_2018_06.jpg) by Jane023 (CC0), [hull forms](https://commons.wikimedia.org/wiki/File:Main_Hull_Form_-_NARA_-_298547.jpg) from the US National Archives (public domain).
