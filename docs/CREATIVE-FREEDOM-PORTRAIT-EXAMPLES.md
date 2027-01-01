# Representative composed portrait prompts (1.20)

Every row is built from deterministic seed **42** using the actual ComfyUI graph pipeline. The accompanying [JSON](CREATIVE-FREEDOM-PORTRAIT-EXAMPLES.json) includes the complete final encoder text, previous-template text for the same identity, workflow ID, graph hash, age facts and selected style for every sample. These are text/graph checks, not images. No real GPU inference was performed.

Official prompt guidance: [Black Forest Labs, FLUX.2 prompting guide](https://docs.bfl.ai/guides/prompting_guide_flux2). The subject and its visual properties lead, then setting, composition and style. Explicit LoRA/workflow inputs remain independent.

## One representative sample per module

| Module | Original body | Visible age | Default style |
|---|---|---:|---|
| underworld-dynasty | Human | 39 | graphic-novel |
| modern-horror | Zombie | 39 | horror-illustration |
| arena-of-empires | Local school athlete | 49 | realistic-painting |
| arcane-realms | Delta | Not human age | fantasy-illustration |
| legends-of-olympus | Spring Spirit | 39 | sword-and-sandal |
| galactic-dominion | Canopy Colony | Not human age | realistic-painting |
| tides-of-fortune | Island Sailor | 49 | realistic-painting |
| ascendant | Human Baseline | 39 | western-comic |
| ashes-of-humanity | Baseline Survivor | 39 | realistic-painting |
| wild-dominion | Eurasian Magpie | Not human age | wildlife-photography |
| microcosmos | Aurum Lens | Not human age | color-microscopy |
| dead-mans-frontier | Frontier Native | 39 | cinematic-gothic-western |
| the-dreaming | Long Shadow | Not human age | cinematic-surrealism |
| midnight-society | Human | 39 | classic-espionage-cinema |
| celestial-bureaucracy | Recently Departed | 39 | cinematic-bureaucratic-fantasy |
| the-grand-debate | Human | 59 | renaissance-inspired-oil-painting |
| embers_of_resistance | Human | 39 | 1940s-colorized-historical-photography |
| great_expedition | Royal Mummy | 39 | 1930s-pulp-adventure-cinematography |
| last_broadcast | Action Cel Adventurer | 39 | analog-broadcast-80s |
| carnival_of_shadows | Velvet Court | 39 | victorian-gothic-circus |
| neon_divide | Temple Seam | 49 | cinematic-cyberpunk-photography |

## Selected problem subjects: anatomy comes first

Excerpts below are taken directly from the final graph prompt, not newly authored examples. Full text and previous template are in the JSON file.

### Feral (modern-horror)

> One distinct vampire character from the Vampires is depicted in a single individual portrait. The individual belongs to the Feral lineage. An unmistakable supernatural vampire. Slightly parted lips expose the two elongated pointed upper canine fangs against the dark mouth; the incisors remain distinct. Cool bloodless skin, individual facial planes and otherworldly reflective irises distinguish the vampire. Monstrous vampire with deformed predatory facial planes, protruding cheek bones, pointed ears, elongated fangs, dark subcutaneous veins and crimson glowing eyes. …

### Moonbound (modern-horror)

> One distinct werewolf character from the Werewolves is depicted in a single individual portrait. The individual belongs to the Moonbound lineage. Werewolf whose visible anatomy follows the selected lunar transformation exactly; retain a distinctly lupine gaze in every form. A powerful hybrid werewolf with genuine long canine muzzle, black wolf nose, fur over the cheeks and neck, pointed wolf ears rising above the skull, clawed hands and golden lupine eyes. …

### Poltergeist (modern-horror)

> One distinct spirit character from the Spirits is depicted in a single individual portrait. The individual belongs to the Poltergeist lineage. A genuinely semi-transparent ghost, entirely composed of light and translucent ectoplasmic vapor. Distinct architecture, window frames or paving lines are clearly visible THROUGH the cheeks, torso and dissolving lower body, not merely behind a person. Edges dissolve into pale spectral mist. The dissolving contours are clearly visible, and the softly lit windows are visible through the body. …

### Starborn (arcane-realms)

> One distinct high elf character from the High Elves is depicted in a single individual portrait. The individual belongs to the Starborn lineage. High elf with visibly very long tapering pointed ears extending from both sides of the head, elongated refined facial planes, high cheekbones and jewel-like clear eyes. Hair and headwear do not hide the distinctive ears. Tiny starlike reflections in the eyes and silver constellation trim. The adult humanoid presentation retains the selected species-specific facial structure, material and proportions. …

### Stone Guardian (arcane-realms)

> One distinct construct character from the Constructs is depicted in a single individual portrait. The individual belongs to the Stone Guardian lineage. Self-aware crafted construct, articulated body and face built entirely from the chosen stone, metal, crystal, armor or mechanical parts; visibly inanimate material moved by a luminous rune heart. Stone guardian made from carved mineral blocks, discontinuous stone seams, visible chiseled angular face and rune-lit eye hollows. …

### Prism Boat (microcosmos)

> FICTIONAL MICROFORM STUDY. An invented diatom-like microscopic cell enclosed in a silica-like frustule with delicate natural pore patterns and softly visible granular cellular contents, optically translucent rather than solid glass. An elongated pennate frustule tapering toward both ends, with bilateral striations. The natural optical tint is softly varied pale blue and violet. Natural finely granular optical texture and clear biological contour. Soft natural translucent structures with depth and subtle optical refraction. …

### Moon Ribbon (microcosmos)

> FICTIONAL MICROFORM STUDY. A fictional soft amoeboid cell suspended in water, with a visibly irregular translucent membrane, softly granular cytoplasm and rounded pseudopodia continuous with the body. A long flexible cell with a gently tapering broad pseudopodium. The natural optical tint is pale silver-blue. Natural finely granular optical texture and clear biological contour. Soft natural translucent structures with depth and subtle optical refraction. …

### Sock Performer (last_broadcast)

> This original fictional television figure is a living puppet from an invented 1980s programme. The individual belongs to the Sock Performer visual type. The current authored presentation is Sock Performer — original broadcast. A living handcrafted theatrical puppet with textile seams, embroidered or molded expressive features and a clearly visible puppet construction. Photographed on a period studio set, not human flesh. Soft wool fiber, simple embroidered features and floppy textile silhouette. …

### Luminous Knot (neon_divide)

> An original fictional future-city individual of the Digital Entities body form. Luminous Knot. Entirely fictional digital consciousness rendered as a nonhumanoid abstract visible signal, no human skin, no real interface code. knotted glowing soft signal bands. Centered square complete silhouette of exact authored nonhuman form. Recently refurbished original shell. There are no additional visible installed modifications. Keep only the original authored body anatomy; do not invent hardware, extra sockets, cybernetic lines, metal patches or additional body parts. …

