# How much evidence should an AI assistant read?

**Elias Springer · AI product experiment · December 2026**

An email assistant has to find a fact, cite the source and know when to stop searching. I tested whether giving it fewer emails at each step could lower cost without losing answers.

**I chose five emails per search and up to three searches.** On 25 benchmark questions, this configuration answered all 25 correctly under the course grader, up from 24 with ten emails. Both configurations used 39 model calls. The smaller context reduced estimated inference cost by 62.5%.

## The decision

My release criteria were at least 24 correct answers, a reference citation match for every correct answer and zero incorrect responses among questions the assistant attempted. Among configurations that cleared those thresholds, I wanted the lowest cost. I preferred an explicit “I don’t know” to an unsupported guess.

| Configuration | Emails per search | Search limit | Direct questions | Multi-hop questions | No answer | Estimated cost per 1M questions |
|---|---:|---:|---:|---:|---:|---:|
| A | 10 | 1 | 12/12 | 0/13 | 13 | $599 |
| B · baseline | 10 | 3 | 12/12 | 12/13 | 1 | $1,145 |
| **C · selected** | **5** | **3** | **12/12** | **13/13** | **0** | **$430** |
| D | 3 | 3 | 12/12 | 12/13 | 1 | $255 |

**Why choose C over D?** D also cleared my original thresholds and would win on cost alone. I chose to prioritize coverage after seeing the results. D saved an estimated $175 per million questions but left one additional question unanswered. If that four-point gap held at scale, the savings would be less than half a cent per additional unanswered question. I would retest both before committing to a deployment.

## How the system works

I built a BM25 keyword index over 26,278 emails. The first search uses the original question. The model can answer, request a focused follow-up search or abstain. Python enforces the search limit, removes duplicate emails and checks that cited IDs came from the retrieved evidence.

The most useful follow-up searches can hinge on a single name. For example, a project email may identify a supplier contact, while a separate email from that person contains the delivery location and never mentions the project. A second search can connect the two.

## What the headline score hid

Two earlier versions both scored 24/25. They missed different questions. In one trace, the model repeated the same search instruction twice and the parser stopped. I added recovery for identical decisions. In another trace, the correct invoice amount appeared alongside conflicting search and answer instructions. The application rejected both actions.

That distinction changed how I evaluated failures. I tracked whether the right email was retrieved, whether the model proposed a supported answer and whether the application could safely interpret the response.

## What the experiment establishes

- **Search budget mattered.** With ten emails per search, allowing follow-up searches moved multi-hop performance from 0/13 to 12/13.
- **Call count alone was a poor cost metric.** B and C used the same number of calls. C processed about 64% fewer estimated input tokens.
- **The result needs replication.** One question moves accuracy by four points. I used these same questions during development. The next test would repeat C and D on unseen questions, including unanswerable cases, and have reviewers check whether each citation actually supports the answer.

## Method and attribution

Independent study using [Stanford CS329Z Assignment 1](https://github.com/cs329z/assignment1-harness). Stanford supplied the starter infrastructure, dataset and grading tests. I used Codex to implement and debug the pipeline and built a four-configuration evaluation around the course task. The model was GPT-6 Luna via OpenRouter.

The grader checks accepted answer text and overlap with a reference email ID. Those checks do not establish full factual accuracy. Costs use a common uncached estimate based on visible text at roughly four characters per token, excluding hidden reasoning and infrastructure. The baseline reused cached responses. Actual incremental experiment spend was about $0.044. See [aggregate results](results.csv) for measured and estimated values.

This public case study omits email contents, answer keys, traces, credentials and assignment solutions.

## Try the decision yourself

Run these commands from the repository folder with Python 3. No packages, credentials or API calls are required.

```bash
python3 compare.py --min-correct 24
python3 compare.py --min-correct 25
```

The first command selects D. The second selects C. Both require a reference citation match for every correct answer and zero incorrect nonempty answers. Add `--questions 100000` to change the projected volume. The script analyzes the saved aggregate results. It does not rerun the original model evaluation.
