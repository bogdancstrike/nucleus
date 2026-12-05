import { CheckOutlined, CompassOutlined } from "@ant-design/icons";
import { Button, Card, Progress, Select, Skeleton, Typography } from "antd";
import { useEffect } from "react";
import { EmptyState } from "@/framework";

import { StopDetail } from "./StopDetail";
import type { useGuide } from "./useGuide";

const { Text } = Typography;

/**
 * The guided tour of Nucleus: a rail of stops (a picker on a phone), the
 * current stop (`StopDetail`) with what it does, when to use it, an example and
 * the way on — open the page, take that page's own tour, or the next stop.
 */
export function GuidedTour({ guide }: { guide: ReturnType<typeof useGuide> }) {
  const { loading, available, hidden, stop, index, seen, go, next, previous, markSeen, reset } = guide;

  // Reaching the last stop counts it as seen; the others are counted as the reader moves on.
  const last = index === available.length - 1;
  useEffect(() => {
    if (stop && last) markSeen(stop.key);
  }, [stop, last, markSeen]);

  // Until the profile is in, every permission reads as missing: wait rather than show a tour of one stop.
  if (loading) {
    return (
      <Card size="small" data-testid="guided-tour-loading">
        <Skeleton active paragraph={{ rows: 6 }} />
      </Card>
    );
  }
  if (!stop) {
    return (
      <Card size="small" data-testid="guided-tour">
        <EmptyState compact title="Nothing to tour for your role yet" hint="An administrator can widen what your role may open." />
      </Card>
    );
  }

  const percent = Math.round((seen.size / available.length) * 100);
  return (
    <Card size="small" className="nx-ob-tourcard" data-testid="guided-tour"
      title={<span className="nx-ob-progress-title"><CompassOutlined /> A tour of Nucleus
        <Progress percent={percent} size="small" strokeColor="var(--nu-accent)" className="nx-ob-bar" aria-label={`${seen.size} of ${available.length} stops seen`} />
        <Text type="secondary">{seen.size} of {available.length} seen</Text>
      </span>}
      extra={seen.size > 0 && <Button type="text" onClick={reset} data-testid="guide-restart">Start over</Button>}
    >
      <div className="nx-ob-guide-body">
        <nav className="nx-ob-rail" aria-label="Tour stops">
          <ol>
            {available.map((item, at) => (
              <li key={item.key}>
                <button type="button" aria-current={at === index ? "step" : undefined} onClick={() => go(at)} data-testid={`guide-stop-${item.key}`}>
                  <span className="nx-ob-rail-mark" aria-hidden="true">{seen.has(item.key) ? <CheckOutlined /> : at + 1}</span>
                  <span>{item.title}</span>
                </button>
              </li>
            ))}
          </ol>
        </nav>
        <Select className="nx-ob-rail-pick" aria-label="Tour stop" value={stop.key} onChange={(key: string) => go(available.findIndex((item) => item.key === key))}
          options={available.map((item, at) => ({ value: item.key, label: `${at + 1}. ${item.title}` }))} />

        <StopDetail stop={stop} index={index} count={available.length} nextTitle={available[index + 1]?.title} hidden={hidden} onBack={previous} onNext={next} />
      </div>
    </Card>
  );
}
