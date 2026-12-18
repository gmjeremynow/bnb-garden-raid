"""Builds the module's data files (journals, actors, items, tables, macros, scenes)."""
import json, math, random, hashlib, copy, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MID = "bnb-garden-raid"
SYS = json.load(open("/home/claude/bunnies-burrows/data/creatures.json"))
HERBS = json.load(open("/home/claude/bunnies-burrows/data/herbs.json"))

def did(key):
    """Stable 16-character document id."""
    h = hashlib.sha1(f"{MID}:{key}".encode()).hexdigest()
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    n = int(h, 16); out = ""
    for _ in range(16): out += alpha[n % 62]; n //= 62
    return out

def P(*a): return "".join(f"<p>{x}</p>" for x in a)
def UL(*a): return "<ul>" + "".join(f"<li>{x}</li>" for x in a) + "</ul>"
def H(t, l=2): return f"<h{l}>{t}</h{l}>"
def link(kind, key, text, page=None):
    if page: return f"@UUID[JournalEntry.{did(key)}.JournalEntryPage.{did(key+':'+page)}]{{{text}}}"
    cls = {"scene": "Scene", "actor": "Actor", "item": "Item", "table": "RollTable", "journal": "JournalEntry", "macro": "Macro"}[kind]
    return f"@UUID[{cls}.{did(key)}]{{{text}}}"
def page(jkey, pkey, name, html):
    return {"_id": did(jkey + ":" + pkey), "name": name, "type": "text", "title": {"show": True, "level": 1}, "text": {"format": 1, "content": html}}

# ------------------------------------------------------------------ hex lattice
def center(r, c, S):
    sy = S * 2 / math.sqrt(3)
    return (S / 2 + c * S + (r % 2) * S / 2, sy / 2 + r * 0.75 * sy)
def neighbors(r, c):
    if r % 2: return [(r, c-1), (r, c+1), (r-1, c), (r-1, c+1), (r+1, c), (r+1, c+1)]
    return [(r, c-1), (r, c+1), (r-1, c-1), (r-1, c), (r+1, c-1), (r+1, c)]

# ================================================================== JOURNALS
J = "gr-journal"
pages = []
pages.append(page(J, "overview", "The Garden Raid", 
  H("Using this module") +
  P("An introductory adventure for 3 to 6 new 1st-level characters. It walks a party of young rabbits through the game's basic procedures: jumping, the Ice Crack, Herb Scramble, Fox &amp; Rabbit and Trap Snapper mini-games, a raid on a farm garden, and spending Advancement Points. It is set in Coneylaeth, a sheltered coastal valley. Players can make new characters or bring existing ones; a mixed party works best (a Scout and an Herbalist help most).",
    "Each scene below has its own page: what Yaupon tells the young rabbits (restated; read it in your own words), what the GM does, and the AP awards. Scenes with a board link to a ready Foundry scene with a hex grid matching the board. Things hidden from the players (herbs, vegetables, obstacles, trap clues, farm creatures) are placed as GM-hidden tiles and tokens: select them and toggle visibility to reveal them.") +
  H("Scenes") +
  UL(f"{link('journal', J, 'Setup: Yaupon gathers the kits', 'setup')}",
     f"{link('journal', J, 'Scene 1: The Berries', 's1')}",
     f"{link('journal', J, 'Scene 2: The Frozen Stream', 's2')}: {link('scene', 'sc-ice', 'Ice Crack board')}",
     f"{link('journal', J, 'Scene 3: Finding Herbs', 's3')}: {link('scene', 'sc-orchard', 'Orchard Battleboard')}",
     f"{link('journal', J, 'Scene 4: The Scary Dog', 's4')}: {link('scene', 'sc-pursuit', 'Pursuit Board')}",
     f"{link('journal', J, 'Scene 5: In the Garden', 's5')}: {link('scene', 'sc-farm', 'Farm Battleboard')}",
     f"{link('journal', J, 'Scene 6: The Trap', 's6')}: {link('scene', 'sc-pine', 'Pine Forest Battleboard')}",
     f"{link('journal', J, 'Scene 7: Back Home', 's7')}") +
  H("Advancement Points at a glance") +
  "<table><tr><th>Scene</th><th>AP</th></tr>"
  "<tr><td>2. The Frozen Stream</td><td>1 to each rabbit once across</td></tr>"
  "<tr><td>3. Finding Herbs</td><td>1 to each rabbit who finds at least one herb</td></tr>"
  "<tr><td>4. The Scary Dog</td><td>1 to each rabbit once all have crossed</td></tr>"
  "<tr><td>5. In the Garden</td><td>Each rabbit who escapes with food: AP equal to the food's points</td></tr>"
  "<tr><td>6. The Trap</td><td>1 to each rabbit, +1 to the rabbit who disarms the trap</td></tr></table>" +
  P("Players may spend AP as they earn them or save them.") +
  H("A note on the season") +
  P("The adventure's cover blurb places it in late winter with the first spring buds, but the opening scene says it is late autumn and an early freeze and snow have caught the warren short of winter stores. The scenes all assume snow on the ground and frozen water; the cover's season is not used anywhere else.")))

