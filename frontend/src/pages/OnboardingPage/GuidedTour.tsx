import { ArrowLeftOutlined, ArrowRightOutlined, CheckOutlined, CompassOutlined } from "@ant-design/icons";
import { Button, Card, Progress, Select, Skeleton, Space, Typography } from "antd";
import { useEffect } from "react";
import { Link } from "react-router-dom";

import { useCommands } from "@/commands/CommandContext";
import { EmptyState } from "@/framework";

import { AiPreview } from "./AiPreview";
import { hasTour } from "./stops";
import type { useGuide } from "./useGuide";

const { Text } = Typography;

/**
 * The guided tour of Nucleus: a rail of stops (a picker on a phone), the
 * current stop with why it matters and what to try, and the way on — open the
 * page, take that page's own tour, or the next stop.
 */
export function GuidedTour({ guide }: { guide: ReturnType<typeof useGuide> }) {
  const { loading, available, hidden, stop, index, seen, go, next, previous, markSeen, reset } = guide;
  const { setOpen } = useCommands();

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
      extra={seen.size > 0 && <Button type="text" size="small" onClick={reset} data-testid="guide-restart">Start over</Button>}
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

        <section className="nx-ob-stop" aria-labelledby="guide-stop-title" data-testid="guide-current">
          <Text type="secondary" className="nx-ob-eyebrow">{stop.area} · stop {index + 1} of {available.length}</Text>
          <h2 id="guide-stop-title">{stop.title}</h2>
          <p>{stop.why}</p>
          <ul className="nx-ob-try">
            {stop.tryThis.map((line) => <li key={line}>{line}</li>)}
          </ul>
          {stop.preview === "ai-answer" && <AiPreview />}
          <Space wrap className="nx-ob-stop-actions">
            {stop.action === "palette" ? (
              <Button type="primary" onClick={() => setOpen(true)} data-testid="guide-open-palette">Open the palette</Button>
            ) : (
              <Link to={stop.to}><Button type="primary" data-testid="guide-open">Open {stop.title.toLowerCase()}</Button></Link>
            )}
            {hasTour(stop) && <Link to={`${stop.to}?tour=1`} data-testid="guide-page-tour"><Button>Take its page tour</Button></Link>}
          </Space>
          <div className="nx-ob-stop-nav">
            <Button icon={<ArrowLeftOutlined />} disabled={index === 0} onClick={previous} data-testid="guide-back">Back</Button>
            {last ? (
              <Text type="secondary" data-testid="guide-done">That is the tour — every page also has its own under Help.</Text>
            ) : (
              <Button type="primary" ghost onClick={next} data-testid="guide-next">Next: {available[index + 1]!.title} <ArrowRightOutlined /></Button>
            )}
          </div>
          {hidden > 0 && (
            <Text type="secondary" className="nx-ob-hidden" data-testid="guide-hidden">
              {hidden} {hidden === 1 ? "stop is" : "stops are"} left out: your role cannot open {hidden === 1 ? "that page" : "those pages"}, or it is switched off.
            </Text>
          )}
        </section>
      </div>
    </Card>
  );
}
