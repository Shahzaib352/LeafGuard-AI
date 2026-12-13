import { Link } from "react-router";

import Logo from "../components/Logo.jsx";

// Privacy notice shown before registration (AS-01).
// When the text changes, also change PRIVACY_NOTICE_VERSION in
// backend/config/settings.py so we know which version each user accepted.
const VERSION = "1.0";
const EFFECTIVE_DATE = "13 December 2026";
// TODO: replace with the team's real contact email before the demo.
const CONTACT_EMAIL = "privacy@leafguard-ai.example";

function Section({ number, title, children }) {
  return (
    <section className="mb-9">
      <h2 className="text-xl font-bold tracking-tight mb-3">
        {number}. {title}
      </h2>
      <div className="space-y-3 text-[15px] leading-relaxed text-brand-dark/90">{children}</div>
    </section>
  );
}

function List({ items }) {
  return (
    <ul className="list-disc pl-6 space-y-1.5 marker:text-brand-accent">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export default function PrivacyNoticePage() {
  return (
    <div className="min-h-screen bg-brand-cream">
      <header className="border-b border-brand-border bg-white/60">
        <div className="max-w-3xl mx-auto px-5 sm:px-8 py-4 flex items-center justify-between">
          <Link to="/" aria-label="LeafGuard AI home">
            <Logo />
          </Link>
          <Link to="/register" className="text-sm font-semibold text-brand-primary hover:text-brand-accent">
            Back to registration
          </Link>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-5 sm:px-8 py-10 sm:py-14">
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight mb-3">Privacy Notice</h1>
        <p className="text-sm text-brand-muted mb-8">
          Version {VERSION} · Effective from {EFFECTIVE_DATE}
        </p>

        <div className="bg-white border border-brand-input-border rounded-2xl shadow-input p-5 sm:p-6 mb-10">
          <h2 className="font-bold mb-2">The short version</h2>
          <List
            items={[
              "We collect only what we need to run LeafGuard AI: your account details, your farm and field details, and the leaf photos you scan.",
              "We use your information to check your crops for disease, give you advice and keep your account safe.",
              "We never sell your information.",
              "Your password is stored in a protected (hashed) form that nobody, including our team, can read.",
              "You can see, correct, download or delete your information at any time.",
            ]}
          />
        </div>

        <Section number={1} title="Who we are">
          <p>
            LeafGuard AI is a crop disease detection and advisory platform for farmers in Pakistan. It is being
            developed by a team of software engineering students as their final year project. In this notice,
            "we", "us" and "our" mean the LeafGuard AI team, and "you" means anyone who uses LeafGuard AI.
          </p>
          <p>
            This notice explains what information we collect, why we collect it, how we protect it and what
            choices you have. Please read it before you create an account.
          </p>
        </Section>

        <Section number={2} title="Information we collect">
          <p>
            <strong>Information you give us when you register:</strong>
          </p>
          <List
            items={[
              "Your full name and email address.",
              "Your password. We keep only a protected (hashed) version of it, never the password itself.",
              "The date you accepted this privacy notice and which version you accepted.",
            ]}
          />
          <p>
            <strong>Information you add while using LeafGuard AI:</strong>
          </p>
          <List
            items={[
              "Your phone number and preferred language (English or Urdu), if you add them to your profile.",
              "Details of your farms and fields, such as their names, crops, size and location.",
              "Photos of crop leaves that you upload or take with your camera, and the crop you select for each scan.",
              "The results of each scan, such as the detected disease, how confident the system is, and the advice shown.",
              "Feedback you give us, and corrections or comments added by plant experts who review a scan.",
            ]}
          />
          <p>
            <strong>Information collected automatically:</strong>
          </p>
          <List
            items={[
              "Basic technical details when you use the service, such as your IP address, browser or device type, and the date and time of your requests.",
              "Records of important account actions, such as sign-ins and password changes, which help us keep accounts secure.",
            ]}
          />
        </Section>

        <Section number={3} title="How we use your information">
          <List
            items={[
              "To create and manage your account, and to confirm your email address.",
              "To let you sign in securely and to protect your account from misuse.",
              "To analyse your leaf photos, detect possible diseases and show you an explanation and advice.",
              "To keep a history of your scans and fields, so you can track the health of your crops over time.",
              "To show disease risk warnings for your fields, based on their location and the weather.",
              "To send you messages about your account, such as verification and password reset emails, and alerts you have chosen to receive.",
              "To let plant experts review scans the system is unsure about, so you get a more reliable answer.",
              "To test and improve the accuracy of our disease detection. When we use scan photos for this, we do not use your name or contact details.",
              "To meet our legal obligations and respond to lawful requests.",
            ]}
          />
          <p>
            We use your information only for these purposes. If we ever want to use it for something new, we will
            update this notice and tell you first.
          </p>
        </Section>

        <Section number={4} title="Who we share your information with">
          <p>
            <strong>We never sell your personal information</strong>, and we do not share it with advertisers. We
            share information only in these cases:
          </p>
          <List
            items={[
              "Service providers who help us run LeafGuard AI, such as our cloud hosting provider (Amazon Web Services) and our email delivery service. They may use your information only to provide their service to us.",
              "A weather data service, which receives only the location of your fields, not your name or email, so we can calculate disease risk.",
              "Plant experts on the platform, who can see the photo, crop and scan result of cases sent for review. They cannot see your password.",
              "If you join an organisation account, the administrators of that organisation can see the scans and fields you add to it.",
              "Authorities, when the law requires us to, or when it is needed to protect the safety of our users or the public.",
            ]}
          />
        </Section>

        <Section number={5} title="How we protect your information">
          <List
            items={[
              "All information sent between your device and LeafGuard AI is encrypted (HTTPS).",
              "Passwords are stored only in a hashed form.",
              "Your information is stored on secure cloud servers with access limited to authorised team members.",
              "Each user can see only the screens and data allowed for their role, such as farmer, expert or administrator.",
              "We limit repeated attempts on sign-in and registration forms to block automated attacks.",
            ]}
          />
          <p>
            No online service can be completely secure. If we learn of a security problem that affects your
            information, we will tell you as soon as we can.
          </p>
        </Section>

        <Section number={6} title="How long we keep your information">
          <p>
            We keep your information for as long as your account is open. If you delete your account, we delete
            your personal information and your scan photos from our live systems. Copies may remain in our
            protected backups for a short time before they are overwritten. We may keep scan results that no
            longer identify you, to help improve our disease detection.
          </p>
        </Section>

        <Section number={7} title="Your choices and rights">
          <p>You can:</p>
          <List
            items={[
              "See and correct your profile details at any time in your account.",
              "Change your preferred language between English and Urdu.",
              "Download a copy of your scans and account information.",
              "Delete your account and your information.",
              "Choose which alerts and messages you receive.",
              "Ask us any question about your information, or make a complaint, using the contact details below.",
            ]}
          />
        </Section>

        <Section number={8} title="Browser storage">
          <p>
            LeafGuard AI stores a small amount of information in your browser to keep you signed in and to remember
            your settings, such as your language. We do not use advertising or tracking cookies.
          </p>
        </Section>

        <Section number={9} title="Children">
          <p>
            LeafGuard AI is meant for adults. If you are under 18, please use it only with the permission and help
            of a parent or guardian. If you believe a child has given us information without permission, contact
            us and we will delete it.
          </p>
        </Section>

        <Section number={10} title="Changes to this notice">
          <p>
            We may update this notice as LeafGuard AI grows. Each version has a number and a date at the top of this
            page. If we make important changes, we will tell you by email or inside the app before they take
            effect, and ask you to accept the new version where needed.
          </p>
        </Section>

        <Section number={11} title="Contact us">
          <p>
            If you have any questions about this notice or your information, email us at{" "}
            <a href={`mailto:${CONTACT_EMAIL}`} className="font-semibold text-brand-primary underline underline-offset-4 hover:text-brand-accent">
              {CONTACT_EMAIL}
            </a>
            .
          </p>
        </Section>
      </main>

      <footer className="border-t border-brand-border py-6 text-center text-xs text-brand-muted">
        © 2026 LeafGuard AI. Healthy Crops. Prosperous Farmers.
      </footer>
    </div>
  );
}
