import { useLayoutEffect, useRef, useState, type ReactNode } from "react";

import "@/styles/onboarding.css";

/**
 * A page region drawn at the width it has on a desk, then scaled to fit the
 * stop — so a preview looks like the page rather than a squeezed copy of it.
 * Inert: a preview is to look at; the page is one click away.
 */
const PHONE_DESIGN = 760;

export function PreviewStage({ width = 1080, maxHeight = 460, children }: { width?: number; maxHeight?: number; children: ReactNode }) {
  const outer = useRef<HTMLDivElement>(null);
  const inner = useRef<HTMLDivElement>(null);
  const [fit, setFit] = useState({ scale: 1, height: 0, design: width });
  useLayoutEffect(() => {
    const box = outer.current;
    const page = inner.current;
    if (!box || !page) return;
    page.setAttribute("inert", "");
    const measure = () => {
      // On a phone the page is drawn at a tablet's width instead, so it is not shrunk past reading.
      const design = box.clientWidth && box.clientWidth < 560 ? Math.min(width, PHONE_DESIGN) : width;
      const scale = box.clientWidth ? Math.min(1, box.clientWidth / design) : 1;
      setFit({ scale, height: page.scrollHeight * scale, design });
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(box);
    observer.observe(page);
    return () => observer.disconnect();
  }, [width]);
  return (
    <div ref={outer} className="nx-ob-stage" style={{ height: fit.height ? Math.min(fit.height, maxHeight) : undefined }}>
      <div ref={inner} className="nx-ob-stage-page" style={{ width: fit.design, transform: `scale(${fit.scale})` }} aria-hidden="true">
        {children}
      </div>
    </div>
  );
}