pages.append(page(J, "setup", "Setup: Yaupon gathers the kits",
  P("An early freeze and snow have surprised the warren, which has not stored enough food for winter. Yaupon, a Storyteller, gathers the young rabbits in a large chamber: it is time for the kits to do their part. He will lead them on a trip to Ethan's Garden to bring back vegetables for winter storage. He reminds them of the heroes in his stories, warns them that the world is dangerous, and tells them to watch for predators, traps and other hazards. He knows the way and will guide them, but they must solve the problems themselves.") +
  H("For the GM", 3) +
  UL(f"{link('actor', 'a-yaupon', 'Yaupon')} carries two prepared Redberries in a woven bag. The young rabbits carry nothing at the start.",
     "Yaupon leads between scenes. At each scene he sets up the challenge, then steps back and watches, ready to step in if things go badly.")))

pages.append(page(J, "s1", "Scene 1: The Berries",
  P("A few minutes into the snow, one of the kits says they are hungry. Yaupon shows them a small bushy yaupon holly, his namesake, with ripe red berries high above them: the berries are good to eat. To reach them, jump. But first, always look around for predators. He posts (stands up on his hind legs and looks all around), then leaps, takes a berry in his mouth, and steps back to eat it. Now each of them tries.") +
  H("For the GM", 3) +
  UL("The berries are about 1 meter up. A rabbit with STR Rating 1 or more can reach one. A rabbit with STR Rating 0 jumps only about half a meter and falls short; Yaupon fetches a berry for anyone who cannot reach.",
     "If a rabbit jumps without first posting to look for predators, Yaupon scolds them.")))

ice_rows = [(1,1,0,0),(2,1,1,0),(3,1,1,1),(4,2,1,1),(5,2,2,1),(6,2,2,2),(7,3,2,2),(8,3,3,2),(9,3,3,3),(10,4,3,3),(11,4,4,3),(12,4,4,4)]
ice_tbl = "<table><tr><th>Roll + cracks</th><th>Adjacent (A)</th><th>Forward (F)</th><th>Lateral (L)</th></tr>" + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a,b,c,d in ice_rows) + "</table>"
pages.append(page(J, "s2", "Scene 2: The Frozen Stream",
  P("A little further on, Yaupon stops them. A stream lies hidden under the snow ahead. It may be frozen, but the ice is probably weak. He could leap it, but it is too far for the kits, so they must cross carefully where the wind has cleared the snow and they can see the cracks.") +
  H("For the GM", 3) +
  UL(f"Open the {link('scene', 'sc-ice', 'Ice Crack board')}, explain the Ice Crack mini-game (below) and let each rabbit try to cross.",
     "A rabbit that falls through must make a swimming check and climb out on the far side. Yaupon then tells them to groom the water out of their fur at once and huddle together to get warm: getting wet in winter is very dangerous, and the best cure is to get underground and huddle as soon as possible.",
     "Once across: 1 AP to each rabbit.") +
  H("Ice Crack (rulebook p.42)", 3) +
  UL("Every rabbit starts on the same bank, in a hex that overlaps the bank. The entry hex has no cracks.",
     "Each turn a rabbit advances one hex in any direction; the move sets its facing. On entering a hex (including the entry hex), roll 1d6, add the cracks already in the rabbit's hex, and add cracks ahead of it from the table: Adjacent = the two hexes in front and to the side nearer the far shore; Forward = two hexes straight ahead; Lateral = two hexes away, to the side nearer the far shore. New cracks add to existing ones.",
     "Breakthrough: with a threshold of 5, a rabbit may stand in a hex with 5 cracks but may not enter one with 6 or more. A rabbit with no hex it may enter, or cut off from both shores, falls through. Cut off from the far shore but able to return: a draw.",
     "Moving back into a hex already crossed is allowed, but the roll still follows, so the cracks only get worse.",
     "Several rabbits: don't cross in single file. Two crossing: breakthrough at 6 cracks; three or four: 7; five or more: 8.",
     "Size: animals smaller than a rabbit subtract 1 from each roll; larger ones add 1.",
     "Tip: mark cracks with Foundry text drawings (a number per hex) or the board's note tool.") + ice_tbl))

