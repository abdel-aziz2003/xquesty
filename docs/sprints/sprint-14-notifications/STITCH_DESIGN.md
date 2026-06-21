# Stitch MCP Design — Sprint 14: Notifications

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| Notifications | Desktop | `cfd6c6194bf64af2865c24b0e6a369da` |
| Notifications | Mobile | `0686c57d85d34873b27aeaafa1ba85a3` |

## Prompt (summary)
Header "Notifications" + "Mark all as read"; a single white card with a vertical
list of rows: a circular type icon chip (application=violet, interview=emerald,
status=blue), a bold title, a one-line message, and a relative timestamp; UNREAD
rows have a violet-tinted background + a violet dot. Top bar bell shows a violet
unread-count badge.

## Generated designs
![Notifications — Desktop (Stitch)](screenshots/09-stitch-notifications-desktop.png)
![Notifications — Mobile (Stitch)](screenshots/10-stitch-notifications-mobile.png)

## Component hierarchy
```
NotificationBell (top bar)  -> unread badge -> navigate /notifications
NotificationsPage (VIEW) -> DashboardLayout(role-aware)
  └─ Card (divided rows): type icon chip + title + message + time + unread dot
     row click -> mark read ; header "Mark all as read" -> mark-all
```

## Responsive strategy
Desktop: sidebar + a single list card. Mobile: top bar (bell + badge) + bottom
nav + single-column list. The bell lives in the shared `DashboardLayout`, so it
and its badge appear on every authenticated page (desktop and mobile).

## React mapping
`NotificationBell` calls `GET /notifications/unread-count` for the badge;
`NotificationsPage` lists via `GET /notifications`, marks a row read on click
(`PUT /notifications/{id}/read`) and clears all via `PUT /notifications/read-all`.
Type → icon/color mapping mirrors the Stitch chips.
