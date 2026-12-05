/**
 * Example assistant answers for the tour, written here rather than asked of a
 * model: they cost no tokens, never change under a test, and are drawn by the
 * same `RichAnswer` the chat uses — so what the tour shows is what the
 * assistant does. Each is a short sentence and one ```openui-lang block.
 */

export type PreviewKey = "calculator" | "form" | "dashboard" | "places" | "charts" | "map";

const block = (intro: string, code: string, outro = "") =>
  `${intro}\n\n\`\`\`openui-lang\n${code.trim()}\n\`\`\`${outro ? `\n\n${outro}` : ""}`;

export const EXAMPLES: Record<PreviewKey, { label: string; question: string; text: string }> = {
  calculator: {
    label: "Calculator",
    question: "How many support agents do we need for next month’s ticket volume?",
    text: block("Drag the inputs — the answer is worked out in your browser as you go, without asking again.", `
root = Stack([inputs, results, meter, notes])
$tickets = 4200
$minutes = 12
$hours = 120
$target = 85
inputs = Card("Your assumptions", [Slider("Tickets per month", $tickets, 500, 20000, 100), Slider("Minutes per ticket", $minutes, 2, 60, 1, "min"), NumberField("Hours per agent", $hours, 40, 180, 5, "h"), Slider("Target utilisation", $target, 50, 100, 1, "%")])
load = $tickets * $minutes / 60
agents = @Ceil(load / ($hours * $target / 100))
results = Grid([Metric("Workload", load, "h", 0), Metric("Agents needed", agents, "", 0, agents > 12 ? "warning" : "success", "rounded up")], 2)
meter = Meter("Capacity used by 10 agents", load, 10 * $hours, "h")
notes = Accordion([{title: "How this is calculated", content: Text("Workload = tickets × minutes ÷ 60. Agents = workload ÷ (hours × utilisation), rounded up.", "muted")}])
`),
  },
  form: {
    label: "Form",
    question: "Draft a request for a new laptop for Mara.",
    text: block("Here is the request with what I already know filled in — check it and send.", `
root = Stack([f])
f = Form("laptop", [TextField("Requested for", "Mara Manager", null, {required: true, minLength: 2}), Choice("Model", ["14-inch", "16-inch", "Desktop"], "14-inch"), NumberField("Budget", 1800, 500, 5000, 50, "EUR", {required: true, min: 500}), DateField("Needed by", "2027-01-15"), TextArea("Why", "Current laptop is five years old and fails the security baseline."), Checkbox("Manager approval attached", null, {required: true})], "Send request", null, "New equipment request")
`),
  },
  dashboard: {
    label: "Dashboard",
    question: "Give me a sales dashboard for this quarter.",
    text: block("A dashboard for the quarter — switch the region and the numbers follow.", `
root = Stack([d])
$region = "All"
d = Dashboard("Sales this quarter", [Kpi("Revenue", 482300, "currency", 12.4), Kpi("Orders", 1240, "number", 6.1), Kpi("Win rate", 31, "percent", -2.3)], [LineChart("Revenue by month", ["Oct", "Nov", "Dec"], [{name: "This year", values: [151000, 162300, 169000]}, {name: "Last year", values: [139000, 140100, 150000]}], "currency"), DonutChart("Orders by channel", ["Web", "Partner", "Phone"], [{name: "Orders", values: [720, 310, 210]}]), Leaderboard("Top accounts", [{title: "Northwind DACH", value: 102000}, {title: "Halcyon", value: 88400}, {title: "Cobalt", value: 61000}], "currency"), Text("Showing: " + $region, "muted")], [Choice("Region", ["All", "EMEA", "Americas"], $region)], "Compared with the same quarter last year")
`),
  },
  places: {
    label: "Places",
    question: "Where are our European offices?",
    text: block("Three offices, each with a photo, then all of them on one map.", `
root = Stack([p])
p = Places("European offices", [{name: "Berlin", lat: 52.52, lon: 13.405, description: "Headquarters · 140 people", wiki: "Berlin"}, {name: "Lyon", lat: 45.764, lon: 4.8357, description: "Southern hub · 38 people", wiki: "Lyon"}, {name: "Rotterdam", lat: 51.9244, lon: 4.4777, description: "Logistics and returns · 52 people", wiki: "Rotterdam"}])
`),
  },
  charts: {
    label: "Charts",
    question: "How did orders do this quarter by channel?",
    text: block("Orders are up **12.5%** on last quarter, and the web channel is carrying the growth.", `
root = Stack([kpis, bars, mix, follow])
kpis = Grid([Kpi("Orders", 1240, "number", 12.5), Kpi("Revenue", 98000, "currency", 8.1), Kpi("Average order", 79, "currency", -3.9)], 3)
bars = BarChart("Orders by channel", ["Web", "Phone", "Partner"], [{name: "This quarter", values: [720, 310, 210]}, {name: "Last quarter", values: [590, 330, 182]}])
mix = Grid([FunnelChart("From visit to order", ["Visits", "Carts", "Checkouts", "Orders"], [{name: "Sessions", values: [18000, 4100, 1700, 1240]}]), Sparkline("Daily orders", [31, 36, 29, 44, 41, 47, 52], ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])], 2)
follow = FollowUps(["Why is phone down?", "Which partners grew most?"])
`),
  },
  map: {
    label: "Map",
    question: "Where are the late deliveries this week?",
    text: block("Late deliveries cluster around two hubs — Lyon carries half of them.", `
root = Stack([kpis, map, note])
kpis = Grid([Kpi("Late this week", 46, "number", 18), Kpi("On time", 91, "percent", -1.8)], 2)
map = Map("Late deliveries by hub", [{name: "Lyon · 23 late", lat: 45.764, lon: 4.8357}, {name: "Milan · 11 late", lat: 45.4642, lon: 9.19}, {name: "Rotterdam · 7 late", lat: 51.9244, lon: 4.4777}, {name: "Berlin · 5 late", lat: 52.52, lon: 13.405}])
note = Callout("warning", "Lyon needs a look", "Its carrier changed on Monday; late deliveries there tripled since.")
`),
  },
};

/** The original single example, kept for the places-and-chart summary on the first stop. */
export const EXAMPLE_ANSWER = EXAMPLES.charts.text;
