/** Narrative components: notes, plans, quotes and the follow-up chips that ask the next question. */
import { defineComponent, useTriggerAction } from "@openuidev/react-lang";
import { z } from "zod/v4";

import { Node, tone } from "./node";

export const prose = [
  defineComponent({
    name: "Callout", description: "A highlighted note: info, success, warning or danger.",
    props: z.object({ tone, title: z.string(), text: z.string() }),
    component: ({ props }) => <Node raw={{ type: "callout", ...props }} />,
  }),
  defineComponent({
    name: "Steps", description: "A recommended plan; status is done, current or todo.",
    props: z.object({ title: z.string(), items: z.array(z.object({ title: z.string(), text: z.string().optional(), status: z.enum(["done", "current", "todo"]).optional() })) }),
    component: ({ props }) => <Node raw={{ type: "steps", title: props.title, data: { items: props.items } }} />,
  }),
  defineComponent({
    name: "Quote", description: "One sentence worth pulling out, with an optional source.",
    props: z.object({ text: z.string(), source: z.string().optional() }),
    component: ({ props }) => <Node raw={{ type: "quote", text: props.text, title: props.source }} />,
  }),
  defineComponent({
    name: "FollowUps", description: "2-4 short follow-up questions the user can click to ask next.",
    props: z.object({ questions: z.array(z.string()) }),
    component: function FollowUps({ props }) {
      const ask = useTriggerAction();
      return (
        <div className="nx-genui-followups" data-testid="genui-followups">
          {props.questions.slice(0, 4).map((question) => (
            <button key={question} type="button" className="nx-genui-chip" onClick={() => void ask(question)}>{question}</button>
          ))}
        </div>
      );
    },
  }),
];
