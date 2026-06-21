/*
 * src/components/cv/CVParsedInfoSection.jsx
 * =========================================
 * MVC ROLE: VIEW (frontend, presentational). Shows the AI-parsed skills +
 * experience extracted from the candidate's latest CV (placeholder parser).
 */

import { Card } from "../dashboard/DashboardWidgets";

export default function CVParsedInfoSection({ cv }) {
  const skills = cv?.parsed_skills || [];
  const experience = cv?.parsed_experience || [];
  return (
    <Card className="p-6">
      <h2 className="mb-4 text-lg font-bold text-ink">Parsed information</h2>
      {!cv ? (
        <p className="text-muted">Upload a CV to see extracted skills and experience.</p>
      ) : (
        <>
          <h3 className="mb-2 text-sm font-bold uppercase tracking-wide text-muted">Skills</h3>
          {skills.length ? (
            <div className="mb-5 flex flex-wrap gap-2">
              {skills.map((s) => (
                <span key={s} className="rounded-full bg-brand/10 px-3 py-1 text-sm font-medium text-brand">
                  {s}
                </span>
              ))}
            </div>
          ) : (
            <p className="mb-5 text-sm text-muted">No skills detected yet.</p>
          )}

          <h3 className="mb-2 text-sm font-bold uppercase tracking-wide text-muted">Experience</h3>
          {experience.length ? (
            <ul className="space-y-2">
              {experience.map((e, i) => (
                <li key={i} className="text-sm text-ink">
                  <span className="font-semibold">{e.role}</span>
                  {e.company ? <span className="text-muted"> · {e.company}</span> : null}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-muted">No experience detected yet.</p>
          )}
          <p className="mt-4 text-xs italic text-gray-400">Parsed from your latest CV.</p>
        </>
      )}
    </Card>
  );
}
