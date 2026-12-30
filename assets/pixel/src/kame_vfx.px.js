// Kamehameha pixel VFX authored with claude-pxl (pxl-pixel-art skill)
pal({
  k: "#141020",
  d: "#1d4ed8",
  b: "#38bdf8",
  c: "#bae6fd",
  w: "#ffffff",
  y: "#fde047",
  g: "#fbbf24",
  r: "#475569",
  R: "#334155",
  s: "#94a3b8",
})
ramps("kdbcw", "kRrs")

// 1. Glowing Kamehameha Charge Orb (24x24) with pxl glow()
sprite("kame_orb", { w: 24, h: 24 },
  circ(12, 12, 8, "d"),
  circ(12, 12, 6, "b"),
  circ(12, 12, 4, "c"),
  circ(12, 12, 2, "w"),
  hline(2, 12, 20, "c"),
  vline(12, 2, 20, "c"),
  hline(5, 12, 14, "w"),
  vline(12, 5, 14, "w"),
  glow("wc", { r: 4, strength: 0.55 })
)

// 2. Kamehameha Muzzle Energy Flare (32x32)
sprite("kame_flare", { w: 32, h: 32 },
  poly([2, 16, 14, 4, 30, 10, 22, 16, 30, 22, 14, 28], "d"),
  poly([4, 16, 14, 7, 27, 12, 19, 16, 27, 20, 14, 25], "b"),
  poly([6, 16, 14, 10, 22, 14, 17, 16, 22, 18, 14, 22], "c"),
  circ(10, 16, 4, "w"),
  glow("wc", { r: 3, strength: 0.5 })
)

// 3. Levitating ground debris rocks (8x8)
sprite("rock_a", { outline: "k" }, `
  ..ss..
  .srrR.
  srrrRR
  rrrrRR
  .RRRR.`)

sprite("rock_b", { outline: "k" }, `
  .ss.
  srrR
  rRRR`)
