import { Card, Skeleton } from "antd";

import { WorldMap } from "@/components/maps/WorldMap";
import { EmptyState } from "@/components/EmptyState";

import { formatNumber } from "@/lib/formats";

import type { MapsPageData } from "../useMapsPage";

const MAP_HEIGHT = 460;

/** The map itself, and what it leaves out. */
export function MapCard({ page }: { page: MapsPageData }) {
  const { chosen, places, openCity, askCountry, focus, answer, reads, unplaced } = page;
  const caption = (
    <figcaption>
      Drag to pan, scroll to zoom. Click a country or a city to open the records there — or read
      the same figures in the tables below.
    </figcaption>
  );
  return (
    <Card size="small" className="nu-block" data-testid="world-map">
      {places.isLoading && !answer ? (
        // The map's own height and caption, held while the places load: a
        // shorter placeholder grew into the map and pushed the tables and the
        // place list down beneath it.
        <figure className="nu-map" style={{ margin: 0 }} aria-busy>
          <div style={{ height: MAP_HEIGHT, overflow: "hidden" }}>
            <Skeleton active paragraph={{ rows: 10 }} />
          </div>
          {/* The map's note line (see `WorldMap`), then the caption. */}
          <p className="nu-map-note" aria-hidden>
            {"\u00a0"}
          </p>
          {caption}
        </figure>
      ) : !answer || answer.points.length === 0 ? (
        <EmptyState
          compact
          title={`No ${chosen?.label.toLowerCase() ?? "records"} in this period could be placed`}
        />
      ) : (
        <figure className="nu-map" style={{ margin: 0 }}>
          {/* A canvas has no text and no tab stop. Rather than pretend
              otherwise, the picture names what it shows and points at the
              tables underneath, which carry the same numbers as rows a
              screen reader and a keyboard can both reach (§54, §55). */}
          <div
            role="img"
            aria-label={`${answer.dataset_label} by place: ${answer.points
              .slice(0, 5)
              .map((point) => `${point.city} ${reads(point.value)}`)
              .join(", ")}${answer.points.length > 5 ? ", and more" : ""}`}
          >
            <WorldMap
              height={MAP_HEIGHT}
              points={answer.points}
              countries={answer.countries}
              unit={answer.metric.label}
              onSelectCity={openCity}
              onSelectCountry={askCountry}
              focus={focus}
            />
          </div>
          {caption}
          {/* What the picture leaves out, said on the picture and arriving
              with it — as a banner between the map and the tables it landed
              after them and pushed the tables down. */}
          {unplaced > 0 && (
            <p className="nu-map-note" data-testid="map-unplaced">
              {formatNumber(unplaced)} of {formatNumber(answer.total)} could not be placed: they
              name somewhere the gazetteer does not know, or no place at all. They are counted in
              the total and drawn nowhere — so the map and the tables agree about how many records
              there are.
            </p>
          )}
        </figure>
      )}
    </Card>
  );
}
