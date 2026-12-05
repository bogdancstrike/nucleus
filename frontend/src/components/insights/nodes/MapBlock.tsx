import { formatValue, type MapNode } from "../spec";
import { PlaceMap } from "./PlaceMap";

/**
 * The `map` node: pins numbered by rank (largest first, as the server sorts
 * them), and beside the map the top places with their values — a map alone
 * cannot be read for "how much". Records with no known city are counted,
 * never silently dropped.
 */
export function MapBlock({ node }: { node: MapNode }) {
  const label = (value: number | null) => `${formatValue(value, node.format, true)}${node.measure ? ` · ${node.measure.toLowerCase()}` : ""}`;
  if (!node.points.length) return <p className="nx-in-empty">Nothing to place on the map.</p>;
  return (
    <div className="nx-in-mapview" data-testid="insight-map">
      <PlaceMap pins={node.points.map((p) => ({ name: p.name, lat: p.lat, lon: p.lon,
        description: [p.subtitle, p.value !== null ? label(p.value) : ""].filter(Boolean).join(" · ") }))} height={300} />
      <ol className="nx-in-map-list">
        {node.points.slice(0, 8).map((p, i) => (
          <li key={`${p.name}-${i}`}>
            <span className="nx-in-map-rank">{i + 1}</span>
            <span className="nx-in-map-name">{p.name}{p.subtitle && <small>{p.subtitle}</small>}</span>
            {p.value !== null && <strong>{formatValue(p.value, node.format, true)}</strong>}
          </li>
        ))}
        {node.unplaced > 0 && <li className="nx-in-map-unplaced">{node.unplaced.toLocaleString()} without a known city</li>}
      </ol>
    </div>
  );
}
