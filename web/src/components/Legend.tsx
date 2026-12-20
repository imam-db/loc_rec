import { SCORE_STOPS } from "@/lib/format"

export function Legend({ low, high }: { low: number; high: number }) {
  const gradient = SCORE_STOPS.map(([s, c]) => `${c} ${s}%`).join(", ")
  return (
    <div data-testid="legend">
      <div className="h-3 rounded-full" style={{ background: `linear-gradient(to right, ${gradient})` }} />
      <div className="mt-1 flex justify-between text-xs text-stone-600">
        <span>0</span>
        <span>Rendah &lt; {low}</span>
        <span>Sedang</span>
        <span>Tinggi ≥ {high}</span>
        <span>100</span>
      </div>
      <p className="mt-1 text-xs text-stone-500">Skor relatif terhadap bagian lain kota yang sama.</p>
    </div>
  )
}
