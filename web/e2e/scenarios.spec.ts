import { expect, test } from "@playwright/test"

// Pusat kota uji (lihat api/tests/fixture_city.py).
const CENTER = { lat: -8.65, lon: 115.22 }

test("S1: analisis titik dari tautan dan dari klik peta", async ({ page }) => {
  await page.goto(`/?kategori=kopi&lat=${CENTER.lat}&lon=${CENTER.lon}`)
  const panel = page.getByTestId("score-panel")
  await expect(panel.getByText("Rincian faktor")).toBeVisible()
  await expect(panel.getByText("Desa Uji, Kec Uji")).toBeVisible()
  await expect(panel.getByLabel(/^Skor \d+ dari 100$/)).toBeVisible()
  await expect(panel.getByText("Kejenuhan pasar")).toBeVisible()

  // Klik di tengah peta: titik baru tersimpan di URL dan dinilai.
  await page.goto("/?kategori=kopi")
  await expect(page.getByText("Belum ada titik yang dipilih.")).toBeVisible()
  const map = page.getByTestId("map")
  const box = (await map.boundingBox())!
  await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2)
  await expect(page).toHaveURL(/lat=-8\.\d+&lon=115\.\d+/)
  await expect(page.getByTestId("score-panel")).toBeVisible()
})

test("S1: titik di luar kota ditolak dengan pesan jelas", async ({ page }) => {
  await page.goto(`/?kategori=kopi&lat=${CENTER.lat + 0.2}&lon=${CENTER.lon}`)
  await expect(page.getByText(/berada di luar batas Kota Uji/)).toBeVisible()
})

test("S2: peta panas dengan legenda dan area teratas", async ({ page }) => {
  await page.goto("/?mode=panas&kategori=kopi")
  await expect(page.getByTestId("legend")).toBeVisible()
  const items = page.getByTestId("top-areas").getByRole("button")
  await expect(items.first()).toBeVisible()
  expect(await items.count()).toBeGreaterThan(1)
  await page.getByRole("button", { name: "Lihat rincian area teratas →" }).click()
  await expect(page.getByTestId("score-panel")).toBeVisible()
})

test("S3: multi-cabang menghasilkan cabang bernomor dan catatan", async ({ page }) => {
  await page.goto("/?mode=cabang&kategori=minimarket")
  await expect(page.getByText(/diduga kurang dari kenyataan/)).toBeVisible()
  await page.getByLabel("Jumlah cabang").fill("3")
  await page.getByLabel("Jarak minimum (km)").fill("0.5")
  await page.getByRole("button", { name: "Cari lokasi cabang" }).click()
  const result = page.getByTestId("branch-result")
  await expect(result.getByText(/tidak dijamin optimal/)).toBeVisible()
  expect(await result.getByRole("listitem").count()).toBeGreaterThanOrEqual(1)
})

test("halaman tentang memuat bobot, sumber, dan lisensi", async ({ page }) => {
  await page.goto("/tentang")
  await expect(page.getByRole("heading", { name: "Sumber data dan lisensi" })).toBeVisible()
  await expect(page.getByText("Sumber uji")).toBeVisible()
  await expect(page.getByRole("cell", { name: /Kedai kopi/ })).toBeVisible()
})
