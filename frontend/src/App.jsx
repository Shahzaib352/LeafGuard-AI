import { BrowserRouter, Route, Routes } from "react-router";

import SetupCheckPage from "./pages/SetupCheckPage.jsx";
import NotFoundPage from "./pages/NotFoundPage.jsx";

// All pages of the app are listed here. Each story adds its own page,
// for example <Route path="/register" element={<RegisterPage />} />
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<SetupCheckPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  );
}
