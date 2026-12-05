import type { MapBucket, MapPoint } from "@/api/maps";
import { PageHeader } from "@/components/PageHeader";
import { WorldMap } from "@/components/maps/WorldMap";

import { PreviewStage } from "./PreviewStage";

const point = (city: string, country: string, latitude: number, longitude: number, value: number): MapPoint => ({
  city, country, map_name: country, region: "EU", region_name: "Europe", latitude, longitude, rows: value, value,
});
const POINTS: MapPoint[] = [
  point("Berlin", "Germany", 52.52, 13.405, 140),
  point("Lyon", "France", 45.764, 4.8357, 38),
  point("Rotterdam", "Netherlands", 51.9244, 4.4777, 52),
  point("Milan", "Italy", 45.4642, 9.19, 61),
  point("New York", "United States", 40.7128, -74.006, 88),
  point("São Paulo", "Brazil", -23.55, -46.633, 24),
];
const COUNTRIES: MapBucket[] = POINTS.map((p) => ({ name: p.country, rows: p.rows, value: p.value, cities: 1 }));

/** Maps: the real world map, records pinned by city and sized by what is measured. */
export default function WorldMapPreview() {
  return (
    <PreviewStage>
      <PageHeader title="Maps" subtitle="Devices by city · 403 placed in 6 cities" />
      <WorldMap points={POINTS} countries={COUNTRIES} unit="Devices" height={360} holdNoteLine={false} />
    </PreviewStage>
  );
}
