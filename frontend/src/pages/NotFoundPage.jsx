import { Link } from "react-router";

import Logo from "../components/Logo.jsx";

export default function NotFoundPage() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-4 p-6 text-center">
      <Logo />
      <h1 className="text-2xl font-bold">Page not found</h1>
      <p className="text-brand-muted text-sm">The page you are looking for does not exist.</p>
      <Link to="/" className="font-semibold text-brand-primary hover:text-brand-accent underline underline-offset-4">
        Go to the start page
      </Link>
    </main>
  );
}
