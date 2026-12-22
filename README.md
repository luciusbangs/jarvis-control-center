# BUILT FROM AN IPHONE
## The JARVIS Control Center
### A practical field guide for your own AI command center

**LOCAL FIRST • REAL AGENTS • VERIFIED STATUS**

We wanted a little of Tony Stark’s command center: a place to assign work, watch people plan, see real workers execute, and know what actually finished. We directed this build from an iPhone using ChatGPT. The phone was the control surface; connected tools, cloud workspaces, WordPress and Cloudflare performed computation and hosting. You do not need a server or a public website to begin.

**The big idea:** an animation is not evidence of work. A committed assignment, a fresh execution report and a verified result are three different things. Make them agree before making them beautiful.

This guide is an independent community reference, not an export of proprietary platform code. It includes a small working local state model, a real checksum worker, a narrow WordPress receipt adapter and a Cloudflare Scout example. The production integration and your own AI provider's actual agent interface require additional engineering and verification.

Version 1.2 | December 2026 | Independent project

<!-- PAGE -->
## 01 / Choose your first mission

Start with a harmless file checksum. The dashboard should show Scoping at assignment, then Working when computation begins, Checking when independently verifying the result, and Ready after verified completion. Very short work can end between two browser polls; the activity log must still record the entire lifecycle.

| Route | What you need | Best for |
|---|---|---|
| Local | Computer or private cloud workspace, Python 3 | Learning; no paid host |
| Local WordPress | Node.js, supported Docker runtime, wp-env | Developing the REST integration |
| Public hosted | WordPress with custom plugin/PHP support, HTTPS, optional Cloudflare | Access from your phone away from home |

**Build in order:** genuine assignments → protected writes → verified readback → watchdog → map and animations → failure tests → optional publication.

On an iPhone, use ChatGPT to coordinate work and open the dashboard in Safari. A computer or remote development workspace still runs the process. The address `localhost` on your phone means the phone itself, not your laptop. To access your computer's local development server from another device, use a private authenticated network or remote workspace. Do not expose an unauthenticated development server to the internet.

**Time and cost:** the local sample uses Python's standard library, no hosted service and no payment. Your AI provider, domain, hosting and monitoring may have separate costs. Start small. Don't buy a plan merely to reproduce an animation.

<!-- PAGE -->
## 02 / The assistant farm

| Role | Responsibility |
|---|---|
| **JARVIS** | Main assistant and orchestrator. Interprets requests, registers assignments, tracks dependencies, coordinates releases and verifies outcomes. Delegates by default. |
| **EDITH** | Planner. Receives the full available task and corrections privately; converts them into testable acceptance criteria; hands off to a real worker. Planning ends when handoff ends. |
| **FRIDAY** | Diagnostics and independent review. Investigates blockers, compares evidence, tests error paths and advises JARVIS. Does not invent progress or certify work they did not verify. |
| **ULTRON** | Dedicated watchdog. Checks current assignments, real activity, accepted receipts, timers and rendered status; requests missing reports, escalates or applies narrowly authorized reconciliations. |
| **W1–W25** | Twenty-five reusable numbered lanes in the reference architecture. One current assignment each. A descriptive task display name is separate from the lane identifier. |
| **W1S1–W1S5, etc.** | Actual child agents attached to a specific parent assignment. 125 possible child identifiers; six simultaneous child verification slots in this build, not guaranteed execution capacity. Only display children that exist. |

A prompt that names EDITH does not itself create an agent. Verify what your platform actually supports: separate agents, private planning, native task lifecycle hooks, concurrency and background execution. Never imply 25 simultaneous workers are available if your provider supports fewer.

**Handoff:** commit a safe named assignment first; EDITH scopes success; launch the actual worker; record verified start, progress, checking and stop; FRIDAY validates as needed; ULTRON detects missing or stale updates; JARVIS verifies delivery and closes the job. A slot can be reused only after its previous work and all required children are resolved.

<!-- PAGE -->
## 03 / Architecture: execution, authority, presentation

```text
 You / iPhone                  PRIVATE EXECUTION
       |                       EDITH · W1 · W2 · real children
       v                           |       |       |
     JARVIS ------ dispatch -------+       |       |
       |                                   v       v
       | scoped writes                 start / renew / stop
       v                                   |
  AUTHORITATIVE STATUS STORE <-------------+
  assignment bindings + receipts + history
       ^      |             |          ^
       |      |             v          |
    ULTRON    +----- Browser map ---- FRIDAY checks
   watchdog          + workstreams
```

