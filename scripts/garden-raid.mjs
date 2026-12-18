/**
 * The Garden Raid for Bunnies & Burrows: imports the adventure (journal, actors, items, table, macro, scenes) into the world.
 * Documents keep fixed ids so links, the table and scene tokens work; re-importing replaces them.
 */
const MID = "bnb-garden-raid";
const DATA_VERSION = "1";
const ROOT = "The Garden Raid";

async function json(f) { return (await fetch(`modules/${MID}/data/${f}`)).json(); }

async function folderFor(type, name, parent = null) {
  const found = game.folders.find(f => f.type === type && f.name === name && (f.folder?.id ?? null) === (parent?.id ?? null));
  return found ?? Folder.create({ name, type, folder: parent?.id ?? null, sorting: "m", color: "#4f8a3f" });
}

async function place(cls, type, docs) {
  if (!docs.length) return;
  const root = await folderFor(type, ROOT);
  const cache = new Map();
  const out = [];
  for (const d of docs) {
    let folder = root;
    if (d.folder) {
      if (!cache.has(d.folder)) cache.set(d.folder, await folderFor(type, d.folder, root));
      folder = cache.get(d.folder);
    }
    out.push({ ...d, folder: folder.id });
  }
  const coll = game.collections.get(cls.documentName);
  const old = out.map(d => d._id).filter(id => coll.get(id));
  if (old.length) await cls.deleteDocuments(old);
  for (let i = 0; i < out.length; i += 50) await cls.createDocuments(out.slice(i, i + 50), { keepId: true });
}

async function importAdventure({ confirm = true } = {}) {
  if (!game.user.isGM) return;
  if (game.system.id !== "bunnies-burrows") return ui.notifications.warn("The Garden Raid needs the Bunnies & Burrows system.");
  if (confirm) {
    const ok = await foundry.applications.api.DialogV2.confirm({ window: { title: "Import The Garden Raid" },
      content: "<p>Import The Garden Raid into this world: the adventure journal, 7 actors, 7 items, a roll table, a macro and 5 scenes?</p><p class=\"hint\">Re-importing replaces the module's own documents (your edits to them are lost); nothing else is touched.</p>",
      rejectClose: false });
    if (!ok) { await game.settings.set(MID, "dataVersion", DATA_VERSION); return; }
  }
  ui.notifications.info("The Garden Raid: importing...");
  const [journals, actors, items, tables, macros, scenes] = await Promise.all(["journals.json", "actors.json", "items.json", "tables.json", "macros.json", "scenes.json"].map(json));
  await place(JournalEntry, "JournalEntry", journals);
  await place(Item, "Item", items);
  await place(Actor, "Actor", actors);
  await place(RollTable, "RollTable", tables);
  await place(Macro, "Macro", macros);
  await place(Scene, "Scene", scenes);
  for (const s of scenes) {
    const sc = game.scenes.get(s._id);
    if (!sc) continue;
    // Make sure the board image ended up on the scene's level (Foundry V14 Scene Levels)
    try {
      const src = s.levels?.[0]?.background?.src;
      const lv = sc.levels?.contents?.[0];
      if (src && !lv) await sc.createEmbeddedDocuments("Level", s.levels, { keepId: true });
      else if (src && lv && lv.background?.src !== src) await lv.update({ "background.src": src });
    } catch (e) { console.warn(`${MID} | level background`, e); }
    try { const t = await sc.createThumbnail(); await sc.update({ thumb: t.thumb }); } catch (e) { console.warn(`${MID} | thumbnail`, e); }
  }
  await game.settings.set(MID, "dataVersion", DATA_VERSION);
  ui.notifications.info("The Garden Raid is ready: see The Garden Raid folders in Journal, Actors, Items, Tables, Macros and Scenes.");
}

Hooks.once("init", () => {
  game.settings.register(MID, "dataVersion", { scope: "world", config: false, type: String, default: "" });
  game.settings.registerMenu(MID, "import", { name: "The Garden Raid", label: "Import (or re-import) the adventure", icon: "fa-solid fa-carrot",
    type: class extends foundry.applications.api.ApplicationV2 { render() { importAdventure(); return this; } }, restricted: true });
  game.gardenRaid = { importAdventure };
});

Hooks.once("ready", () => {
  if (game.user.isGM && game.settings.get(MID, "dataVersion") !== DATA_VERSION) importAdventure();
});
