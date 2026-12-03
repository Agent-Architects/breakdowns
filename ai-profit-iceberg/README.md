# Who profits off of AI? The iceberg

You commented ICEBERG, so here's the full breakdown and primary sources behind the carousel.

**The short version.** Most people only see the AI app they pay for at the top. Underneath that subscription sits a five-layer stack (my framing): apps and workflows, models and tooling, cloud and data centers, chips and networking, and power and the grid. The economic question isn't "which single layer wins forever?" It's two competing forces: **at the top, who owns the customer? At the bottom, who controls scarce capacity?**

## The 5 layers, from the surface down

| Depth | Layer | How value moves here | What creates pricing power (or squeezes margins) |
|---|---|---|---|
| **01** | **Apps & workflows** | The customer pays the app for finished work. | Owning the customer relationship lets an app charge more if it reliably saves time, earns revenue, or reduces risk. |
| **02** | **Models & tooling** | Requests pass through a model API and evaluation/observability tooling. | Model providers sell inference, while infrastructure players integrate tooling upward (for example, CoreWeave's acquisition of Weights & Biases brings evaluation tools into its AI cloud). |
| **03** | **Cloud & data centers** | Clouds turn racks, cooling, and networking into rentable compute capacity. | Utilization makes or breaks economics. Idle hardware still costs money. |
| **04** | **Chips & networking** | Accelerators, high-speed interconnects, drivers, compilers, and frameworks determine real throughput. | Hardware performance plus the software stack around the chip decide how much useful work a data center actually gets out of each rack. |
| **05** | **Power & the grid** | Substations, generation, and utility interconnection queues sit at the floor of the stack. | Customers and chips can both be ready while a site still waits on a grid connection. Dependence on power doesn't automatically mean utilities earn the highest margins, because regulated pricing and capex differ from software or chips. |

## Why analysts disagree on where the margin lands

There isn't one universal winner across every cycle, and serious investors read the same stack differently:

- **The "scarce infrastructure captures margin" view:** When compute, accelerators, or grid connections are bottlenecked, providers controlling scarce capacity hold pricing power while undifferentiated model wrappers compete on price.
- **The "application layer captures margin" view:** As underlying models and compute commoditize over time, products that sit closest to real business workflows and own customer switching costs can capture durable gross margins.
- **Vertical integration blurs the lines:** Deals like CoreWeave acquiring Weights & Biases show companies combining raw infrastructure with developer and evaluation tooling instead of staying trapped in a single layer.

## What to look for if you're building in AI

When evaluating any AI product or business model, ask both questions from the final card:

1. **Top of the stack:** Do you own the customer relationship and deliver verifiable finished work, or are you a thin UI wrapper around a model API?
2. **Bottom of the stack:** What happens to your unit economics if inference prices drop 50%, or if capacity tightens?

## Primary sources

- **Power & grid demand:** [IEA, Key Questions on Energy and AI (Executive Summary)](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary)
- **Cloud + tooling integration:** [CoreWeave completes acquisition of Weights & Biases](https://coreweave.com/blog/coreweave-completes-acquisition-of-weights-biases)
- **Margin capture perspectives:** [Tomasz Tunguz, Who Captures the Most Margin in AI?](https://tomtunguz.com/who-captures-the-most-margin-in-ai/) and [RBC Wealth Management, The Commoditization of AI Models and Compute](https://www.rbcwealthmanagement.com/en-asia/insights/the-commoditization-of-ai-models-and-compute)

## Want more like this?

More breakdowns and the full lessons are inside my Skool community, **Agent Architects**: https://www.skool.com/agent-architects