pages.append(page(J, "s3", "Scene 3: Finding Herbs",
  P("In an orchard, the trees have kept most of the snow off the ground. Yaupon says to watch for chances like this. They will spend a few moments searching for herbs before more snow makes it harder. Herbs have interesting smells and are very useful once Herbalists prepare them. They are to look for predators first, then spread out, search, and bring him a sample of anything they find. They won't carry herbs today, since they need their mouths and fur for the garden food; this is practice.") +
  H("For the GM", 3) +
  UL(f"Open the {link('scene', 'sc-orchard', 'Orchard Battleboard')}. The Herb Scramble markers are already placed as hidden tiles (only the GM sees them): six Clear in a ring, four Cloudy in a string, two Murky side by side and one Dense. Move them if you like, keeping those shapes.",
     "The adventure asks for orchard herbs of every clarity, including Redberry. Suggested herbs for the markers (all grow in orchards; change them freely): Clear = <strong>Redberry</strong>; Cloudy = Bounceberry; Murky = Pumpkin Seeds; Dense = Hero Flower. All of them are in the system's Herbal compendium.",
     "If any rabbit collects Redberries, Yaupon keeps them. Any other herbs found are left behind.",
     "1 AP to each rabbit who finds at least one herb.") +
  H("Herb Scramble (rulebook p.88)", 3) +
  UL("Roll 1d6 to see who searches first (high goes first).",
     "Searches: a rabbit searching alone or competitively searches SML Rating + 2d6 hexes. Rabbits searching together share SML Ratings added together + 2d6 hexes. (No statistics available: 12 hexes alone, 6 each together.)",
     "On each search the player names a hex. If it holds a marker, announce two sprigs of that herb's Source and Clarity (for example, two sprigs of a Floral herb that is Cloudy) and remove the marker. If not, but a marker is in an adjacent hex, privately tell the player only &quot;Herbal scent&quot;. Otherwise, &quot;No scent&quot;.",
     "A search takes 10 minutes. The party may spend another 10 minutes for the same number of searches again; the markers stay where they are.",
     "Each hex with an herb gives two sprigs. Remember rabbits count only to four.")))

pages.append(page(J, "s4", "Scene 4: The Scary Dog",
  P("Past the orchard lies an unharvested cornfield. Yaupon warns them to cross quickly: the farmer's dachshund often plays here, chasing and barking at the crows, and she will certainly chase rabbits she sees. She is very fast, so they must be alert; quick turns to one side or the other often fool her. They should be wary of diving into any burrow in the field, because the dog may follow, and a snake may live there, hunting the field mice. Once across, the garden is close.") +
  H("For the GM", 3) +
  UL(f"Open the {link('scene', 'sc-pursuit', 'Pursuit Board')} for the Fox &amp; Rabbit mini-game. The {link('actor', 'a-dachshund', 'Dachshund')} (Small Dog, Terrier, from the Bestiary) is on the red fox hex.",
     "The rabbits cross one at a time; the next may start any time after the one before has gone.",
     "If the dog is sure to catch a rabbit, Yaupon may imitate her owner's whistle: she trots off to the side of the board until she notices the next rabbit running across.",
     "If a rabbit is hurt, Yaupon heals it with a Redberry.",
     "When all have crossed: 1 AP to each rabbit.") +
  H("The board (rulebook pp.45-47, 54)", 3) +
  UL("The chase follows the Pursuit rules with all basic and special tactics. Fugitives escape when they reach a green refuge hex on the left; only Fugitives may enter refuge hexes. Fugitives start within 2 hexes of the midline (the darker hexes), at the distance set by the predator's iPD.",
     "Obstacles: the 20 bush hexes hold hidden obstacle tiles shuffled for a Farm (5 Major, 15 Minor). Reveal all of them at the start of the first round, once the Fugitives are placed. The blank tiles are Minor obstacles.",
     "Pursuer setup: a Chaser starts on the red fox hex facing the middle of the board.")))

