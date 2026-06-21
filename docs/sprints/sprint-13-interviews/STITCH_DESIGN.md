# Stitch MCP Design — Sprint 13: Interview Management

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| Interviews list | Desktop | `b9d06b5d0d164791a48c68002cdfa975` |
| Interviews list | Mobile | `2544a49b729a4cbdad92d9058d48f345` |
| Schedule interview (form) | Desktop | `0a94695ea6174ed78d652bb73f9575a2` |

## Prompts (summary)
- **List:** header "Interviews" + "Schedule interview"; status filter pills; cards
  with candidate + role, a date/time block (calendar icon), a mode chip
  (Remote/On-site/Phone), location/link, status badge (Scheduled=violet,
  Completed=emerald, Cancelled=red), Reschedule / Mark complete.
- **Schedule form:** centered card "Schedule an interview" with a candidate summary,
  Date & time, Mode select, Location/link, Notes; Schedule + Cancel.

## Generated designs
![Interviews — Desktop (Stitch)](screenshots/09-stitch-interviews-list-desktop.png)
![Interviews — Mobile (Stitch)](screenshots/10-stitch-interviews-list-mobile.png)
![Schedule Interview — Desktop (Stitch)](screenshots/11-stitch-interview-schedule-desktop.png)

## Component hierarchy
```
InterviewList (VIEW) -> DashboardLayout(role-aware) + filters + InterviewCard[]
InterviewCard -> date/time + mode chip + status badge + (recruiter) Reschedule/Mark complete
ScheduleInterview (VIEW) -> DashboardLayout(recruiter) + Card(form: datetime, mode, link, notes)
```

## Responsive strategy
List: desktop sidebar + stacked cards; mobile top bar + bottom nav + single-column
cards with full-width actions. The list is role-aware (recruiter sees manage
actions; candidate is read-only). One responsive build.

## React mapping
`scheduled_at` uses a `datetime-local` input (sent as ISO). Mode/status map to the
backend enums; status badge colors via `InterviewCard`. "Mark complete" → `PUT
/interviews/{id}` status=completed; "Reschedule" prompts for a new time. The
recruiter reaches the form from the applicants page "Schedule" button.
