/*
 * ProblemSection.jsx
 * ==================
 * Names the pain XQuesty solves. Three problem cards keep it scannable.
 * Content is local to this section, so it's a small array right here.
 */

const PROBLEMS = [
  { title: "Endless irrelevant applications", text: "Recruiters drown in CVs that don't fit the role." },
  { title: "Great candidates get missed", text: "The best profiles are buried under keyword noise." },
  { title: "Slow, manual screening", text: "Hours are lost reading CVs one by one." },
];

export default function ProblemSection() {
  return (
    <section className="py-20">
      <div className="mx-auto max-w-6xl px-6">
        <div className="mx-auto max-w-2xl text-center">
          <h2 className="text-3xl font-bold text-ink md:text-4xl">Hiring is broken on both sides</h2>
          <p className="mt-4 text-muted">
            Job seekers and recruiters waste time on a process that fails to
            connect the right people with the right roles.
          </p>
        </div>

        <div className="mt-14 grid gap-6 md:grid-cols-3">
          {PROBLEMS.map((p) => (
            <div key={p.title} className="rounded-2xl border border-red-100 bg-red-50/40 p-6">
              <div className="grid h-10 w-10 place-items-center rounded-full bg-red-100 font-bold text-red-500">!</div>
              <h3 className="mt-4 text-lg font-semibold text-ink">{p.title}</h3>
              <p className="mt-2 text-muted">{p.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