veg_rows = "".join(f"<tr><td>{n}</td><td>{c}</td><td>{p}</td><td>{'fur' if p == 1 else 'mouth'}</td></tr>" for n, c, p in [("Lettuce", 2, 2), ("Squash", 2, 2), ("Eggplant", 1, 3), ("Tomato", 1, 3), ("Onion (small)", 2, 1), ("Strawberries", 2, 1)])
pages.append(page(J, "s5", "Scene 5: In the Garden",
  P("Nearing the garden, Yaupon warns them to be quick. A cat and a dog are often about, and the humans most dangerous of all. The garden is fenced, so they must find a way in, grab the best vegetables they can, get back out through the fence, and run with their food by whichever exit looks safest. They are not to stop and fight the cat or dog if they value their lives, but they must not drop the food either: the warren needs it.") +
  H("For the GM", 3) +
  UL(f"Open the {link('scene', 'sc-farm', 'Farm Battleboard')}. Ten vegetables lie face down (hidden tiles) on garden hexes, no more than one per hex. You may move them anywhere in the garden; they need not match the pictures.",
     "Half the rabbits enter by the left exit arrow and half by the right, moving in initiative order. Yaupon stays off the board.",
     "A rabbit moving onto a vegetable's hex turns it face up (reveal the tile). It may pick it up, which ends its turn, or leave it and keep moving if it has MP left.",
     f"Farm creatures: each round after the first rabbit moves next to the garden fence, roll 1d6; on a 1 a farm creature appears (1 or 2 while the dog is barking). Then roll on {link('table', 't-farm', 'Farm Creature')}: 1-2 Cat, 3 Dog, 4 Girl, 5 Boy, 6 Housewife. The {link('macro', 'm-farm', 'Farm creature check')} macro does both rolls.",
     f"The {link('actor', 'a-cat', 'Cat')} hops out of the pickup truck and chases the nearest rabbit. The {link('actor', 'a-dog', 'Dog')} comes out of the doghouse and approaches but does not attack; its loud barking raises the chance of another arrival to 1-2. The {link('actor', 'a-girl', 'Girl')} or {link('actor', 'a-boy', 'Boy')} comes out of the building and runs after a rabbit to catch it. The {link('actor', 'a-housewife', 'Housewife')} comes out of the building and chases the nearest rabbit with a broom, doing 1 point of damage each round.",
     "Their tokens wait hidden on the board where they appear: reveal the one rolled.",
     "The scene ends when every rabbit has left by an exit. Each rabbit that escapes with food gets AP equal to the points of the food it carried out.") +
  H("The vegetables", 3) +
  "<table><tr><th>Vegetable</th><th>Count</th><th>Points</th><th>Carried in</th></tr>" + veg_rows + "</table>" +
  P("1-point items are small enough to tuck into the fur; 2-point and larger items must be carried in the mouth.") +
  H("The Farm Battleboard (key)", 3) +
  UL("The garden's woven wire fence (red lines) cannot be climbed or bitten through and is buried half a meter deep. Its southern edge is a stone wall.",
     "The doghouse on the northern edge, next to #1, costs +1 MP to enter.",
     "Rabbits can go under the pickup truck's bed; getting into the bed takes Jump or Climb (mark it with a canopy token).",
     "Red dashed line around a tree hex: +1 MP to enter the trunk hex. Climbing a tree needs Climb ability; the yellow bird marks where it can be climbed from the ground.",
     "Exits are only at the two blue arrows.")))

pages.append(page(J, "s6", "Scene 6: The Trap",
  P("Yaupon congratulates them on the raid and takes a different way home, avoiding the dachshund and the frozen stream. Cutting through a stretch of woods, he suddenly stops them: there is a hazard here, he will not say what, and they must investigate carefully and make it safe if they find it.") +
  H("For the GM", 3) +
  UL(f"Open the {link('scene', 'sc-pine', 'Pine Forest Battleboard')} and run the Trap Snapper mini-game with a <strong>live trap</strong>.",
     "Placed as hidden tiles: the bait (carrots) in the trap hex, and a dark hidden marker on the trap's second hex, its only entrance (the &quot;shaded hex&quot;). Decoy clue tiles (stick, length of vine, glint of metal, disturbed earth) are hidden near the other numbered hexes. Move them if you like.",
     "Rabbits must put down any food they carry in the mouth to have full use of it. Make sure all dropped food is picked up again before leaving.",
     "If a rabbit is caught, Yaupon tells the others it is up to them to get it out.",
     "When the mini-game ends: 1 AP to each rabbit, and 1 more to the rabbit who disarms the trap.") +
  H("Live trap (rulebook p.74, quick reference p.182)", 3) +
  UL("The trap fills the bait hex and one adjacent hex, which is the only way into the bait hex. The only clue is the bait (a carrot or other prized food) in the trap hex. Concealment DV 2, disarm DV 4.",
     "Entering the bait hex springs the trap. Kicking the trap from any adjacent hex except the bait hex and the shaded hex disarms it. Kicking the bait from the shaded hex also springs it.",
     "A caught rabbit takes no damage, but in this cold it risks hypothermia: a CON check (DV 6) each hour in the trap, the DV rising by 1 each hour.") +
  H("Trap Snapper (rulebook p.75)", 3) +
  UL("Rabbits start at either exit arrow. A turn is a move, then one action.",
     "Move 0 to 6 hexes whatever the SPD Rating, following the board's terrain costs but ignoring facing. Entering a hex with a hidden clue turns it face up (to make it easier, also turn up clues next to the rabbit). A real clue stays face up; a decoy is removed. Bait found: 1 victory point.",
     "Actions: kick dirt into an adjacent hex; poke a stick into an adjacent hex; throw a rock into an adjacent hex; chew vine in this or an adjacent hex; kick an object in an adjacent hex; pull an object in an adjacent hex; jump onto an object in an adjacent hex (moving there); or Post, which turns up all clues one or two hexes away.",
     "Tripping the trap ends the game for that rabbit. Disarming it ends the game; a quick disarm earns a time bonus (1-3 turns +3 VP, 4-6 +2, 7-9 +1).",
     "In this adventure the reward is the AP above; victory points matter only if you play it as a contest.")))