**Execution:** the worker actually receives and performs a job. An adapter reports verified activity from the worker or an authorized orchestrator observes it.

**Authority:** the backend maintains the current assignment generation, lifecycle phase, verified checklist counts, actual work lease, child bindings and append-only activity history. Authenticated exact-generation writes prevent an old report from touching a reused lane.

**Presentation:** the browser reads accepted revision-bound state; it renders the labels and animations. It cannot infer work from cosmetic motion or cached progress.

Our hosted architecture used WordPress as the authoritative checkpoint (`/wp-json/jarvis/v1/checkpoint`) and verified receipt read (`/wp-json/jarvis/v1/heartbeat`). Cloudflare Workers `jarvis-ultron-scout` and `jarvis-control-reporter` implement distinct monitoring functions. Scout's Durable Object targets roughly two-second pulses and a two-minute cron rearm; the reporter has a minute schedule. Browser updates target two seconds. Those cadences are separate, not a strict end-to-end latency promise.

<!-- PAGE -->
## 04 / Copyable orchestration doctrine

Save the rules below as AGENTS.md in your own Git project. These are public-safe workflow instructions, not permissions or a guarantee of AI capabilities.

- JARVIS interprets the current request and delegates unless explicitly asked to work directly.
- EDITH privately receives the full available request and corrections; sets acceptance checks, hands off directly, and stops Planning after handoff.
- Before dispatch, commit a safe, descriptive named assignment with a new generation ID. Read back the exact Scope row. Before substantive work actions queue the current stage and next action. Do not recursively report the act of reporting.
- Report real start, renewal, stop, verification, blockers, release and completion. Queued, submitted and visible are distinct; confirm live readback.
- Board data is a sanitized projection: title, phase, verified counts, safe checklist labels and next step. Never publish private conversations, logs, credentials, personal details or raw evidence.
- Use genuinely distinct testable checks; target 100 when the task supports that level of granularity, fewer when narrow. Percentage = verified/total. Roll child progress into the parent once, never twice.
- Parent completion requires its required child work to be complete. Display actual children immediately, no placeholder agents.
- Human-only checks become Waiting on you. Keep verified progress intact, continue independent work, and never auto-handoff physical checks.
- Give active main workers a real 60-second review timer where supported. On expiry request a report; silence alone is not a blocker. Healthy computing and owner-only waits are not eligible for automatic reassignment.
- ULTRON compares authoritative state, exact bindings, accepted receipts and actual animation on each observable pulse. Resolve conflict with a fresh verified recheck; prefer the later independently verified result. Never write from stale or guessed evidence.
- Assignment shows Scoping immediately; real active work displays Working on the next fresh pulse. Working is blue; Checking uses the same active visual style and its own text. Work Unverified uses a slower lavender breathing pulse, not active neurons. Verified completion returns Ready without a redundant 100%. Preserve history.
- Test desktop and phone, verify release readback and keep changes narrowly scoped. Never conflate published with tested or an acknowledgment with actual completion.

<!-- PAGE -->
## 05 / State, proof and progress

| Phase / condition | Meaning | Visual behavior |
|---|---|---|
| Ready | Verified no work or completed assignment | Quiet, no redundant 100% |
| Scoping | Committed current assignment; plan or requirements | Teal-green, distinct from working |
| Working | Exact current positive execution observation | Blue, active neural animation |
| Checking | Actual verification/release activity | Blue active animation, Checking text |
| Waiting on you | Identified owner-only check | Subtle accent, not Working |
| Unverified | Missing, stale or conflicting evidence | Lavender / muted violet, slow breathing; static in reduced motion |
| Troubleshooting | Current explicit diagnostic case | Gold worker/child; assistants keep role colors |
| Complete | Required checks and children verified; actual stop | Log completion, release lane to Ready |

A workflow phase is not a native work lease. Our hosted experiment used a 45-second native lease, with shorter accepted watchdog proof. Renew only after actual active evidence; a disconnected browser is not proof that a worker stopped. One minute is a review timer, not a time lock on a Scoping animation.

```json
{
  "lane":"W1", "assignmentId":"checksum-001",
  "generation":"<unique-per-assignment>",
  "phase":"work", "title":"Checksum Validation",
  "revision":17, "verified":2, "total":3,
  "observedAt":"<UTC timestamp>",
  "leaseUntil":"<UTC timestamp>", "parentGeneration":null
}
```

