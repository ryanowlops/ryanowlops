// Extra Dragon Ball props authored with claude-pxl
pal({
  k: "#141020",
  r: "#ef4444",
  R: "#b91c1c",
  h: "#fca5a5",
  y: "#fde047",
  g: "#f59e0b",
  d: "#b45309",
  w: "#fffbeb",
  o: "#ff6b1a",
})

// 1. Red Power Pole (Nyoibo) with golden end-caps (48x8)
sprite("power_pole", { w: 48, h: 8 },
  rect(1, 2, 46, 4, "k"),
  rect(2, 3, 44, 2, "R"),
  hline(2, 3, 44, "r"),
  hline(6, 3, 36, "h"),
  rect(2, 2, 4, 4, "g"),
  rect(2, 2, 3, 2, "y"),
  rect(42, 2, 4, 4, "g"),
  rect(42, 2, 3, 2, "y")
)

// 2. Kame School Golden Emblem (20x20)
sprite("kame_badge", { w: 20, h: 20 },
  circ(10, 10, 9, "k"),
  circ(10, 10, 8, "g"),
  circ(10, 10, 7, "w"),
  circ(10, 10, 5, "o"),
  hline(7, 8, 6, "w"),
  vline(10, 7, 6, "w"),
  hline(8, 12, 4, "y")
)