pages.append(page(J, "s7", "Scene 7: Back Home",
  P("At home, have the warren congratulate the party, and Yaupon encourage anyone who did less well. Players assign any AP they have not spent, with advice if they ask.",
    "The adventure can be run again for new characters joining a campaign, even for a single new player. It also works with non-rabbit characters, though it was written for rabbits. Any of the mini-games can be replayed for fun.")))

pages.append(page(J, "yaupon", "Yaupon",
  P("A Storyteller of the warren and the kits' guide on their first trip. He has made the garden run many times. He tells stories of heroic rabbits, keeps a close eye on the young ones and steps in only when they are in real trouble. He carries a woven bag with two prepared Redberries.",
    "The adventure gives no statistics for Yaupon. His sheet has the system's starting values; fill them in if he needs to roll.")))

journals = [{"_id": did(J), "name": "The Garden Raid", "folder": None, "pages": pages, "flags": {MID: {"source": "The Garden Raid (Frog God Games, 2018), restated"}}}]
for i, p in enumerate(journals[0]["pages"]): p["sort"] = (i + 1) * 100000

# ================================================================== ACTORS
def creature(key, src_name, name, img, extra_note="", hidden_stats_note=""):
    src = next(c for c in SYS if c["name"] == src_name)
    a = copy.deepcopy(src)
    a.pop("folder", None)
    a["_id"] = did(key); a["name"] = name; a["img"] = img
    a["prototypeToken"] = {"name": name, "actorLink": False, "disposition": a["prototypeToken"]["disposition"],
                           "texture": {"src": img}, "width": 1, "height": 1, "displayBars": 30, "bar1": {"attribute": "hp"}}
    a["system"]["description"] += P(f"Uses the Bestiary's {src_name}." + (" " + extra_note if extra_note else ""))
    a["folder"] = "Creatures"
    return a

TOK = f"modules/{MID}/tokens"
actors = [
  creature("a-dachshund", "Dog, small (Terrier)", "Dachshund", f"{TOK}/creatures/small-dog.webp", "The adventure says to use the Small Dog (Terrier) for the farmer's dachshund."),
  creature("a-cat", "Farm Cat (Maine Coon)", "Cat", f"{TOK}/creatures/house-cat.webp", "The adventure says only &quot;a cat&quot;; the Farm Cat is used here. Swap in another cat if you prefer."),
  creature("a-dog", "Dog, medium (Border Collie)", "Dog", f"{TOK}/creatures/medium-dog.webp", "The adventure says only &quot;a dog&quot;, which approaches and barks but does not attack; the Medium Dog is used here."),
  creature("a-girl", "Girl", "Girl", "icons/svg/mystery-man.svg", "Runs after a rabbit to try to catch it."),
  creature("a-boy", "Boy", "Boy", "icons/svg/mystery-man.svg", "Runs after a rabbit to try to catch it."),
  creature("a-housewife", "Townie", "Housewife", "icons/svg/mystery-man.svg", "The Bestiary has no Housewife; the Townie is used for her statistics. She chases the nearest rabbit with a broom, doing 1 point of damage each round."),
]
for a in actors:
    if a["name"] in ("Girl", "Boy", "Housewife"): a["system"]["special"] = a["system"]["special"] or ""
