"use client"

import * as maplibregl from "maplibre-gl"
import type { ExpressionSpecification, GeoJSONSource } from "maplibre-gl"
import { useEffect, useRef, useState } from "react"
import { SCORE_STOPS } from "@/lib/format"

// Worker disalin ke public/ oleh scripts/copy-maplibre-worker.mjs.
if (typeof window !== "undefined") maplibregl.setWorkerUrl("/maplibre/maplibre-gl-worker.mjs")

export const MAP_STYLE = process.env.NEXT_PUBLIC_MAP_STYLE ?? "https://tiles.openfreemap.org/styles/positron"

/** Zoom tempat heatmap berpindah dari res 8 ke res 9. */
const RES9_FROM_ZOOM = 13.5

const EMPTY: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: [] }

const scoreColor: ExpressionSpecification = [
  "interpolate",
  ["linear"],
  ["get", "score"],
  ...SCORE_STOPS.flatMap(([s, c]) => [s, c]),
] as unknown as ExpressionSpecification

export interface MapMarker {
  id: string
  lat: number
  lon: number
  text: string
}

interface Props {
  bbox: [number, number, number, number]
  attribution: string
  heat8?: GeoJSON.FeatureCollection
  heat9?: GeoJSON.FeatureCollection
  heatOpacity: number
  catchment?: GeoJSON.Geometry | null
  points?: { lat: number; lon: number; name: string | null }[]
  selected?: { lat: number; lon: number } | null
  markers?: MapMarker[]
  flyTo?: { lat: number; lon: number; zoom?: number; key: number } | null
  onClick?: (lat: number, lon: number) => void
  hoverHeat?: boolean
}