Write with an exact lane, worker ID, task/generation, parent binding where applicable and expected revision or digest. Validate monotonic, bounded verified counts. Make the state and event commit atomic; replay of the same event is idempotent while contradictory or stale inputs conflict. Every panel should use the same accepted state. Do not keep an old Scoping highlight active when the current native work is verified or after it expires.

<!-- PAGE -->
## 06 / Build the local starter

Unzip the Git-ready starter or copy the source files from the appendices. The project folder is:

```text
jarvis-control-center/
  README.md             # this handbook
  AGENTS.md             # workflow template
  .gitignore
  local/
    server.py            # state server, loopback only
    index.html           # baseline read-only dashboard
    worker.py            # real checksum job
  wordpress/
    jarvis-scout-receipt.php
  cloudflare/
    scout/wrangler.toml
    scout/src/index.js
  tests/test_state.py    # deterministic state-model checks
```

Install Python 3. Open a terminal in the project directory. On Mac/Linux/WSL:

```sh
cd local
export JARVIS_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
python3 server.py
```

Use your own secret manager or a trusted private terminal to set the SAME private token in a second terminal. Use PowerShell's `$env:JARVIS_TOKEN` for Windows. Never send the token in chat or commit it to Git.

Open `http://127.0.0.1:8765/` on the same device. In the second terminal, run `python3 worker.py <path-to-a-small-test-file>` inside local/. The worker verifies the file's SHA-256 using two independent methods, reports real checks, stops and finishes. The exact event log should show reserve, start, progress, check, progress, stop and finish. A quick job might finish between browser polls.

Run `python3 tests/test_state.py` from the project root. This starter validates lifecycle transitions and exact generation, idempotence, revisions and expiry; it does not create AI agents. Connect actual agents through your platform's supported lifecycle events. Never expose this simple server outside loopback.

<!-- PAGE -->
## 07 / Design the control map

Once the simple dashboard is correct, build the experience around a central amber JARVIS neural orb. Position EDITH pink above and to the right, ULTRON red below and left, and FRIDAY as a clearly separate assistant. Give the assistants independent touch controls and consistent labels.

Keep recently active workers in a larger inner orbit; aim for an elegant spherical distribution at the same distance from the core. Move a selected outer node into view smoothly, preferring an idle inner slot, without ever changing its actual assignment identity. Draw real dependencies with curved paths of small data packets, not straight lines through the core.

- Assistants always visible in their own Workstreams group.
- Workers expanded by default. Show all active workers, even if more than six, then most recently active to fill six. Show more and a compact collapse chevron.
- Only reveal children that actually exist, using their exact parent generation.
- Apply status styles consistently across map, pills, details and accessibility labels. Scoping is teal, Working and Checking are active blue, Work Unverified breathes lavender on an approximately 5.6-second cycle with no active neurons. Ready is quiet. Checking retains its own label.
- Hover previews; tap/click pins a bottom-right card. Dismissal is predictable. Keyboard and touch controls remain usable. Do not force rotation against the user's drag.
- Activity log and ULTRON scouts collapsed by default; remember the user's preference. Use reduced-motion alternatives and labels, not color alone.
- Clear redundant 100% from Ready state while retaining completion history.

On an accepted pulse, render current authoritative state in one pass. Repaint on expiration and failure too. Use textContent for user-supplied names; never arbitrary HTML. Do not create a separate browser animation timer that defeats a new Working signal.

<!-- PAGE -->
## 08 / Optional WordPress deployment

1. Set up a separate local WordPress development environment with Node.js, supported Docker runtime and wp-env. In an actual plugin project with .wp-env.json, run `npm install -D @wordpress/env` then `npx wp-env start`. See the official guide in References.
2. Pick hosting that supports custom PHP or plugins. Porkbun is an example of a host/registrar; any compatible provider is fine. Confirm restrictions before purchasing. Establish HTTPS.
3. Use a dedicated plugin for state and REST endpoints. Register routes on rest_api_init and provide a permission_callback for each. Keep source in version control rather than editing live theme files without a rollback.
4. Make separate identities for the status writer and heartbeat writer. WordPress Application Passwords are scoped to a user, so enforce narrow action and allowed fields in the plugin. Use distinct, revocable least-privilege service accounts. No credentials in frontend HTML.
5. Implement the state contract on the next page. Start with W1 only and a benign test; do not test destructive paths on real assignments.
6. Create a dashboard page, such as /jarvis/, and enqueue versioned JS/CSS in a block or shortcode. Point the dashboard to its own REST endpoint. A private dashboard needs login, REST nonces and permission callbacks. Public read access must deliberately expose only sanitized data.
7. Backup files and state; test staging and desktop/mobile; publish the narrow change; confirm actual live asset and exact readback. Keep old artifacts for rollback.

