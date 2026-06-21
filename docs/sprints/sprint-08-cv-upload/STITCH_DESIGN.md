# Stitch MCP Design — Sprint 8: CV / Documents

Designed in Google Stitch first. Project `projects/10981221022030183173`, design
system `assets/12818573245432219414` (XQuesty Brand).

## Screens generated
| Screen | Device | Stitch id |
|--------|--------|-----------|
| CV / Documents (candidate) | Desktop | `5967fba99ff94af8900f0429a9877be2` |
| CV / Documents (candidate) | Mobile | `e5757b70bf1e456da668b0bc9c98f122` |

## Prompt (summary)
Candidate sidebar (CV / Documents active); header + subtitle; a dashed-border
upload dropzone (cloud icon, "Drag & drop … or click to browse", "PDF, DOCX or TXT
· up to 5MB", violet "Upload CV"); two columns — "Your CVs" file cards (icon,
filename, uploaded date, Download + delete) and a "Parsed information" card with
Skills tag pills + an Experience list ("Parsed from your latest CV").

## Generated designs
![CV / Documents — Desktop (Stitch)](screenshots/09-stitch-cv-desktop.png)
![CV / Documents — Mobile (Stitch)](screenshots/10-stitch-cv-mobile.png)

## Component hierarchy
```
CVUpload (VIEW) -> DashboardLayout(candidate,"cv")
   ├─ Upload dropzone Card (hidden file input + Upload CV button)
   ├─ "Your CVs"  -> CVPreviewCard[]   (download + delete)
   └─ CVParsedInfoSection (skills pills + experience list)
```

## Responsive strategy
Desktop: sidebar + two-column (CVs list 7 / parsed panel 5). Mobile: top bar +
bottom tab bar; dropzone, CVs list, then parsed panel stacked single-column. One
responsive React build.

## React mapping
The dropzone uses a hidden `<input type="file" accept=".pdf,.docx,.doc,.txt">`
triggered by the "Upload CV" button; upload posts multipart FormData via
`cvApi.uploadCV`. Skills pills + experience come from the backend placeholder
parser (`parsed_skills` / `parsed_experience`). Download links resolve `file_url`
against the API base. Real AI parsing (Sprint 9) will populate the same fields.
