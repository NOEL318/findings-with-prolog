import { Routes, Route, NavLink, Navigate } from "react-router-dom";
import Header from "@/components/Header";
import Home from "@/pages/Home";
import Recommend from "@/pages/Recommend";
import Refine from "@/pages/Refine";
import Profile from "@/pages/Profile";
import MathPage from "@/pages/Math";
import Catalog from "@/pages/Catalog";

export default function App() {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <Header />
      <main className="container mx-auto flex-1 py-8">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/recommend" element={<Recommend />} />
          <Route path="/refine" element={<Refine />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/catalog" element={<Catalog />} />
          <Route path="/math" element={<MathPage />} />
          <Route path="/history" element={<Navigate to="/profile" replace />} />
        </Routes>
      </main>
      <footer className="border-t">
        <div className="container mx-auto flex items-center justify-between py-4 text-xs text-muted-foreground">
          <span>MovieMood — recomendador híbrido</span>
          <NavLink
            to="/math"
            className={({ isActive }) =>
              isActive
                ? "text-foreground font-medium"
                : "hover:text-foreground transition-colors"
            }
          >
            Fórmulas y notación
          </NavLink>
        </div>
      </footer>
    </div>
  );
}
