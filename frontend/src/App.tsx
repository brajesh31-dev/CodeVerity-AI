import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import Header from "./components/Header";
import Review from "./pages/Review";
import Queue from "./pages/Queue";
import How from "./pages/How";

function NotFound() {
  return (
    <div className="card mx-auto max-w-md px-6 py-14 text-center">
      <p className="label">404</p>
      <h1 className="mt-2 text-2xl font-extrabold">Page not found</h1>
      <p className="mt-2 text-sm text-muted">That page doesn't exist.</p>
      <Link to="/" className="btn-primary mt-6">Back to review</Link>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-pill focus:bg-primary focus:px-4 focus:py-2 focus:text-white">Skip to content</a>
      <Header />
      <main id="main" className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-12">
        <Routes>
          <Route path="/" element={<Review />} />
          <Route path="/queue" element={<Queue />} />
          <Route path="/how" element={<How />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <footer className="border-t border-line py-8 text-center">
        <p className="font-headline text-sm font-bold text-ink">CodeVerity AI · Maintained by Brajesh Kumar</p>
        <div className="mt-2 flex flex-wrap justify-center gap-x-4 gap-y-2 px-4 text-sm text-primary">
          <a href="https://brajesh31.com/" target="_blank" rel="noreferrer">Portfolio</a>
          <a href="https://github.com/brajesh31-dev/CodeVerity-AI" target="_blank" rel="noreferrer">Source code</a>
          <a href="https://github.com/brajesh31-dev/CodeVerity-AI/blob/main/LICENSE" target="_blank" rel="noreferrer">MIT License</a>
          <a href="https://github.com/brajesh31-dev/CodeVerity-AI/blob/main/PROVENANCE.md" target="_blank" rel="noreferrer">Project provenance</a>
        </div>
        <p className="hint mt-3 px-4">AI reviews are a first pass; mentors have the final say.</p>
      </footer>
    </BrowserRouter>
  );
}
