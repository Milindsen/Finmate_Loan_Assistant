# How the dashboard measures the journey

Select a reporting window to recompute the metrics. Calendar days use UTC and include the current partial day. Demonstration history is generated deterministically for completed days. Interactions made on the site add real timestamps for fictional applications and chatbot requests. Historical response times are simulated; the dashboard's combined latency includes both sources.

| Measure | Calculation |
|---|---|
| Applications started | Count of distinct application records created inside the selected interval |
| Stage reached | Number of cohort applications whose ordered history contains the stage, up to the reporting time |
| Stage conversion | Stage reached divided by previous stage reached, expressed as a percentage |
| Stage drop-off | Previous stage count minus current stage count; the percentage divides this difference by the previous stage count |
| Completed | Applications reaching a final simulated decision, including approvals and declines |
| Completion rate | Completed divided by applications started |
| Abandoned | Incomplete cohort applications with at least 24 hours since their last stage activity |
| Abandonment rate | Abandoned divided by applications started; returning to the application can change this classification |
| Median processing time | Median elapsed minutes between start and final decision among completed applications |
| Stage time | Median observed minutes from the previous stage among applications reaching this stage |
| Assistant usage | Number of chatbot responses in the interval; one successful request produces one observation |
| Mean response time | Sum of assistant processing durations divided by responses; excludes browser network time |
| Gemini vs local | Mode actually used to generate each interactive response; seeded messages are tracked separately |

Stage loss includes recently opened applications. A loss at a handoff can prompt investigation, but abandonment requires the inactivity interval. Late-stage data is right-censored at the time of reporting. A blank rate or duration has no eligible denominator or observations.

For grounded insights, Flask calculates findings before asking Gemini to select observations and propose investigation questions. The rendered measurements come from those same findings. The fallback displays locally computed observations. Dashboard recommendations are hypotheses for a product team to test.