redberry = next(h for h in HERBS if h["name"] == "Redberry")
yitems = [
  {**copy.deepcopy({k: v for k, v in redberry.items() if k != "folder"}), "_id": did("yi-redberry"), "system": {**redberry["system"], "prepared": True, "quantity": 2, "carried": "container"}},
  {"_id": did("yi-bag"), "name": "Woven bag", "type": "gear", "img": "icons/svg/item-bag.svg", "system": {"quantity": 1, "carried": "container", "kind": "container", "description": P("Yaupon's woven bag.")}},
]
yaupon = {"_id": did("a-yaupon"), "name": "Yaupon", "type": "character", "img": f"{TOK}/creatures/yaupon.webp", "folder": "Characters",
  "system": {"details": {"species": "rabbit", "biography": P("Storyteller of the warren and the kits' guide on the garden raid.", f"See {link('journal', J, 'Yaupon', 'yaupon')}. The adventure gives no statistics for him.")}, "profession": "storyteller"},
  "items": yitems,
  "prototypeToken": {"name": "Yaupon", "actorLink": True, "disposition": 1, "texture": {"src": f"{TOK}/creatures/yaupon.webp"}, "displayBars": 30, "bar1": {"attribute": "hp"}}}
actors.insert(0, yaupon)

# ================================================================== ITEMS (vegetables)
VEG = [("lettuce", "Lettuce", 2), ("squash", "Squash", 2), ("eggplant", "Eggplant", 3), ("tomato", "Tomato", 3), ("onion", "Small onion", 1), ("strawberries", "Strawberries", 1)]
items = []
for key, name, pts in VEG:
    items.append({"_id": did("i-" + key), "name": name, "type": "gear", "img": f"modules/{MID}/tiles/{key}.webp", "folder": "Garden food",
      "system": {"quantity": 1, "carried": "fur" if pts == 1 else "mouth", "kind": "food",
                 "description": P(f"Garden Raid food worth <strong>{pts}</strong> point{'s' if pts > 1 else ''}: a rabbit that escapes the garden with it earns {pts} AP.",
                                  "Small enough to tuck into the fur." if pts == 1 else "Too large for the fur: it must be carried in the mouth.")}})
items.append({"_id": did("i-carrot-bait"), "name": "Carrots (trap bait)", "type": "gear", "img": f"modules/{MID}/tiles/carrots.webp", "folder": "Garden food",
  "system": {"quantity": 1, "carried": "mouth", "kind": "food", "description": P("Bait in the live trap of Scene 6. Prized food.")}})

# ================================================================== TABLE + MACRO
tables = [{"_id": did("t-farm"), "name": "Garden Raid: Farm Creature", "formula": "1d6", "replacement": True, "displayRoll": True,
  "description": "Roll when a farm creature appears (Scene 5).",
  "results": [
    {"_id": did("tr-cat"), "type": "document", "documentUuid": f"Actor.{did('a-cat')}", "name": "Cat", "description": "Hops out of the pickup truck and chases the nearest rabbit.", "img": f"{TOK}/creatures/house-cat.webp", "weight": 2, "range": [1, 2], "drawn": False},
    {"_id": did("tr-dog"), "type": "document", "documentUuid": f"Actor.{did('a-dog')}", "name": "Dog", "description": "Comes out of the doghouse, approaches without attacking and barks: a creature now appears on 1-2.", "img": f"{TOK}/creatures/medium-dog.webp", "weight": 1, "range": [3, 3], "drawn": False},
    {"_id": did("tr-girl"), "type": "document", "documentUuid": f"Actor.{did('a-girl')}", "name": "Girl", "description": "Comes from the building and runs after a rabbit to catch it.", "img": "icons/svg/mystery-man.svg", "weight": 1, "range": [4, 4], "drawn": False},
    {"_id": did("tr-boy"), "type": "document", "documentUuid": f"Actor.{did('a-boy')}", "name": "Boy", "description": "Comes from the building and runs after a rabbit to catch it.", "img": "icons/svg/mystery-man.svg", "weight": 1, "range": [5, 5], "drawn": False},
    {"_id": did("tr-hw"), "type": "document", "documentUuid": f"Actor.{did('a-housewife')}", "name": "Housewife", "description": "Comes from the building and chases the nearest rabbit with a broom: 1 damage each round.", "img": "icons/svg/mystery-man.svg", "weight": 1, "range": [6, 6], "drawn": False},
  ]}]
macro_cmd = f"""// The Garden Raid, Scene 5: does a farm creature appear this round?
const barking = await foundry.applications.api.DialogV2.confirm({{ window: {{ title: "Farm creature check" }}, content: "<p>Is the dog barking? (A creature then appears on 1-2 instead of 1.)</p>", rejectClose: false }});
const roll = await new Roll("1d6").evaluate();
const appears = roll.total <= (barking ? 2 : 1);
await roll.toMessage({{ flavor: `Farm creature check${{barking ? " (dog barking)" : ""}}: ${{appears ? "something appears!" : "nothing appears"}}`, whisper: ChatMessage.getWhisperRecipients("GM") }});
if (appears) {{
  const table = game.tables.get("{did('t-farm')}");
  if (table) await table.draw({{ rollMode: "gmroll" }});
}}"""
macros = [{"_id": did("m-farm"), "name": "Garden Raid: Farm creature check", "type": "script", "img": "icons/svg/dice-target.svg", "command": macro_cmd, "scope": "global"}]

