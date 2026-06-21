/*
 * src/pages/Landing.jsx
 * =====================
 * MVC ROLE: VIEW (frontend). A pure presentation page — it composes the landing
 * section components into the page the user sees. No data logic, no handlers.
 *
 * The public landing page. It does ONE job: import every section component and
 * arrange them in order. Reading this file is like reading the page's outline.
 *
 * Structure: Navbar (header) -> <main> with all content sections -> Footer.
 */

import Navbar from "../components/landing/Navbar";
import Hero from "../components/landing/Hero";
import ProblemSection from "../components/landing/ProblemSection";
import SolutionSection from "../components/landing/SolutionSection";
import FeaturesSection from "../components/landing/FeaturesSection";
import HowItWorksSection from "../components/landing/HowItWorksSection";
import CandidateBenefits from "../components/landing/CandidateBenefits";
import RecruiterBenefits from "../components/landing/RecruiterBenefits";
import AIMatchingSection from "../components/landing/AIMatchingSection";
import PricingSection from "../components/landing/PricingSection";
import FAQSection from "../components/landing/FAQSection";
import CTASection from "../components/landing/CTASection";
import Footer from "../components/landing/Footer";

export default function Landing() {
  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <ProblemSection />
        <SolutionSection />
        <FeaturesSection />
        <HowItWorksSection />
        <CandidateBenefits />
        <RecruiterBenefits />
        <AIMatchingSection />
        <PricingSection />
        <FAQSection />
        <CTASection />
      </main>
      <Footer />
    </>
  );
}