The included WordPress plugin is deliberately a narrow receipt sample. It does NOT implement the entire checkpoint API. The main status adapter requires database, actual agent integration and concurrency tests; do not mistake the example for a hosted production system.

<!-- PAGE -->
## 09 / WordPress REST contract and recovery

| Route | Actor | Purpose |
|---|---|---|
| GET /wp-json/jarvis/v1/checkpoint | Authorized viewer | Committed rows, revision/hash, safe history and proof |
| POST /wp-json/jarvis/v1/checkpoint | Dedicated status writer | Exact assignment, lifecycle/checklist, native start/renew/stop and closeout |
| POST /wp-json/jarvis/v1/heartbeat | Dedicated Scout principal | One authenticated bounded receipt |
| GET /wp-json/jarvis/v1/heartbeat | Viewer under access policy | Recent accepted receipts or Standby/Unverified |

Write an assignments table keyed by lane with unique generation, events keyed by event ID, native_work by participant and binding, required children indexed by parent generation. In one transaction authenticate, lock current assignment, validate expected revision/hash, exact IDs and evidence, enforce allowable state, accept a truly identical retry once, and commit state and event. Read back the exact row.

**Prevent problems at dispatch:** register Scope durably under the real task identity, confirm the committed row, and only then launch. If an acknowledgment is lost, read the same generation before retrying. Never replace the entire checkpoint to change one worker.

**ULTRON reconciliation:** read authorized current rows, compare to durable real launch and work receipts, find exact discrepancies, request missing genuine status, report or queue a narrowly authorized update, and confirm its readback. Do not give the heartbeat sender full write permission or infer missing tasks from a timer.

An autonomous repair is possible only for real, exact, stored authorized events that the watchdog can actually see. If the platform has no launch webhook, JARVIS must register work before dispatch. A Cloudflare pulse cannot infer a private conversation or a task it never received.

<!-- PAGE -->
## 10 / Cloudflare Scout and reporter

Local-only builders can skip Cloudflare and use a private process timer. Hosted builders can use two independent programs.

- Create a Cloudflare Worker project in your development workspace. Install supported Node.js and `npm install -D wrangler`. Authenticate using the approved Wrangler flow or a least-privilege API token. Never paste secrets into a repo.
- Install the receipt plugin in isolated WordPress staging. Add a dedicated account with the JARVIS Pulse Writer role and a revocable Application Password. The sample only requires pulse capability. It does not grant site edits.
- Replace WP_ORIGIN in cloudflare/scout/wrangler.toml with your exact HTTPS origin. The sample uses a named SQLite-backed Durable Object and a two-minute cron recovery trigger. Start with INTERVAL_MS=10000, then measure before decreasing toward two seconds.
- Set WP_BASIC using `npx wrangler secret put WP_BASIC`. Enter Base64 of username:application-password privately, without a trailing newline. Deploy using `npx wrangler deploy`. Verify genuine successful receipts through the WordPress GET route and Cloudflare logs. A scheduled invocation alone is not proof of delivery.
- A separate `jarvis-control-reporter` can run a minute cron (`* * * * *`, UTC). Start with a read-only checkpoint/receipt comparison. A trusted actual report source and separate scoped write authorization are prerequisites for any correction. A heartbeat does not attest W1 is working.
- Keep a rollback and a disable plan. Removing a cron alone does not necessarily stop an already-armed Durable Object alarm. Disable or replace the loop deliberately and verify it stopped. Respect errors and quota backoff.

Both are just programs, not servers you manually manage. Alarms can arrive late or retry. Use accepted receipts to drive actual UI state and show Unverified when proof is unavailable.

<!-- PAGE -->
## 11 / Domain, security and cost

Choose a domain/registrar if you need internet access. Configure the A/AAAA/CNAME and other DNS records according to your host. Preserve current records, mail MX and verification TXT values. Switching nameservers is optional and can disrupt other services. Cloudflare Workers can make authorized outbound requests without Cloudflare hosting all your website's DNS. Verify HTTPS and correct origin; don't create an open relay.

**Two-second math:** one continuously running two-second Scout can target 43,200 alarm runs/day, plus retry and rearm overhead. The two-minute recovery cron adds 720 runs/day and a minute reporter adds 1,440. Each continuously visible browser can add 43,200 reads/day; users multiply load. Do not mistake timing goals for measured throughput.

