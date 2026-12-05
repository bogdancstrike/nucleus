/** What every registry-backed generative component shares: the Tone type and drawing one insight node. */
import { z } from "zod/v4";

import { Block } from "@/components/insights/InsightView";
import { parseNode } from "@/components/insights/spec";

export const tone = z.enum(["info", "success", "warning", "danger"]);

/** Draw one registry node from the model's props, through the same cleaning as a saved insight. */
export function Node({ raw }: { raw: Record<string, unknown> }) {
  const node = parseNode({ width: "full", ...raw });
  if (!node || node.type === "section") return null;
  return <div className="nx-genui-node"><Block node={node} compact /></div>;
}
