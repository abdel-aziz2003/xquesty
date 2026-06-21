/*
 * src/App.jsx
 * ===========
 * MVC ROLE: CONTROLLER (frontend, routing). The route table is navigation
 * control logic — it maps URLs to View pages and applies the RequireAuth
 * Controller guard to the protected route. It renders no UI itself.
 *
 * Performance (Sprint 18): every page is loaded with React.lazy + Suspense, so
 * the initial bundle only ships the landing/login code. Heavy areas (the whole
 * admin control center, recruiter/candidate dashboards) are split into separate
 * chunks fetched on demand — a visitor never downloads admin code. A single
 * Suspense boundary shows a lightweight full-page fallback during chunk loads.
 */

import { lazy, Suspense } from "react";
import { Routes, Route } from "react-router-dom";

import RequireAuth from "./components/RequireAuth";
import RouteFallback from "./components/RouteFallback";

// --- Lazily-loaded route pages (each becomes its own JS chunk) ----------
const Landing = lazy(() => import("./pages/Landing"));
const Login = lazy(() => import("./pages/Login"));
const Register = lazy(() => import("./pages/Register"));
const ForgotPassword = lazy(() => import("./pages/ForgotPassword"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const CandidateProfile = lazy(() => import("./pages/CandidateProfile"));
const RecruiterProfile = lazy(() => import("./pages/RecruiterProfile"));
const RecruiterSettingsPage = lazy(() => import("./pages/RecruiterSettingsPage"));
const RecruiterCandidateDetailsPage = lazy(() => import("./pages/RecruiterCandidateDetailsPage"));
const CompanyProfile = lazy(() => import("./pages/CompanyProfile"));
const JobOffers = lazy(() => import("./pages/JobOffers"));
const JobOfferForm = lazy(() => import("./pages/JobOfferForm"));
const JobOfferDetails = lazy(() => import("./pages/JobOfferDetails"));
const CandidateApplications = lazy(() => import("./pages/CandidateApplications"));
const ApplyJob = lazy(() => import("./pages/ApplyJob"));
const RecruiterApplications = lazy(() => import("./pages/RecruiterApplications"));
const CVUpload = lazy(() => import("./pages/CVUpload"));
const RecruiterMatching = lazy(() => import("./pages/RecruiterMatching"));
const CandidateRecommendedJobsPage = lazy(() => import("./pages/CandidateRecommendedJobsPage"));
const CandidateJobDetailsPage = lazy(() => import("./pages/CandidateJobDetailsPage"));
const CandidateSettingsPage = lazy(() => import("./pages/CandidateSettingsPage"));
const PublicJob = lazy(() => import("./pages/PublicJob"));
const InterviewList = lazy(() => import("./pages/InterviewList"));
const ScheduleInterview = lazy(() => import("./pages/ScheduleInterview"));
const NotificationsPage = lazy(() => import("./pages/NotificationsPage"));
// Sprint 17 — Advanced Admin Control Center (its own set of chunks)
const AdminUsersPage = lazy(() => import("./pages/admin/AdminUsersPage"));
const AdminApplicationsPage = lazy(() => import("./pages/admin/AdminApplicationsPage"));
const AdminJobsPage = lazy(() => import("./pages/admin/AdminJobsPage"));
const AdminJobDetailsPage = lazy(() => import("./pages/admin/AdminJobDetailsPage"));
const AdminCompaniesPage = lazy(() => import("./pages/admin/AdminCompaniesPage"));
const AdminCompanyDetailsPage = lazy(() => import("./pages/admin/AdminCompanyDetailsPage"));
const AdminMatchingRecordsPage = lazy(() => import("./pages/admin/AdminMatchingRecordsPage"));
const AdminProfilePage = lazy(() => import("./pages/admin/AdminProfilePage"));
const AdminUsersSettingsPage = lazy(() => import("./pages/admin/AdminUsersSettingsPage"));
const AdminApiKeysPage = lazy(() => import("./pages/admin/AdminApiKeysPage"));
const AdminSecurityPage = lazy(() => import("./pages/admin/AdminSecurityPage"));

function App() {
  return (
    <Suspense fallback={<RouteFallback />}>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/public/jobs/:slug" element={<PublicJob />} />
        <Route path="/dashboard" element={<RequireAuth><Dashboard /></RequireAuth>} />
        <Route path="/candidate/profile" element={<RequireAuth><CandidateProfile /></RequireAuth>} />
        <Route path="/recruiter/profile" element={<RequireAuth><RecruiterProfile /></RequireAuth>} />
        <Route path="/recruiter/settings" element={<RequireAuth><RecruiterSettingsPage /></RequireAuth>} />
        <Route path="/recruiter/candidates/:id" element={<RequireAuth><RecruiterCandidateDetailsPage /></RequireAuth>} />
        <Route path="/company/profile" element={<RequireAuth><CompanyProfile /></RequireAuth>} />
        <Route path="/jobs" element={<RequireAuth><JobOffers /></RequireAuth>} />
        <Route path="/jobs/new" element={<RequireAuth><JobOfferForm /></RequireAuth>} />
        <Route path="/jobs/:id" element={<RequireAuth><JobOfferDetails /></RequireAuth>} />
        <Route path="/jobs/:id/edit" element={<RequireAuth><JobOfferForm /></RequireAuth>} />
        <Route path="/jobs/:id/apply" element={<RequireAuth><ApplyJob /></RequireAuth>} />
        <Route path="/jobs/:id/applicants" element={<RequireAuth><RecruiterApplications /></RequireAuth>} />
        <Route path="/applications/me" element={<RequireAuth><CandidateApplications /></RequireAuth>} />
        <Route path="/cv" element={<RequireAuth><CVUpload /></RequireAuth>} />
        <Route path="/jobs/:id/matching" element={<RequireAuth><RecruiterMatching /></RequireAuth>} />
        <Route path="/recommendations" element={<RequireAuth><CandidateRecommendedJobsPage /></RequireAuth>} />
        <Route path="/candidate/jobs/:id" element={<RequireAuth><CandidateJobDetailsPage /></RequireAuth>} />
        <Route path="/candidate/settings" element={<RequireAuth><CandidateSettingsPage /></RequireAuth>} />
        <Route path="/interviews" element={<RequireAuth><InterviewList /></RequireAuth>} />
        <Route path="/applications/:appId/schedule-interview" element={<RequireAuth><ScheduleInterview /></RequireAuth>} />
        <Route path="/notifications" element={<RequireAuth><NotificationsPage /></RequireAuth>} />
        {/* Sprint 17 — Advanced Admin Control Center */}
        <Route path="/admin/users" element={<RequireAuth><AdminUsersPage /></RequireAuth>} />
        <Route path="/admin/candidates" element={<RequireAuth><AdminUsersPage fixedRole="candidate" active="candidates" title="Candidates" /></RequireAuth>} />
        <Route path="/admin/recruiters" element={<RequireAuth><AdminUsersPage fixedRole="recruiter" active="recruiters" title="Recruiters" /></RequireAuth>} />
        <Route path="/admin/applications" element={<RequireAuth><AdminApplicationsPage /></RequireAuth>} />
        <Route path="/admin/jobs" element={<RequireAuth><AdminJobsPage /></RequireAuth>} />
        <Route path="/admin/jobs/:id" element={<RequireAuth><AdminJobDetailsPage /></RequireAuth>} />
        <Route path="/admin/companies" element={<RequireAuth><AdminCompaniesPage /></RequireAuth>} />
        <Route path="/admin/companies/:id" element={<RequireAuth><AdminCompanyDetailsPage /></RequireAuth>} />
        <Route path="/admin/matching" element={<RequireAuth><AdminMatchingRecordsPage /></RequireAuth>} />
        <Route path="/admin/settings/profile" element={<RequireAuth><AdminProfilePage /></RequireAuth>} />
        <Route path="/admin/settings/admin-users" element={<RequireAuth><AdminUsersSettingsPage /></RequireAuth>} />
        <Route path="/admin/settings/api-keys" element={<RequireAuth><AdminApiKeysPage /></RequireAuth>} />
        <Route path="/admin/settings/security" element={<RequireAuth><AdminSecurityPage /></RequireAuth>} />
      </Routes>
    </Suspense>
  );
}

export default App;
