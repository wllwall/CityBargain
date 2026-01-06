export const formatValidRange = (start: string, end: string) => {
  return `${start} 至 ${end}`
}

export const nowDateTime = () => {
  const d = new Date()
  const pad = (n: number) => `${n}`.padStart(2, '0')
  const y = d.getFullYear()
  const m = pad(d.getMonth() + 1)
  const day = pad(d.getDate())
  const h = pad(d.getHours())
  const min = pad(d.getMinutes())
  return `${y}-${m}-${day} ${h}:${min}`
}

