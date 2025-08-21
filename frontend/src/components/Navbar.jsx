"use client"

import { Link, useLocation } from "react-router-dom"
import { Network, Home, GitBranch, BarChart3, History, Search, User, Bell } from "lucide-react"

const Navbar = () => {
  const location = useLocation()

  const navItems = [
    { name: "Accueil", path: "/", icon: Home, description: "Page d'accueil" },
    { name: "Arbre", path: "/graph", icon: GitBranch, description: "Explorer l'arbre généalogique" },
    { name: "Statistiques", path: "/stats", icon: BarChart3, description: "Données démographiques" },
    { name: "Historique", path: "/history", icon: History, description: "Recherches récentes" },
    { name: "Recherche", path: "/search", icon: Search, description: "Rechercher des personnes" },
  ]

  return (
    <nav className="relative flex items-center justify-between py-4 px-8 bg-gradient-to-r from-slate-50/95 via-white/90 to-gray-50/95 backdrop-blur-xl border-b border-emerald-200/30 shadow-lg">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-2 -left-2 w-32 h-32 bg-emerald-500/5 rounded-full blur-2xl"></div>
        <div className="absolute -bottom-2 -right-2 w-40 h-40 bg-teal-500/5 rounded-full blur-2xl"></div>
      </div>

      <div className="relative flex items-center gap-3 z-10 group">
        <div className="relative">
          <Network className="h-8 w-8 text-emerald-600 group-hover:text-emerald-700 transition-colors duration-200" />
          <div className="absolute inset-0 h-8 w-8 bg-emerald-500/20 rounded-lg blur-md opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
        </div>
        <span className="text-xl font-semibold bg-gradient-to-r from-gray-800 to-emerald-800 bg-clip-text text-transparent">
          Explorateur Généalogique
        </span>
      </div>

      <div className="relative flex items-center gap-8 z-10">
        {navItems.map((item) => {
          const IconComponent = item.icon
          const isActive = location.pathname === item.path

          return (
            <Link
              key={item.path}
              to={item.path}
              className={`relative group flex items-center gap-2 px-3 py-2 rounded-lg text-base font-medium transition-all duration-200 hover:scale-105 ${
                isActive
                  ? "text-orange-500 font-semibold bg-orange-50/50"
                  : "text-gray-700 hover:text-emerald-600 hover:bg-emerald-50/30"
              }`}
              title={item.description}
            >
              <IconComponent
                className={`h-4 w-4 ${isActive ? "text-orange-500" : "text-gray-500 group-hover:text-emerald-600"} transition-colors duration-200`}
              />
              {item.name}

              {isActive && (
                <div className="absolute -bottom-1 left-1/2 transform -translate-x-1/2 w-6 h-0.5 bg-gradient-to-r from-orange-400 to-orange-600 rounded-full"></div>
              )}

              <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/0 via-emerald-500/5 to-emerald-500/0 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
            </Link>
          )
        })}
      </div>

      <div className="relative flex items-center gap-3 z-10">
        <button
          className="relative p-2 text-gray-600 hover:text-emerald-600 hover:bg-emerald-50/50 rounded-lg transition-all duration-200 group"
          title="Notifications"
        >
          <Bell className="h-5 w-5" />
          <div className="absolute top-1 right-1 w-2 h-2 bg-orange-500 rounded-full animate-pulse"></div>
          <div className="absolute inset-0 bg-emerald-500/10 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
        </button>

        <button
          className="flex items-center gap-2 px-3 py-2 text-gray-700 hover:text-emerald-600 hover:bg-emerald-50/50 rounded-lg transition-all duration-200 group"
          title="Profil utilisateur"
        >
          <User className="h-5 w-5" />
          <span className="text-sm font-medium">Profil</span>
          <div className="absolute inset-0 bg-emerald-500/10 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
        </button>
      </div>
    </nav>
  )
}

export default Navbar
