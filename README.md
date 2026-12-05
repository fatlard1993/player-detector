# Player Detector

A Fabric mod that adds a redstone block that detects when players stand on it.

## Features

- **Player Detection**: Emits a redstone signal (level 15) when a player stands on it
- **Flat Profile**: Only 2 pixels tall, similar to a pressure plate
- **Waterloggable**: Can be placed underwater
- **Player-Only**: Only detects players, not other entities or players in spectator mode
- **Pickaxe**: Breaks fastest with a pickaxe, and still drops itself when broken by hand

## Crafting

Lapis lazuli over redstone over a smooth stone slab, in one column, makes one Player Detector.

## Screenshots

![Player Detector](img.png)
![Player Detector Recipe](img2.png)

## Pandorical

Player Detector goes on the server only, and **Pandorical is required there and on every player's client**: the detector is a new block and item, and a client without Pandorical has no entry for them.

## Development

Installing is in [DEVELOPMENT.md](DEVELOPMENT.md).

## License

MIT, see [LICENSE](LICENSE).
