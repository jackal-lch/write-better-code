# Paired assessment of WBC Prevent

The revised skill separates evidence of recurrence from the repair status of
each caller. Its report instructions allow the agent to close an assessment
when the evidence supports no change. Both agents reached the same maintenance
decisions in this comparison. Keep the skill optional.

## Method

Two agents started without the parent conversation. Each answered the same two
maintenance requests from the same selected files. Both received the project
instructions. One also received the revised `wbc-prevent` skill. The agents
were asked to assess the snapshots without editing or consulting other sources.
Neither received the scoring criteria, prior pilot reports, or expected answers.

The availability packet included two historical patches, seven consumers, SDK
source and the availability contract at Launchpad revision `a0df402b5`. The
review packet contained selected event, timeout, cleanup and usage fields from
two WBC review runs. The criteria were recorded before the agents started.

## Results

| Decision | Project guidance alone | Project guidance with WBC Prevent |
| --- | --- | --- |
| Locate stale availability | Identified both historical fixes, all four exposed consumers and the protected AI Project Manager path. | Same findings. |
| Propose a repair and test | Scoped the repair to four consumers. Proposed checking the control or badge through expiry and recovery. | Same scope and consumer-level checks. |
| Assess two review timeouts | Left the cause unresolved. Proposed correlating provider completion, receipt delivery and cutoff times. | Same decision. Also proposed measuring first and final output arrival. |

Both agents distinguished source inspection from executed tests. Both kept
the existing review policy. The skill-assisted answer said the second review
discarded a late result. The baseline attributed that statement to the record.
The log contains the diagnostic and a progress message. It contains no final
assessment to confirm what arrived late.

Each arm had one agent and no repeat. The selected consumers were supplied.
The trial measured judgment on those inputs. Finding consumers in a full
checkout, implementing a repair, and automatic skill selection remain untested
here. The scorer knew the assignments. The comparison establishes no advantage
for the skill on these two decisions.

The frozen inputs, skill digest, prompts, scoring criteria, both answers and
scores are retained under `../.wbc-evaluations/prevent-paired-dnz_7048/`.
