# Declarative module themes

Every world owns its presentation configuration at `modules/<module-id>/config/theme.json`.
No React component, executable stylesheet, or JavaScript is needed to change worlds.

The file is an object containing `theme` and `terminology`:

| Theme key | Purpose |
| --- | --- |
| `stylePreset` | `classic` retains the compact base layout; `themed` opts into the expanded theme styling. Both use the same palette variables. |
| `background`, `text`, `accent`, `secondary`, `panel`, `border`, `sidebar`, `header`, `buttonStart`, `buttonEnd`, `buttonText`, `muted` | High-level semantic colors, plain hexadecimal values. |
| `colors` | Detailed color override dictionary. Keys use `c` followed by the original fallback hex (e.g. `cd5b274`); values are plain hex colors. Use this for minor borders, gradients, cards, chart colors, and other visual detail, after setting the semantic palette. |
| `font`, `headingFont` | Local CSS font-family lists; fonts remain offline. Remote stylesheet/font URLs are not accepted. |
| `layout` | Bounded `sidebarWidth` (180–360), `compactSidebarWidth` (54–100), `navRowHeight` (32–56), and `navGap` (0–12), all in pixels. |
| `rarityColors` | Six colors for the six stable numerical rarities, from first to sixth rank. |
| `scenes`, `defaultScene` | Scene labels and default background. The active module's canonical content scene list takes precedence when available. |
| `sceneImages` | Map of stable scene IDs to local static asset URLs: `/api/modules/<module-id>/assets/file.svg`. Generated or profile-specific media replaces these fallbacks where available. |
| `vfxPalette` | Animation recipe map, keyed by an effect's `animation` name or server event theme. Each value is `[primitive, "#rrggbb"]`. |

Supported animation primitives are `slash`, `tracer`, `flame`, `blast`, `toxin`, `electric`, `mind`, `focus`, `guard`, `heal`, `cleanse`, `drain`, `revive`, `miss`, `down`, `blood` (abstract red energy), `shadow`, `wraith`, `sigil`, and `rays`. Unsupported primitive or color values fall back safely. They are visual-only and do not alter battle mechanics.

Define module vocabulary by locale in `terminology`:

```json
{
  "theme": {
    "stylePreset": "themed",
    "background": "#0d0e17",
    "accent": "#d4c6de",
    "layout": {"sidebarWidth": 224},
    "rarityColors": ["#a8a8b7", "#79bfa4", "#7baccd", "#a782d7", "#dfaeaa", "#e46892"],
    "vfxPalette": {"holy": ["rays", "#f2ddbd"]}
  },
  "terminology": {
    "en": {"Headquarters": "Sanctuary", "PP": "AM"},
    "de": {"Headquarters": "Zuflucht", "PP": "AM"}
  }
}
```

The stable API IDs do not change. English source labels and stable IDs may also be translated in `locales/en.json`, `locales/de.json` and any other declared locale file. Exact terms take priority, then case-insensitive matches, then the engine's translated generic labels. The shipped Modern Horror German dictionary includes translated ability mechanics and names, classes, species, factions, equipment, campaign and endgame content.

Use the module's `assets` directory for logos, preview art, and default scenery. The built-in modules contain original local SVG imagery. Module art that is generated in-game is shared among profiles in the same world; uploaded replacements and custom characters remain profile-specific. Existing Underworld legacy `/scenes/` URLs remain supported for old saves; canonical theme scenery is module-local.

After changing a module, restart the engine so that it reloads and validates the data. A theme cannot load arbitrary remote assets or execute code. The frontend clears palette, localization and assets on account/module switch.
