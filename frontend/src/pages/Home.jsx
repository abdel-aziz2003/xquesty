/*
 * src/pages/Home.jsx
 * ==================
 * MVC ROLE: VIEW (frontend, Sprint 0). A presentation page that also runs a
 * small Controller effect (the useEffect health ping calling the api.js Model).
 * Superseded as the "/" route by Landing.jsx in Sprint 1; kept as the Sprint 0
 * artifact.
 *
 * The landing page of XQuesty.
 *
 * A "page" is a full-screen view tied to a route. In Sprint 0 we have
 * exactly one page whose only job is to PROVE the frontend runs and can
 * (optionally) reach the backend. Real pages (login, dashboards, job
 * lists) arrive in later sprints.
 */

import { useEffect, useState } from "react";
import { getApiHealth } from "../services/api";

function Home() {
  // React state: `backendStatus` holds what we learn about the API.
  // useState returns [currentValue, functionToUpdateIt].
  const [backendStatus, setBackendStatus] = useState("checking...");

  // useEffect runs AFTER the component first renders. The empty array []
  // means "run once". We use it to ping the backend's /health endpoint.
  useEffect(() => {
    getApiHealth()
      .then((data) => setBackendStatus(data.status === "ok" ? "online ✅" : "unexpected"))
      .catch(() => setBackendStatus("offline ❌ (is the backend running?)"));
  }, []);

  return (
    <main className="home">
      <h1>XQuesty</h1>
      <p className="tagline">Intelligent Recruitment Platform</p>
      <p className="running">✅ Frontend is running</p>
      <p className="backend">Backend status: {backendStatus}</p>
      <footer className="foot">Sprint 0 — Foundation &amp; Project Setup</footer>
    </main>
  );
}

export default Home;