Cloudflare's published Free plan includes separate dimensions for Worker requests and Durable Object requests/duration; at the time of writing, published figures include 100,000 requests/day and 13,000 GB-seconds/day for eligible free SQLite Durable Object usage. Account-wide usage, retries, storage and duration all count. Check the live pricing and dashboard before deploying. Paid Workers currently starts at US$5/month with metered use; the free tier is not guaranteed to cover all workloads. Domain, WordPress hosting and AI subscriptions may be separate.

Set spending alerts where supported; do not upgrade or enable billing without authorization. Start at 10–30 seconds, one Scout, short retention, pause hidden-browser polling. Increase cadence only once you have measured reliability and cost.

**Security rules:** HTTPS; separate scoped service accounts; secret manager; no raw conversation or private logs in the board; never commit .env or .dev.vars; revoke and rotate compromised keys; access denied means stop and resolve ordinary authorization. Do not bypass an authorization rejection just because the task is benign.

<!-- PAGE -->
## 12 / Test before you trust it

| Test | Passing result |
|---|---|
| Scope before launch | Exact assignment visible before dispatch |
| Native start and stop | Fresh real positive proof; stop removes active signal |
| Phase changes | The next accepted pulse updates map and label together |
| Checklist | Counts rise only for verified work; children included once |
| Reuse | Previous task remains history; late old updates rejected |
| Duplicate event | Identical retry no duplicate; changed payload conflicts |
| Concurrent writes | One exact writer commits; stale one must reread |
| Stale proof | Expired, unavailable or inconsistent becomes Work Unverified (lavender) |
| Human-only test | Waiting on you, no automated reassignment |
| Unattended test | End active conversation and verify independent real monitoring |
| Device parity | Desktop/phone; keyboard/touch; reduced motion |
| Rollback | Revert only failing version without losing valid work |

The included local tests exercise reserve, duplicate, native start, progress, Checking, actual stop, verified finish, reuse, stale generation, stale revision, expiry, no proof on restart, and the reference queue's exact-binding and deduplication safeguards. They run in-process against the reference state model and queue. They do not certify network hosting or WordPress database concurrency. The illustrative WordPress and Cloudflare files require staging validation.

**What we actually verified in our own build:** real Scope registration, native start and stop, exact completion readback, accepted two-second Scout timestamps on the phone, and a fresh runtime fix that the owner observed switching Scoping → Working, plus a distinct lavender Work Unverified state and a subsequently verified native execution queue. Our independent recovery for arbitrary missed private launches is still not proven, and no cloud pulse guarantees continuous per-device visibility. This is why the reference teaches exact assignment registration and independent verification, not just animation.

<!-- PAGE -->
## 12A / Updated status delivery: durable queue

The verified hosted build now accepts an authenticated, recorded native status event and independently consumes it on the next accepted ULTRON Scout pulse. Enqueueing is not the same as successful delivery. The event must bind the participant (including a named JARVIS assignment), current assignment generation, execution epoch, parent generation for a real child, and observed UTC time; the operation is start, renew or stop.

1. Begin with a committed current assignment; use the real execution adapter or a trusted observer. Observe actual activity, never synthesize a start or renew.
2. Authenticate separately from the viewer; validate current revision/digest and binding. Commit an immutable event with an idempotency ID in a durable queue.
3. On an authenticated accepted pulse, claim one pending event with a deadline. Compare and swap the exact claim and current native version in a transactional database. Reclaim expired claims safely; reject the stale claimant, mismatched task, parent or epoch.
4. Recheck exact binding and observation deadline at write time, not just enqueue time. Never renew an expired lease; a fresh actual start requires a new epoch. Deduplicate by immutable event ID; an identical retry cannot create a second native write.
5. Keep lifecycle separate. The accepted stop clears native proof; only validated completion with all required checks and children complete releases the slot to Ready.
6. Read the event outcome and accepted public projection. Log elapsed time from observation to applied receipt; measure separately from browser animation. Failed/unknown events require a recheck; do not blindly rewrite the checkpoint.

<!-- PAGE -->
## 12B / Reproducing the latest behavior honestly

The hosted build verified one independent MariaDB claim winner, safe reclaim, stale claimant refusal, deduplicated writes, and database-side expiry checks using disposable test rows. An actual assigned worker's start, renew and stop each passed through the durable queue and were independently applied by accepted Scout pulses. A named JARVIS self-assignment also passed the same start, checking, stop and completion path. These were targeted live tests, not a guarantee that every future private action emits an event.

