"""Mapa de iconos de game-icons.net (CC BY 3.0) para objetos, conjuros, clases e interfaz."""
import re
GI = "systems/marca-del-este/icons/gi"
COLORS = {"weapon": "#8a2a22", "armor": "#3f5f7a", "equipment": "#6e4d22", "consumable": "#2f7040", "magic": "#6a3a95",
          "arcane": "#3a3fa0", "divine": "#b0821c", "class": "#3b2414", "species": "#2f5f52", "feature": "#7a5a2a", "monster": "#5a2323", "status": "#3d2f5c"}
DEFAULT = {"weapon": "broadsword", "armor": "chest-armor", "equipment": "backpack", "consumable": "round-bottom-flask", "spell": "magic-swirl",
           "feature": "scroll-unfurled", "class": "crossed-swords", "species": "inner-self", "magic": "ring", "monster": "ogre"}
# (categoria, regex sobre el nombre, icono). El primero que coincide gana.
RULES = [
 # armas
 ("weapon", r"alabarda", "halberd"), ("weapon", r"arco corto", "pocket-bow"), ("weapon", r"arco", "bow-arrow"), ("weapon", r"ballesta", "crossbow"),
 ("weapon", r"daga", "plain-dagger"), ("weapon", r"dos manos|mandoble", "two-handed-sword"), ("weapon", r"espada corta", "gladius"),
 ("weapon", r"espada", "broadsword"), ("weapon", r"garrote|porra", "wood-club"), ("weapon", r"hacha de batalla", "battle-axe"), ("weapon", r"hacha", "hatchet"),
 ("weapon", r"honda", "sling"), ("weapon", r"jabalina", "thrown-spear"), ("weapon", r"lanza", "spears"), ("weapon", r"martillo", "warhammer"), ("weapon", r"maza", "flanged-mace"),
 # armaduras
 ("armor", r"tachonado", "leather-vest"), ("armor", r"cuero", "leather-armor"), ("armor", r"cota", "chain-mail"), ("armor", r"escamas|bandas", "scale-mail"),
 ("armor", r"completa", "breastplate"), ("armor", r"placas", "chest-armor"), ("armor", r"escudo grande|pav", "checked-shield"), ("armor", r"escudo peque", "round-shield"),
 ("armor", r"escudo", "shield"), ("armor", r"yelmo", "helmet"),
 # objetos mágicos y consumibles
 ("magic", r"anillo", "ring"), ("magic", r"bast[oó]n", "rod-of-asclepius"), ("magic", r"varita", "crystal-wand"), ("magic", r"bolsa de estorbo", "swap-bag"),
 ("consumable", r"poci[oó]n de (curaci|sanaci)", "health-potion"), ("consumable", r"poci[oó]n de fuerza", "standing-potion"), ("consumable", r"poci[oó]n de invis", "bubbling-flask"),
 ("consumable", r"poci[oó]n de lev", "fizzing-flask"), ("consumable", r"poci[oó]n", "round-bottom-flask"),
 # equipo
 ("equipment", r"abrojos", "spikes"), ("equipment", r"agua bendita", "holy-water"), ("equipment", r"aguja", "sewing-string"), ("equipment", r"antorcha", "torch"),
 ("equipment", r"cuerda", "rope-coil"), ("equipment", r"espejo", "mirror-mirror"), ("equipment", r"estacas", "stake-hammer"), ("equipment", r"flechas", "quiver"),
 ("equipment", r"virotes", "barbed-arrow"), ("equipment", r"garfio", "grapple"), ("equipment", r"ladr[oó]n", "lockpicks"), ("equipment", r"linterna", "lantern"),
 ("equipment", r"mochila", "backpack"), ("equipment", r"odre", "waterskin"), ("equipment", r"palanca", "crowbar"), ("equipment", r"raciones", "bread"),
 ("equipment", r"saco", "knapsack"), ("equipment", r"s[ií]mbolo sagrado", "holy-symbol"),
 # conjuros
 ("spell", r"^abrir", "padlock-open"), ("spell", r"bendec|bendici", "prayer"), ("spell", r"bola de fuego", "fireball"), ("spell", r"cerradura", "padlock"),
 ("spell", r"curar enfermedad", "medicine-pills"), ("spell", r"curar heridas", "healing"), ("spell", r"detectar magia", "third-eye"), ("spell", r"detectar el mal", "all-seeing-eye"),
 ("spell", r"disipar", "magic-swirl"), ("spell", r"trampas", "magnifying-glass"), ("spell", r"^escudo", "magic-shield"), ("spell", r"imagen espejada", "two-shadows"),
 ("spell", r"invisib", "invisible"), ("spell", r"leer magia", "spell-book"), ("spell", r"luz continua", "glowing-artifact"), ("spell", r"luz divina", "heraldic-sun"),
 ("spell", r"luz", "eclipse"), ("spell", r"mantener", "frozen-block"), ("spell", r"proyectil", "bolt-spell-cast"), ("spell", r"purificar", "water-drop"),
 ("spell", r"maldici", "angel-wings"), ("spell", r"rayo", "lightning-branches"), ("spell", r"miedo", "terror"), ("spell", r"silencio", "silence"),
 ("spell", r"sue[ñn]o", "night-sleep"), ("spell", r"telara", "spider-web"),
 # clases y especies
 ("class", r"^cl[eé]rigo", "sun-priest"), ("class", r"^elfo oscuro", "hooded-figure"), ("class", r"^elfo", "elf-helmet"), ("class", r"^enano", "dwarf-helmet"),
 ("class", r"^explorador", "archer"), ("class", r"^guerrero", "crossed-swords"), ("class", r"^halfling", "hobbit-dwelling"), ("class", r"^ladr[oó]n", "rogue"),
 ("class", r"^mago", "wizard-face"), ("class", r"^palad[ií]n", "templar-shield"), ("class", r"^asesino", "hooded-assassin"), ("class", r"^b[aá]rbaro", "barbarian"),
 ("class", r"^bardo", "harp"), ("class", r"^druida", "holy-oak"), ("class", r"^gnomo", "bad-gnome"), ("class", r"^semielfo", "elf-ear"), ("class", r"^semiorco", "orc-head"),
 ("class", r"^caballero", "mounted-knight"), ("class", r"^ilusionista", "magic-hat"), ("class", r"^m[ií]stico", "monk-face"),
 ("species", r"^elfo oscuro", "hooded-figure"), ("species", r"^elfo", "elf-helmet"), ("species", r"^enano", "dwarf-face"), ("species", r"^gnomo", "bad-gnome"),
 ("species", r"^halfling|mediano", "hobbit-dwelling"), ("species", r"^humano", "swordman"), ("species", r"^semielfo", "elf-ear"), ("species", r"^semiorco", "orc-head"),

 ("monster", r"aboleth|kraken", "giant-squid"), ("monster", r"ankheg|ciempi", "centipede"), ("monster", r"arp[ií]a", "harpy"), ("monster", r"basilisco|cocatriz|m[aá]nticora", "wyvern"),
 ("monster", r"berserker", "barbarian"), ("monster", r"boc[oó]n|cieno|cubo|jalea|corrosivo", "slime"), ("monster", r"c[ií]clope", "cyclops"), ("monster", r"drag[oó]n", "dragon-head"),
 ("monster", r"elemental", "fire-silhouette"), ("monster", r"estirge", "bat-wing"), ("monster", r"g[aá]rgola", "gargoyle"), ("monster", r"gnoll", "wolf-head"),
 ("monster", r"g[oó]lem", "golem-head"), ("monster", r"grifo", "griffin-symbol"), ("monster", r"licántropo|hombre lobo", "wolf-howl"), ("monster", r"medusa", "medusa-head"),
 ("monster", r"minotauro", "minotaur"), ("monster", r"momia", "mummy-head"), ("monster", r"necr[oó]fago", "fanged-skull"), ("monster", r"ogro", "ogre"), ("monster", r"orco", "orc-head"),
 ("monster", r"quimera", "hydra"), ("monster", r"remorhaz|behir", "sea-serpent"), ("monster", r"sombra|incorp[oó]reo", "shadow-follower"), ("monster", r"trol", "troll"),
 ("monster", r"tumulario|bodak|liche", "skeleton"), ("monster", r"fantasma", "ghost"), ("monster", r"bulette", "fanged-skull"), ("monster", r"doppelg", "two-shadows"),
 ("weapon", r"garra|zarpazo|^coz", "claw-slashes"), ("weapon", r"mordisco|bocado|picotazo|picadura|dentellada|serpientes", "fangs"),
 ("weapon", r"pu[nñ]o|pu[nñ]etazo|golpetazo|^golpe$|pisot[oó]n", "fist"), ("weapon", r"tent[aá]culo", "tentacle-strike"), ("weapon", r"cornada|cuerno|cabezazo|topetazo|embestida", "horn-internal"),
 ("weapon", r"cola|coletazo|p[uú]a", "spiked-tail"), ("weapon", r"aliento", "fire-breath"), ("weapon", r"^ala$", "wingfoot"), ("weapon", r"escupitajo|[aá]cido", "acid-blob"),
 ("weapon", r"toque", "gooey-daemon"), ("weapon", r"roca", "bone-mace"),
 ("monster", r"gigante", "giant"), ("monster", r"treant", "tree-face"), ("monster", r"unicornio", "unicorn"),
]
def icon_for(typ, name, pack="", tradition=""):
    """Devuelve (ruta, categoria, nombre_icono) para un objeto."""
    cat = "magic" if pack.endswith("objetos-magicos") else typ
    if typ == "spell": cat = "divine" if tradition == "divine" else "arcane"
    key = {"arcane": "spell", "divine": "spell", "magic": None}.get(cat, cat)
    ico = None
    for c, rx, i in RULES:
        if (c == typ or (typ in ("consumable", "equipment") and c in ("consumable", "equipment")) or (cat == "magic" and c in ("magic", "consumable", "equipment"))) and re.search(rx, name.lower()):
            ico = i; break
    ico = ico or DEFAULT["magic" if cat == "magic" else typ]
    return f"{GI}/{cat}/{ico}.svg", cat, ico