export function MapView(props: Props) {
  const el = useRef<HTMLDivElement>(null)
  const map = useRef<maplibregl.Map | null>(null)
  const selectedMarker = useRef<maplibregl.Marker | null>(null)
  const numbered = useRef<maplibregl.Marker[]>([])
  const popup = useRef<maplibregl.Popup | null>(null)
  const attribution = useRef<maplibregl.AttributionControl | null>(null)
  const onClick = useRef(props.onClick)
  const hoverHeat = useRef(props.hoverHeat)
  const [ready, setReady] = useState(false)

  onClick.current = props.onClick
  hoverHeat.current = props.hoverHeat

  // Inisialisasi peta sekali.
  useEffect(() => {
    if (!el.current) return
    const [w, s, e, n] = props.bbox
    const padX = (e - w) * 0.6
    const padY = (n - s) * 0.6
    const m = new maplibregl.Map({
      container: el.current,
      style: MAP_STYLE,
      bounds: [w, s, e, n],
      fitBoundsOptions: { padding: 24 },
      maxBounds: [w - padX, s - padY, e + padX, n + padY],
      attributionControl: false,
    })
    m.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right")
    m.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left")
    popup.current = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 8 })

    m.on("load", () => {
      for (const [id, minzoom, maxzoom] of [
        ["heat8", 0, RES9_FROM_ZOOM],
        ["heat9", RES9_FROM_ZOOM, 24],
      ] as const) {
        m.addSource(id, { type: "geojson", data: EMPTY })
        m.addLayer({
          id: `${id}-fill`,
          type: "fill",
          source: id,
          minzoom,
          maxzoom,
          paint: { "fill-color": scoreColor, "fill-opacity": 0.6 },
        })
        m.addLayer({
          id: `${id}-line`,
          type: "line",
          source: id,
          minzoom,
          maxzoom,
          paint: { "line-color": "#ffffff", "line-width": 0.5, "line-opacity": 0.6 },
        })
      }
      m.addSource("catchment", { type: "geojson", data: EMPTY })
      m.addLayer({
        id: "catchment-fill",
        type: "fill",
        source: "catchment",
        paint: { "fill-color": "#1d4ed8", "fill-opacity": 0.08 },
      })
      m.addLayer({
        id: "catchment-line",
        type: "line",
        source: "catchment",
        paint: { "line-color": "#1d4ed8", "line-width": 2, "line-dasharray": [2, 1] },
      })
      m.addSource("points", { type: "geojson", data: EMPTY })
      m.addLayer({
        id: "points",
        type: "circle",
        source: "points",
        paint: {
          "circle-radius": 5,
          "circle-color": "#dc2626",
          "circle-stroke-color": "#ffffff",
          "circle-stroke-width": 1.5,
        },
      })
      setReady(true)
    })

    m.on("click", (ev) => onClick.current?.(ev.lngLat.lat, ev.lngLat.lng))

    const heatLayers = ["heat8-fill", "heat9-fill"]
    m.on("mousemove", (ev) => {
      const pts = m.getLayer("points") ? m.queryRenderedFeatures(ev.point, { layers: ["points"] }) : []
      if (pts.length) {
        m.getCanvas().style.cursor = "default"
        popup.current!.setLngLat(ev.lngLat).setText(String(pts[0].properties?.name ?? "Tanpa nama")).addTo(m)
        return
      }
      const f = hoverHeat.current && m.getLayer("heat8-fill")
        ? m.queryRenderedFeatures(ev.point, { layers: heatLayers })[0]
        : undefined
      m.getCanvas().style.cursor = onClick.current ? "crosshair" : ""
      if (f) {
        const p = f.properties as { score: number; label: string; sel_anak?: number }
        popup.current!
          .setLngLat(ev.lngLat)
          .setHTML(`<strong>${p.score}</strong> · ${p.label}`)
          .addTo(m)
      } else {
        popup.current!.remove()
      }
    })
    m.on("mouseout", () => popup.current?.remove())

    map.current = m
    return () => {
      m.remove()
      map.current = null
      attribution.current = null
    }
    // Peta dibuat ulang hanya bila kota (bbox) berganti.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [props.bbox.join(",")])

  // Atribusi sumber data datang dari API setelah peta dibuat, jadi kontrolnya dipasang ulang bila berubah.
  useEffect(() => {
    const m = map.current
    if (!m) return
    if (attribution.current) m.removeControl(attribution.current)
    attribution.current = new maplibregl.AttributionControl({ compact: true, customAttribution: props.attribution })
    m.addControl(attribution.current, "bottom-right")
    // Mode ringkas dibuka terbuka secara bawaan; tutup supaya tidak menutupi peta (klik ikon "i" untuk membuka).
    requestAnimationFrame(() =>
      m.getContainer().querySelector(".maplibregl-ctrl-attrib")?.classList.remove("maplibregl-compact-show"),
    )
  }, [props.attribution, props.bbox.join(",")])

  const setData = (id: string, data: GeoJSON.FeatureCollection | GeoJSON.Geometry) =>
    (map.current?.getSource(id) as GeoJSONSource | undefined)?.setData(data)

  useEffect(() => {
    if (ready) setData("heat8", props.heat8 ?? EMPTY)
  }, [ready, props.heat8])
  useEffect(() => {
    if (ready) setData("heat9", props.heat9 ?? EMPTY)
  }, [ready, props.heat9])

  useEffect(() => {
    if (!ready || !map.current) return
    for (const id of ["heat8-fill", "heat9-fill"]) map.current.setPaintProperty(id, "fill-opacity", props.heatOpacity)
    for (const id of ["heat8-line", "heat9-line"])
      map.current.setPaintProperty(id, "line-opacity", props.heatOpacity > 0.4 ? 0.6 : 0)
  }, [ready, props.heatOpacity])

  useEffect(() => {
    if (!ready) return
    setData("catchment", props.catchment ? { type: "Feature", geometry: props.catchment, properties: {} } as never : EMPTY)
  }, [ready, props.catchment])

  useEffect(() => {
    if (!ready) return
    setData("points", {
      type: "FeatureCollection",
      features: (props.points ?? []).map((p) => ({
        type: "Feature",
        geometry: { type: "Point", coordinates: [p.lon, p.lat] },
        properties: { name: p.name },
      })),
    })
  }, [ready, props.points])

  useEffect(() => {
    const m = map.current
    if (!m) return
    selectedMarker.current?.remove()
    selectedMarker.current = null
    if (props.selected) {
      selectedMarker.current = new maplibregl.Marker({ color: "#1d4ed8" })
        .setLngLat([props.selected.lon, props.selected.lat])
        .addTo(m)
    }
  }, [props.selected])

  useEffect(() => {
    const m = map.current
    if (!m) return
    numbered.current.forEach((mk) => mk.remove())
    numbered.current = (props.markers ?? []).map((mk) => {
      const node = document.createElement("div")
      node.className =
        "flex h-7 w-7 items-center justify-center rounded-full border-2 border-white bg-blue-700 text-xs font-semibold text-white shadow"
      node.textContent = mk.text
      return new maplibregl.Marker({ element: node }).setLngLat([mk.lon, mk.lat]).addTo(m)
    })
  }, [props.markers])

  useEffect(() => {
    if (props.flyTo && map.current) {
      map.current.flyTo({ center: [props.flyTo.lon, props.flyTo.lat], zoom: props.flyTo.zoom ?? 14.5 })
    }
  }, [props.flyTo])

  return <div ref={el} className="h-full w-full" data-testid="map" />
}
