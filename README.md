# Player Detector

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/player-detector"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

A plate two pixels tall that gives a full redstone signal while a player stands on it, and never a mob: a door that opens for you and not for the zombie behind you.

![A player detector, a thin plate of blue, set on grass with a line of redstone dust leading away from it](screenshots/plate.jpg)

## What it does

- **Player detection**: A full-strength signal while a player stands on it
- **Flat profile**: Only 2 pixels tall, similar to a pressure plate
- **Waterloggable**: Can be placed underwater
- **Player-only**: Only detects players, not other entities or players in spectator mode
- **Pickaxe**: Breaks fastest with a pickaxe, and still drops itself when broken by hand
- **Guess who**: With [PvP Dimensions](https://github.com/fatlard1993/pvp-dimensions) installed, the Player Detector can be drawn as a suspect in its Guess who game

## Crafting

Lapis lazuli over redstone over a smooth stone slab, in one column, makes one Player Detector.

## For server owners

### Pandorical

Player Detector goes on the server only, with [Fabric API](https://modrinth.com/mod/fabric-api), and **[Pandorical](https://github.com/fatlard1993/pandorical) is required there and on every player's client**: the detector is a new block and item, and a client without Pandorical has no entry for them.

### Development

Installing is in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