The starter contains a loopback lifecycle and visual reference and a separate SQLite transaction queue example with synthetic test inputs. It is intentionally not a copy of the live site's private database, credentials, configuration, or full neural canvas. The WordPress receipt plugin is a minimal receipt-only example: you must implement and stage the transactional queue, native writer and actual agent bindings before relying on a hosted reproduction. SQLite tests are not MariaDB certification. The Cloudflare example is a pulse producer, not an agent execution service.

A 45-second native lease and an independent 60-second review timer serve different purposes. The target browser refresh is two seconds; do not hold Scope for one minute. A Scout pulse may be fresh while a worker's execution proof is absent. A positive fresh receipt overrides Scoping immediately on the next accepted render; stale execution becomes lavender Work Unverified instead of fake Working or Ready. Named JARVIS follows the same truthful evidence rules.

No universal platform-wide tool hook has been established; currently a trusted observer or explicit status producer must report real starts, renewals and stops. An unobserved launch cannot be repaired by guessing. The two-second target is not a guarantee, and independent validation of every phone animation still requires real device evidence.

Run the local tests, then use a real harmless checksum job and visually observe teal, blue, lavender and Ready. In a separate test, deliberately allow the genuine lease to expire and confirm the inactive breathing appearance. No fake work or dummy animation is needed to prove the system.

<!-- PAGE -->
## 12C / Capacity and troubleshooting

The hosted capacity update extends assignment, queue, reader and enrollment validation to W1 through W25 and W1S1 through W25S5. A real W25 and W25S5 each passed independent start, link, Working, stop and completion readback. The 125 child names are possible identifiers, not simultaneous execution promises. The child verification registry admits six current active child bindings. Exact parent generation is required; neither a stale child nor a reused slot inherits work proof.

Troubleshooting is an explicit assignment-bound overlay, not a synonym for waiting, stale proof or a speculative diagnosis. A case records an immutable case ID and current assignment generation. A normal case must be renewed before expiry. Hold a case open only with explicit authorization; that hold is not evidence of active native execution. Resolve using the exact case and assignment IDs. Retain normal lifecycle and checklist counts; after resolve, recompute the display from current evidence. FRIDAY is not her own troubleshooting target.

Worker and child troubleshooting uses bright gold rather than teal Scoping, blue Working, lavender Work Unverified or quiet Ready. Assistants keep their role colors. EDITH animates when actual planning/work is observed OR any valid assignment is Scoping. FRIDAY animates when her actual work is observed OR any current worker/assistant troubleshooting case exists. Neither derived animation is native execution evidence.

A held W4 case was accepted by the live backend; the owner verified the gold worker and FRIDAY visual. Resolve was accepted and the public projection showed no outstanding case. An independent cloud-browser read was denied; this is not proof of all client renderings. The local starter demonstrates the same state rules with a simple card layout rather than the private neural canvas.

<!-- PAGE -->
## 12D / Validate the new states locally

Run both included tests from the repository root. The capacity and troubleshooting tests use disposable state, test the last permitted parent and child, reject W26, enforce child registry capacity and parent binding, and exercise an assignment-bound hold, release, ordinary case expiry and the assistant OR conditions. These tests do not create actual AI agents.

Use the loopback server and a real checksum job as before. To test a case on a genuine reserved assignment, send an authenticated event with the exact current revision, generation and lane. For a child, include parent_generation. A fresh UUID is required for each event and case. Supported new operations:

- trouble_start: an ordinary case with a 60-second proof expiry in the example.
- trouble_renew: renew an unchanged, unexpired ordinary case on real evidence.
- trouble_hold: hold a real current case after explicit operator authorization.
- trouble_resolve: resolve the exact matching case; no checklist credit is added.

The example stores the case ID in the row; the display uses case validity without overwriting its native phase or lease. A held case blocks completion until resolve. A parent cannot complete with an unfinished current child. Rejected stale writes must be reread, never blindly replayed against a new generation.

For a hosted rollout, independently verify queue admission, native receipts, child link and UI at the upper boundary. Test FRIDAY with a real diagnostic assignment, confirm the gold worker treatment while held, then release, resolve and verify that the prior genuine status returns. Check keyboard, touch and reduced motion. The two-second poll is a target, not an SLA.

<!-- PAGE -->
## 12E / Local Codex concurrency versus hosted Dot

In the hosted Dot session we observed six concurrently open helper agents, excluding JARVIS. That is a runtime limit, not the Control Center display capacity. W1–W25 and the 125 possible child identifiers are addresses; only actual dispatched agents may show Working.

