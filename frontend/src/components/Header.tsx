import { Link, NavLink } from "react-router-dom";
import { cn } from "@/lib/utils";
import BackendUrlInput from "./BackendUrlInput";

const navItems = [
  { to: "/", label: "Inicio" },
  { to: "/recommend", label: "Recomendar" },
  { to: "/refine", label: "Buscar" },
  { to: "/profile", label: "Perfil" },
  { to: "/catalog", label: "Catálogo" },
];

export default function Header() {
  return (
    <header className="border-b bg-card">
      <div className="container mx-auto flex flex-col gap-3 py-3 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex items-center gap-6">
          <Link to="/" className="text-xl font-bold tracking-tight">
            MovieMood
          </Link>
          <nav className="flex flex-wrap gap-1">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  cn(
                    "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
                    isActive
                      ? "bg-primary text-primary-foreground"
                      : "text-muted-foreground hover:bg-accent hover:text-accent-foreground",
                  )
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
        <BackendUrlInput />
      </div>
    </header>
  );
}
