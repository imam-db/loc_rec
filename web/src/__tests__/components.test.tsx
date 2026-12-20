import { cleanup, fireEvent, render, screen, within } from "@testing-library/react"
import { afterEach, describe, expect, it, vi } from "vitest"
import { BranchForm } from "@/components/BranchForm"
import { Legend } from "@/components/Legend"
import { ScorePanel } from "@/components/ScorePanel"
import { scoreColor } from "@/lib/format"
import { branches, score } from "./fixtures"

afterEach(cleanup)

describe("ScorePanel", () => {
  it("menampilkan skor, label, area, dan kelengkapan data", () => {
    render(<ScorePanel result={score} categoryLabel="Kedai kopi" />)
    expect(screen.getByLabelText("Skor 77 dari 100")).toHaveProperty("textContent", "77")
    expect(screen.getByText("Prospek tinggi")).toBeTruthy()
    expect(screen.getByText("Desa Uji, Kec Uji")).toBeTruthy()
    expect(screen.getByText(/Kelengkapan data: rendah/)).toBeTruthy()
    expect(screen.getByText(/area tangkapan ±600 m/)).toBeTruthy()
  })

  it("menampilkan lima faktor dengan kontribusi dan bobot", () => {
    render(<ScorePanel result={score} categoryLabel="Kedai kopi" />)
    for (const name of ["Populasi", "Kejenuhan pasar", "Aktivitas", "Pembangkit keramaian", "Akses jalan"]) {
      expect(screen.getByText(name)).toBeTruthy()
    }
    expect(screen.getByText(/12 kompetitor/)).toBeTruthy()
    expect(screen.getByText("+22,4")).toBeTruthy()
  })

  it("mengurutkan kompetitor dan memberi nama pengganti", () => {
    render(<ScorePanel result={score} categoryLabel="Kedai kopi" />)
    expect(screen.getByText("Kopi Satu")).toBeTruthy()
    expect(screen.getByText("Tanpa nama")).toBeTruthy()
    expect(screen.getByText("180 m")).toBeTruthy()
  })

  it("memberi pesan bila tidak ada kompetitor", () => {
    render(<ScorePanel result={{ ...score, kompetitor_terdekat: [] }} categoryLabel="Kedai kopi" />)
    expect(screen.getByText(/Tidak ada kompetitor/)).toBeTruthy()
  })
})

describe("Legend", () => {
  it("memakai ambang label dari API", () => {
    render(<Legend low={35} high={75} />)
    expect(screen.getByText("Rendah < 35")).toBeTruthy()
    expect(screen.getByText("Tinggi ≥ 75")).toBeTruthy()
  })
})

describe("scoreColor", () => {
  it("berganti warna tegas di batas label", () => {
    expect(scoreColor(39)).not.toBe(scoreColor(40))
    expect(scoreColor(69)).not.toBe(scoreColor(70))
    expect(scoreColor(0)).toBe("#e7e5e4")
    expect(scoreColor(100)).toBe("#0f766e")
  })
})

describe("BranchForm", () => {
  it("mengirim jumlah cabang dan jarak minimum", () => {
    const onSubmit = vi.fn()
    render(<BranchForm onSubmit={onSubmit} pending={false} onPick={() => {}} />)
    fireEvent.change(screen.getByLabelText("Jumlah cabang"), { target: { value: "3" } })
    fireEvent.change(screen.getByLabelText("Jarak minimum (km)"), { target: { value: "2.5" } })
    fireEvent.click(screen.getByRole("button", { name: "Cari lokasi cabang" }))
    expect(onSubmit).toHaveBeenCalledWith(3, 2.5)
  })

  it("menonaktifkan tombol saat menghitung", () => {
    render(<BranchForm onSubmit={() => {}} pending onPick={() => {}} />)
    expect(screen.getByRole("button", { name: "Menghitung…" })).toHaveProperty("disabled", true)
  })

  it("menampilkan hasil, penalti berbagi pasar, dan catatan", () => {
    const onPick = vi.fn()
    render(<BranchForm onSubmit={() => {}} pending={false} result={branches} onPick={onPick} />)
    const list = within(screen.getByTestId("branch-result"))
    expect(list.getByText("Dauh Puri")).toBeTruthy()
    expect(list.getByText("Tanpa nama desa")).toBeTruthy()
    expect(list.getByText(/skor awal 74, turun karena berbagi pasar/)).toBeTruthy()
    expect(list.getByText(/kurang dari yang diminta/)).toBeTruthy()
    fireEvent.click(list.getByText("Dauh Puri"))
    expect(onPick).toHaveBeenCalledWith(-8.65, 115.22)
  })
})