On a desktop running a compatible local Codex client, OpenAI documents a user-level setting in the Codex configuration file at `~/.codex/config.toml`. The legacy setting `agents.max_threads` maps to the newer name. Merge this into the existing `[agents]` section (do not duplicate the section):

```toml
[agents]
max_concurrent_threads_per_session = 25
```

On Windows the default file is under your user home directory, typically `%USERPROFILE%\.codex\config.toml`. Back up the original; save the change and start a new local session. A trusted project's `.codex/config.toml` may also set compatible project-level options. Do not put secrets in a shared repository.

The value limits concurrently open spawned-agent threads, excluding the primary. For 25 simultaneous parents with one child each, the theoretical count would be 50 helper threads, not 25. Start conservatively (6, then 12), and test real independent jobs before increasing. Account and provider limits, runtime policies, tool throughput, CPU, memory, and task dependencies can reduce actual concurrency. A configured maximum is not a guarantee of parallel execution. The hosted Dot configuration and a local Codex configuration are separate; editing your PC file does not lift the hosted limit. No subscription upgrade has been verified to change that hosted cap.

Official references: [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) and [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

<!-- PAGE -->
## 12F / Active-first foreground placement

The hosted visual map has ten large worker positions and fifteen compact positions. For each accepted read, compute presentation order from the current assignments without mutating lane identity, task generation, or parent-child binding. Keep already active foreground workers in place. Promote scoped, verified-working, checking, troubleshooting or unverified ongoing assignments from smaller positions into vacant, Ready or idle large positions; waiting work may fill otherwise vacant positions, but active work can take precedence. When work ends, calculate the order again. Never duplicate a lane or transfer its proof to another worker.

Use a stable priority and tie-break by lane number. Recompute the visual placement on accepted status updates, including lease expiry. Keep all 25 canonical identities in the workstream list; a promoted W25 is still W25, and W25S1 follows that assignment rather than the physical orb position. The reference local starter shows the ordering with foreground and background cards, not the hosted neural canvas.

The published foreground change passed 1,006 deterministic/property permutation cases, status-gate regression tests and a byte-for-byte public asset check. The local test runner below checks equivalent ordering and identity preservation. Visual confirmation across browsers and devices remains a separate test, not implied by the server release.

```bash
node tests/test_placement.js
```

<!-- PAGE -->
## 12G / Durable enrollment and lease-aware supervision

A linked child has a durable identity until its exact parent assignment closes, the child genuinely completes or is canceled, or the parent generation changes. Its registration must not disappear merely because its active execution signal expired. Unused preparations may expire and be replaced; a real linked child must not be replaced on a timer. Require the same child code, parent generation, exact enrollment challenge and fresh truthful terminal observation at completion. Reject a live child closeout. Completed children cannot be resurrected.

Our previous hosted link had a ten-minute eligibility deadline. A genuine child could finish earlier but lose closeout eligibility while the coordinator was occupied. The parent would then remain open because the exact required child was not closed. The corrected design makes enrollment durable, allowing authorized late terminal delivery for an unchanged binding. Execution evidence stays time-limited and independently verified.

The 45-second native lease is a freshness window, not a task deadline. For real ongoing work, aim to renew every 15–20 seconds or earlier on a genuine active observation, independently of long compute and UI refresh where the runtime supports it. Before a lengthy action, queue the exact current status and retain an observer or use short computation yields. Never renew a lease only because a lane has an assignment, a timer ticks or a browser is open.

If the lease expires, require a fresh, actual observation to reacquire proof. The hosted child can reacquire an expired Working lease under its exact linked enrollment epoch only when the prior state was Working, not explicitly stopped, with a fresh monotonically newer observation. A main worker can use a new execution epoch on actual observed activity. Do not revive explicitly stopped or replaced generations.

<!-- PAGE -->
## 12H / ULTRON phase reasoning and FRIDAY handoff

On each accepted Scout pulse, inspect each authoritative assignment and linked participant, not just whether its rendered color matches what is stored. Persist phase entry time by exact generation and phase. Other workers' changes and identical progress reports must not reset that age. Recompute age from the backend clock; after a true phase change or slot reuse, use the new exact phase entry timestamp. Never infer a false elapsed time from a page refresh.

The reference policy prioritizes:

- Scoping with no transition after 60 seconds; Scoping with verified work or stop evidence inconsistent with the stored phase is higher priority.
- A Working proof that actually expired, or a stopped execution whose lifecycle still indicates active work. Request a current report rather than invent one.
- Missing work proof on a prolonged Working phase (120 seconds).
- Verification or delivery with no current proof for five minutes; allow healthy verification work to continue.
- Child closeout obligations still unresolved after the original enrollment deadline. Preserve the exact binding and examine real terminal evidence.
- Do not treat Ready or a genuine owner-only wait as a blocker. Do not interrupt healthy computation because its task is slow.

Create one stable diagnostic case ID for the current binding and phase, deduplicate repeat pulses and assign the discrepancy to FRIDAY. A case may open or clear as evidence changes; it must never certify completion, grant Working proof or change task/checklist progress automatically. An automatic diagnostic case drives FRIDAY's coordination display; it is not proof that an independent AI assistant is executing a task.

The hosted release records exact phase ages and review cases on accepted pulses, publishes only safe participant codes, age and diagnostic reasons, and preserves manual troubleshooting overlays. The same three genuinely completed but previously expired child assignments were detected in live readback with stable case IDs across successive pulses. All three previously rejected child completions were then accepted with their original exact bindings and each parent closed successfully; none was recreated or marked complete solely on elapsed time. We verified the public asset and actual repeated age changes; the target is two seconds, not a guaranteed per-device SLA.

The local Python sample now runs a two-second watchdog while its server is awake, exposes phase age and deduplicated FRIDAY review rows, and demonstrates fresh lease recovery without changing durable child identity. Tests use disposable state and do not create AI agents. No universal hosted toolkit event hook is established: each worker or supported independent execution observer still needs to report actual work.

```bash
python tests/test_phase_review.py
```

<!-- PAGE -->
## 13 / Troubleshoot and operate

**Pulse healthy but no worker cards:** confirm the actual launch and exact registered assignment. A Scout may be running but have no access to private worker events. Fix the event capture/delivery path.

**Scoping when a worker is busy:** verify native work for the same generation. Remove timer-based Scoping overrides; the latest accepted real state should drive the map on each pulse. Separately record workflow changes so a stopped task does not masquerade as a new Scope.

**HTTP 403:** ordinary authorization failed. Stop and resolve the permission; don't try alternate routes to bypass it. **409:** competing or changed revision; reread the actual row. **429:** rate or quota limit; back off. **Timeout:** read before retrying; a lost acknowledgment may hide a committed write.

**Published but looks old:** verify the live page references the new versioned asset and its bytes match the tested file. Refresh the phone and inspect both the label and actual animation. A successful save alone is not enough.

**Worker status expired:** inspect genuine active computation; a timer is not proof. If evidence is stale, show Unverified. Renew only while observed active. A legitimate new epoch after expiry must bind the same current assignment and real execution. Keep status-only recovery separate from broader website access.

**Workspace reset:** save your source, schema, tests, configuration placeholders and recovery instructions to a private durable location and Git. Do not put live keys in either. Back up state history and record checksums. Test a staged restore with synthetic data before replacing anything live.

<!-- PAGE -->
## 14 / Share and ship

Publish only your own code and assets with a license you choose. Remove personal details, private task titles, raw conversation transcripts, account IDs, logs and secrets. Use synthetic public demo data or sanitized screenshots of actual verified behavior. An independent project is not official OpenAI, Cloudflare, WordPress or Marvel support.

**First launch:** explain why you built it, show the local route anyone can try, then offer the hosted architecture with clear prerequisites. Include the Git repository, PDF and editable document. Use the real Scout and working transition demonstration, and state limitations plainly. The exciting lesson is not the number of orbs; it is a map you can trust.

### Official reference links

- [WordPress local development with wp-env](https://developer.wordpress.org/news/2023/03/quick-and-easy-local-wordpress-development-with-wp-env/)
- [WordPress REST endpoint permissions](https://developer.wordpress.org/rest-api/extending-the-rest-api/adding-custom-endpoints/)
- [WordPress Application Passwords](https://developer.wordpress.org/advanced-administration/security/application-passwords/)
- [Cloudflare Workers quickstart](https://developers.cloudflare.com/workers/get-started/guide/)
- [Wrangler configuration](https://developers.cloudflare.com/workers/wrangler/configuration/)
- [Durable Object alarms](https://developers.cloudflare.com/durable-objects/api/alarms/)
- [Cron triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/)
- [Cloudflare Secrets](https://developers.cloudflare.com/workers/configuration/secrets/)
- [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- [Durable Objects pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/)

**BUILT FROM AN IPHONE. POWERED BY REAL WORK.**
