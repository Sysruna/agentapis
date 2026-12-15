# Disputes, corrections and removals

This file is the project's service-level commitment to the services it describes. A registry that classifies third parties owes them a predictable, fast way to be heard — and a documented answer.

## 1. What this registry is, and what it is not

- **`as-is` observation.** Every entry records an observation of a public, first-party source at a stated date. It is offered **as-is**, without warranty of accuracy, completeness or fitness, and it is **not legal advice**.
- **No instruction to bypass.** A `blocked` verdict records that automated access is refused by the service's terms, WAF, CAPTCHA or similar, and pairs it with a compliant alternative. The registry never describes a way around a block.
- **No claim about a company's character.** A verdict describes one surface at one time ("the consumer web endpoint refuses automated agents"), not the company, its products or its intentions. `notes` are written to describe the interface, not the vendor.
- **Attribution over assertion.** A verdict without a first-party `evidence_url` is not publishable. If the evidence is wrong, the entry is wrong, and it is corrected.

## 2. How to dispute a verdict

Use the issue form **“Change or dispute a catalog entry”** (`.github/ISSUE_TEMPLATE/status-dispute.yml`). A pull request against `catalog/*.yaml` is also accepted, but an issue is the record that starts the clock.

Please include:

1. the entry `id` and the current verdict;
2. the verdict you believe is correct (`official_allowed`, `api_only`, `conditional`, `blocked`), or the field that is wrong;
3. the **first-party URL** that supports your position — your own terms, developer documentation, pricing page or API docs (a press release is acceptable evidence for a launch, not for a permission);
4. the date the source took effect, if the change is recent;
5. whether you are the service provider, an authorised representative, or a third party (this changes the priority, not the outcome).

Do **not** include credentials, customer data or personal data in the issue. A screenshot of your own terms is fine; a customer record is not.

## 3. Service level

| Step | Commitment |
| --- | --- |
| Acknowledgement | within **24 hours** of a complete report |
| First review | within **72 hours**: a marker is added to the entry and the reviewer states the outcome |
| Resolution | within **7 days**, unless the review needs the provider's own documentation |
| Urgent case (an entry causing live commercial harm) | first review within **72 hours**, and the entry may be temporarily marked `unverified_stale` while it is examined |

The clock runs on complete reports. If a report is missing the first-party source, the reviewer says so once, and the clock starts when it arrives.

## 4. Possible outcomes

| Outcome | When |
| --- | --- |
| **Corrected** | the first-party source supports the provider's position: the verdict, note or link is fixed, and the change is noted with its date |
| **Downgraded** | the source is ambiguous (for example, terms prohibit "automated access" without defining it): the verdict becomes `conditional` with the ambiguity described |
| **Marked `unverified_stale`** | the source could not be re-read (moved, gated, or contradictory): the entry states that the observation is unverified rather than keeping a confident verdict |
| **Kept, with the rebuttal recorded** | the first-party source clearly supports the recorded verdict: the entry stays, and the dispute and its resolution are linked from the pull request that touched the entry |
| **Removed** | the service or the surface no longer exists, or the entry itself was wrong in a way that cannot be corrected without misrepresenting the service |

Every outcome is recorded publicly in the entry's history and in the closing comment. A dispute is never resolved by who filed it, and never by asking the registry to stop describing a documented block.

## 5. Corrections we make without a dispute

- A dead `docs_url`, a broken `healthcheck_url`, or a moved `server.json`/PRM link is corrected on sight, with the date noted.
- A change detected by the daily healthcheck becomes a tracking-issue entry and, once confirmed against the first-party source, an entry update.
- A confirmed change of terms is applied with `verified_at` set to the date the new source was read, never backdated.

## 6. Escalation

If a review misses its own commitment, reply in the same issue mentioning the maintainer, and the review is re-opened with the original report intact. If you believe an entry defames your service, say so in the issue in those terms: the same evidence standard applies, the same 72-hour first review applies, and the entry can be marked `unverified_stale` immediately while the claim is examined — the registry would rather show an observation as unverified than show a wrong one as certain.

## 7. Contact and scope of this file

This file governs disputes about catalog **entries**. It does not govern licence questions (see [`LICENSES/`](LICENSES/) and [`NOTICE`](NOTICE)), security reports (see the repository's security policy), or contributions and their DCO sign-off (see [`CONTRIBUTING.md`](CONTRIBUTING.md)).
