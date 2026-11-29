export function parseCsv<T extends Record<string, string>>(text: string): T[] {
  const lines = text.trim().split(/\r?\n/)
  if (lines.length < 2) return []
  const split = (line: string) => {
    const cells: string[] = []; let cell = ''; let quoted = false
    for (let i = 0; i < line.length; i++) {
      const char = line[i]
      if (char === '"' && line[i + 1] === '"' && quoted) { cell += '"'; i++ }
      else if (char === '"') quoted = !quoted
      else if (char === ',' && !quoted) { cells.push(cell); cell = '' }
      else cell += char
    }
    cells.push(cell); return cells
  }
  const headers = split(lines[0])
  return lines.slice(1).map(line => Object.fromEntries(split(line).map((value, i) => [headers[i], value])) as T)
}