# Glifos de interfaz (máscaras CSS). Nombre CSS -> icono de game-icons
UI = {"fue": "biceps", "des": "dodge", "con": "heart-armor", "int": "brain", "sab": "barn-owl", "car": "charm",
      "veneno": "poison-bottle", "varitas": "crystal-wand", "paralisis": "stone-pile", "aliento": "dragon-breath", "conjuros": "spell-book",
      "d20": "dice-twenty-faces-twenty", "hp": "heart-inside", "initial-hp": "heart-plus", "levelup": "upgrade", "xp": "laurels", "move": "footsteps", "ac": "shield",
      "stats": "stone-tablet", "combat": "crossed-swords", "inventory": "backpack", "spells": "spell-book", "features": "scroll-unfurled", "bio": "quill-ink",
      "attack": "sword-clash", "damage": "sword-wound", "spell": "magic-swirl", "item": "round-bottom-flask", "heal": "healing", "rest": "campfire",
      "coins": "coins", "init": "empty-hourglass", "reaction": "charm", "distance": "footsteps", "surprise": "third-eye", "note": "scroll-unfurled",
      "equip-weapon": "crossed-swords", "equip-armor": "shield", "equip-ring": "ring", "save": "magic-shield", "check": "dice-twenty-faces-twenty",
      "pick": "hand-of-god", "pay": "coins", "receive": "gold-stack", "rest-btn": "campfire", "consume": "round-bottom-flask", "cast": "fire-spell-cast",
      "prep": "spell-book", "warn": "bolt-eye"}

# Iconos de estados de combate (fichas en icons/gi/status/<clave>.svg)
STATUS = {"ciego": "blindfold", "sordo": "hearing-disabled", "paralizado": "frozen-block", "petrificado": "stone-pile", "dormido": "night-sleep", "aturdido": "stun-grenade",
          "asustado": "terror", "envenenado": "poison-bottle", "enfermo": "skull-crossed-bones", "postrado": "falling", "indefenso": "knockout", "invisible": "invisible",
          "inmovilizado": "grab", "silenciado": "silenced", "confuso": "spiral-bloom", "hechizado": "broken-heart", "defensiva": "defensive-wall", "carga": "charging-bull",
          "apuntando": "crosshair", "sangrando": "bleeding-wound", "inconsciente": "knocked-out-stars", "muerto": "skull-crossed-bones"}
