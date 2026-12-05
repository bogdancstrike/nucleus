import { ArrowLeftOutlined, ArrowRightOutlined } from "@ant-design/icons";
import { Button, Space, Typography } from "antd";
import { Link } from "react-router-dom";

import { useCommands } from "@/commands/CommandContext";

import { AiPreview } from "./AiPreview";
import { LivePreviewFrame } from "./previews";
import { hasTour, type GuideStop } from "./stops";

const { Text } = Typography;

/**
 * One stop of the tour: what the feature does, when to use it, an example,
 * what to try, any example answers, and the ways on.
 */
export function StopDetail({ stop, index, count, nextTitle, hidden, onBack, onNext }: {
  stop: GuideStop;
  index: number;
  count: number;
  /** The next stop's title, or `undefined` on the last one. */
  nextTitle: string | undefined;
  hidden: number;
  onBack: () => void;
  onNext: () => void;
}) {
  const { setOpen } = useCommands();
  return (
    <section className="nx-ob-stop" aria-labelledby="guide-stop-title" data-testid="guide-current">
      <Text type="secondary" className="nx-ob-eyebrow">{stop.area} · stop {index + 1} of {count}</Text>
      <h2 id="guide-stop-title" data-testid="guide-stop-title">{stop.title}</h2>
      <p>{stop.why}</p>
      <dl className="nx-ob-facts">
        <div>
          <dt>When to use it</dt>
          <dd data-testid="guide-when">{stop.when}</dd>
        </div>
        <div>
          <dt>For example</dt>
          <dd data-testid="guide-example">{stop.example}</dd>
        </div>
      </dl>
      <span className="nx-ob-try-title">Try this</span>
      <ul className="nx-ob-try">
        {stop.tryThis.map((line) => <li key={line}>{line}</li>)}
      </ul>
      {stop.answers && <AiPreview key={stop.key} keys={stop.answers} />}
      {stop.preview && <LivePreviewFrame key={stop.key} name={stop.preview} />}
      <Space wrap className="nx-ob-stop-actions">
        {stop.action === "palette" ? (
          <Button type="primary" onClick={() => setOpen(true)} data-testid="guide-open-palette">Open the palette</Button>
        ) : (
          <Link to={stop.to}><Button type="primary" data-testid="guide-open">Open {stop.title.toLowerCase()}</Button></Link>
        )}
        {hasTour(stop) && <Link to={`${stop.to}?tour=1`} data-testid="guide-page-tour"><Button>Take its page tour</Button></Link>}
      </Space>
      <div className="nx-ob-stop-nav">
        <Button icon={<ArrowLeftOutlined />} disabled={index === 0} onClick={onBack} data-testid="guide-back">Back</Button>
        {nextTitle === undefined ? (
          <Text type="secondary" data-testid="guide-done">That is the tour — every page also has its own under Help.</Text>
        ) : (
          <Button type="primary" ghost onClick={onNext} data-testid="guide-next">Next: {nextTitle} <ArrowRightOutlined /></Button>
        )}
      </div>
      {hidden > 0 && (
        <Text type="secondary" className="nx-ob-hidden" data-testid="guide-hidden">
          {hidden} {hidden === 1 ? "stop is" : "stops are"} left out: your role cannot open {hidden === 1 ? "that page" : "those pages"}, or it is switched off.
        </Text>
      )}
    </section>
  );
}