# ================================================================== SCENES
META = json.load(open("/home/claude/gr/meta.json"))
def scene(key, name, mapfile, S, notes=(), tiles=(), tokens=(), drawings=(), nav=1, folder="The Garden Raid"):
    m = META[mapfile]
    return {"_id": did(key), "name": name, "folder": None, "navigation": True, "navOrder": nav, "navName": "",
      "width": m["width"], "height": m["height"], "padding": 0, "backgroundColor": "#2a3b24",
      "levels": [{"_id": did(key + ":lvl"), "name": "Board", "sort": 0, "background": {"src": f"modules/{MID}/maps/{mapfile}.webp"}}],
      "initialLevel": did(key + ":lvl"),
      "grid": {"type": 2, "size": S, "distance": 1, "units": "hex", "style": "solidLines", "thickness": 1, "color": "#000000", "alpha": 0.0},
      "tokenVision": False, "fog": {"exploration": False},
      "environment": {"globalLight": {"enabled": True}, "darknessLevel": 0},
      "notes": list(notes), "tiles": list(tiles), "tokens": list(tokens), "drawings": list(drawings),
      "flags": {MID: {"source": "Bunnies & Burrows Battleboards; grid aligned to the printed hexes"}}}

def tile(key, img, r, c, S, hidden=True, scale=0.62):
    x, y = center(r, c, S); w = S * scale
    return {"_id": did(key), "texture": {"src": f"modules/{MID}/tiles/{img}.webp"}, "x": round(x - w / 2), "y": round(y - w / 2), "width": round(w), "height": round(w), "hidden": hidden, "sort": 10}
def note(key, jpage, label, r, c, S, icon="icons/svg/book.svg"):
    x, y = center(r, c, S)
    return {"_id": did(key), "entryId": did(J), "pageId": did(J + ":" + jpage), "x": round(x), "y": round(y), "text": label, "fontSize": 32, "iconSize": 64, "texture": {"src": icon, "tint": "#ffd24a"}, "textAnchor": 1, "global": False}
def token(key, akey, name, img, r, c, S, hidden=False, disp=-1, rotation=0):
    x, y = center(r, c, S); sy = S * 2 / math.sqrt(3)
    return {"_id": did(key), "name": name, "actorId": did(akey), "actorLink": False, "texture": {"src": img}, "width": 1, "height": 1,
            "x": round(x - S / 2), "y": round(y - sy / 2), "hidden": hidden, "disposition": disp, "rotation": rotation, "displayBars": 30, "bar1": {"attribute": "hp"}, "displayName": 30}
def hexdraw(key, r, c, S, text, hidden=True):
    x, y = center(r, c, S); R = S / math.sqrt(3) * 0.92
    pts = []
    for a in range(-90, 270, 60):
        pts += [R + R * math.cos(math.radians(a)), R + R * math.sin(math.radians(a))]
    return {"_id": did(key), "shape": {"type": "p", "width": round(2 * R), "height": round(2 * R), "points": [round(v, 1) for v in pts]},
            "x": round(x - R), "y": round(y - R), "fillType": 1, "fillColor": "#000000", "fillAlpha": 0.45, "strokeWidth": 4, "strokeColor": "#ff4040",
            "text": text, "fontSize": 28, "textColor": "#ffffff", "hidden": hidden}

S = 250
rng = random.Random(1979)
# --- Orchard: Herb Scramble markers
orch_tiles = []
ring = neighbors(5, 3)
for i, (r, c) in enumerate(ring): orch_tiles.append(tile(f"o-clear{i}", "herb-clear", r, c, S))
for i, (r, c) in enumerate([(2, 7), (2, 8), (3, 8), (4, 8)]): orch_tiles.append(tile(f"o-cloudy{i}", "herb-cloudy", r, c, S))
for i, (r, c) in enumerate([(7, 7), (7, 8)]): orch_tiles.append(tile(f"o-murky{i}", "herb-murky", r, c, S))
orch_tiles.append(tile("o-dense", "herb-dense", 1, 1, S))
# sanity: cloudy string and murky pair connected
assert (3, 8) in neighbors(2, 8) and (4, 8) in neighbors(3, 8) and (7, 8) in neighbors(7, 7)

# --- Farm: vegetables in the garden, farm creatures where they appear
garden = [(4, 4), (4, 5), (4, 6), (4, 7), (4, 8), (5, 4), (5, 5), (5, 6), (5, 7), (6, 4), (6, 5), (6, 6), (6, 7), (6, 8), (7, 4), (7, 5), (7, 6), (7, 7), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8)]
vegs = ["lettuce", "lettuce", "squash", "squash", "eggplant", "tomato", "onion", "onion", "strawberries", "strawberries"]
spots = rng.sample(garden, len(vegs))
farm_tiles = [tile(f"f-veg{i}", v, r, c, S) for i, (v, (r, c)) in enumerate(zip(vegs, spots))]
farm_tokens = [
  token("f-cat", "a-cat", "Cat", f"{TOK}/creatures/house-cat.webp", 1, 9, S, hidden=True),
  token("f-dog", "a-dog", "Dog", f"{TOK}/creatures/medium-dog.webp", 0, 5, S, hidden=True, disp=0),
  token("f-girl", "a-girl", "Girl", "icons/svg/mystery-man.svg", 0, 1, S, hidden=True, disp=0),
  token("f-boy", "a-boy", "Boy", "icons/svg/mystery-man.svg", 0, 2, S, hidden=True, disp=0),
  token("f-hw", "a-housewife", "Housewife", "icons/svg/mystery-man.svg", 0, 3, S, hidden=True),
]

# --- Pursuit board
PS = 150
obst = [(1, 5), (2, 3), (2, 10), (2, 17), (3, 14), (4, 5), (4, 12), (4, 19), (6, 7), (6, 14), (8, 9), (9, 6), (9, 13), (10, 4), (10, 11), (10, 18), (11, 15), (12, 6), (13, 3), (13, 10)]
majors = rng.sample(["obstacle-barrel", "obstacle-log", "obstacle-rock", "obstacle-car", "obstacle-brush-rock", "obstacle-snag", "obstacle-tree", "obstacle-stump"], 5)
kinds = majors + ["obstacle-minor"] * 15; rng.shuffle(kinds)
pur_tiles = [tile(f"p-ob{i}", k, r, c, PS, scale=0.66) for i, (k, (r, c)) in enumerate(zip(kinds, obst))]
pur_tokens = [token("p-dach", "a-dachshund", "Dachshund", f"{TOK}/creatures/small-dog.webp", 7, 21, PS)]

# --- Pine forest: live trap
pine_tiles = [tile("t-bait", "carrots", 6, 4, S),
  tile("t-d1", "stick", 4, 1, S), tile("t-d2", "length-of-vine", 2, 5, S), tile("t-d3", "glint-of-metal", 5, 7, S),
  tile("t-d4", "disturbed-earth", 3, 9, S), tile("t-d5", "length-of-vine", 1, 2, S)]
pine_draw = [hexdraw("t-shade", 6, 3, S, "Trap entrance (shaded hex)")]
assert (6, 3) in neighbors(6, 4)

scenes = [
  scene("sc-ice", "Garden Raid 2: The Frozen Stream (Ice Crack)", "ice-crack", 150, nav=1,
        notes=[note("n-ice", "s2", "Scene 2: Ice Crack", 0, 1, 150)]),
  scene("sc-orchard", "Garden Raid 3: Finding Herbs (Orchard)", "orchard", S, nav=2, tiles=orch_tiles,
        notes=[note("n-orch", "s3", "Scene 3: Herb Scramble", 9, 5, S)]),
  scene("sc-pursuit", "Garden Raid 4: The Scary Dog (Pursuit Board)", "pursuit-board", PS, nav=3, tiles=pur_tiles, tokens=pur_tokens,
        notes=[note("n-pur", "s4", "Scene 4: Fox & Rabbit", 0, 1, PS)]),
  scene("sc-farm", "Garden Raid 5: In the Garden (Farm)", "farm", S, nav=4, tiles=farm_tiles, tokens=farm_tokens,
        notes=[note("n-farm", "s5", "Scene 5: The Garden", 3, 6, S)]),
  scene("sc-pine", "Garden Raid 6: The Trap (Pine Forest)", "pine-forest", S, nav=5, tiles=pine_tiles, drawings=pine_draw,
        notes=[note("n-pine", "s6", "Scene 6: Trap Snapper", 8, 5, S)]),
]

OUTD = os.path.join(ROOT, "data")
for n, d in [("journals", journals), ("actors", actors), ("items", items), ("tables", tables), ("macros", macros), ("scenes", scenes)]:
    json.dump(d, open(os.path.join(OUTD, n + ".json"), "w"), indent=1, ensure_ascii=False)
print({n: len(d) for n, d in [("journals", journals), ("actors", actors), ("items", items), ("tables", tables), ("macros", macros), ("scenes", scenes)]})
