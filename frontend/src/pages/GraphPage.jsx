"use client"

import { useState } from "react"
import { searchUniquePerson, getPersonByActNumber, getCitizenRelations } from "../api/graph"
import GraphViewD3 from "../components/GraphViewD3"
import { transformToD3Tree } from "../utils/dataTransformer"
import { Link } from "react-router-dom"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Search, Users, FileText, TreePine, Sparkles, Network, Eye } from "lucide-react"

const GraphPage = () => {
  const [name, setName] = useState("")
  const [birthdate, setBirthdate] = useState("")
  const [birthplace, setBirthplace] = useState("")
  const [actNumber, setActNumber] = useState("")
  const [graphData, setGraphData] = useState(null)
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)
  const [recentSearches, setRecentSearches] = useState([])
  const [searchHistory, setSearchHistory] = useState(false)

  const loadInitialGraph = async (person) => {
    const relations = await getCitizenRelations(person.uid)
    const d3Data = transformToD3Tree(relations.nodes, relations.relationships, person.uid)
    setGraphData(d3Data)

    const searchEntry = {
      id: Date.now(),
      name: person.name || `${person.firstName} ${person.lastName}`,
      timestamp: new Date().toLocaleString(),
      person,
    }
    setRecentSearches((prev) => [searchEntry, ...prev.slice(0, 4)])
  }

  const handleSearchByName = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const foundPerson = await searchUniquePerson(name, birthdate, birthplace)
      if (foundPerson) {
        await loadInitialGraph(foundPerson)
        setError("")
      } else {
        setGraphData(null)
        setError("Cette identité n'est pas encore connue. Soumettez un document pour enregistrement.")
      }
    } catch (err) {
      setError(err.message || "Erreur lors de la recherche.")
    } finally {
      setLoading(false)
    }
  }

  const handleSearchByAct = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const foundPerson = await getPersonByActNumber(actNumber)
      if (foundPerson) {
        await loadInitialGraph(foundPerson)
        setError("")
      } else {
        setGraphData(null)
        setError("Le numéro d'acte n'est pas reconnu par le système.")
      }
    } catch (err) {
      setError(err.message || "Erreur lors de la recherche.")
    } finally {
      setLoading(false)
    }
  }

  const handleNodeClick = async (node) => {
    if (node.children) {
      node._children = node.children
      node.children = null
    } else {
      if (node._children) {
        node.children = node._children
        node._children = null
      } else {
        try {
          const relations = await getCitizenRelations(node.data.uid)
          const directChildren = relations.nodes.filter((n) =>
            relations.relationships.some((r) => r.source === node.data.uid && r.target === n.uid),
          )
          node.children = directChildren.map((child) => ({ data: child }))
        } catch (err) {
          console.error("Erreur lors du chargement des relations:", err)
        }
      }
    }
    setGraphData({ ...graphData })
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-emerald-950 to-teal-900 relative overflow-hidden">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(16,185,129,0.1),transparent_50%)] animate-pulse"></div>
      <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-br from-emerald-500/5 via-transparent to-teal-500/5"></div>
      <div className="absolute top-1/4 right-1/4 w-96 h-96 bg-emerald-400/10 rounded-full blur-3xl animate-pulse"></div>
      <div className="absolute bottom-1/4 left-1/4 w-80 h-80 bg-teal-400/10 rounded-full blur-3xl animate-pulse delay-1000"></div>

      <div className="relative z-10 max-w-7xl mx-auto space-y-8 p-6">
        <div className="text-center space-y-6 animate-fade-in-up">
          <div className="flex items-center justify-center gap-6 mb-8">
            <div className="relative group">
              <div className="absolute -inset-4 bg-gradient-to-r from-emerald-400 to-teal-400 rounded-full blur-lg opacity-30 group-hover:opacity-50 transition-opacity duration-500"></div>
              <div className="relative p-4 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-2xl shadow-2xl">
                <TreePine className="h-16 w-16 text-white drop-shadow-lg" />
                <div className="absolute -top-2 -right-2 w-6 h-6 bg-gradient-to-r from-yellow-400 to-orange-500 rounded-full animate-bounce shadow-lg">
                  <Sparkles className="h-4 w-4 text-white m-1" />
                </div>
              </div>
            </div>
            <div className="space-y-4">
              <h1 className="text-6xl font-bold bg-gradient-to-r from-emerald-300 via-teal-200 to-emerald-400 bg-clip-text text-transparent drop-shadow-2xl">
                Exploration Généalogique
              </h1>
              <div className="flex items-center justify-center gap-2">
                <div className="h-1 w-20 bg-gradient-to-r from-transparent via-emerald-400 to-transparent rounded-full animate-pulse"></div>
                <Network className="h-6 w-6 text-emerald-400 animate-spin-slow" />
                <div className="h-1 w-20 bg-gradient-to-r from-transparent via-teal-400 to-transparent rounded-full animate-pulse delay-500"></div>
              </div>
            </div>
          </div>
          <div className="max-w-4xl mx-auto p-6 bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10 shadow-2xl">
            <p className="text-emerald-100 text-xl leading-relaxed">
              Découvrez votre histoire familiale à travers notre plateforme interactive d'arbres généalogiques.
              <span className="block text-lg text-emerald-300 font-medium mt-3 flex items-center justify-center gap-2">
                <Eye className="h-4 w-4 inline mr-2" />
                Explorez les liens qui unissent les générations
              </span>
            </p>
          </div>
        </div>

        {recentSearches.length > 0 && (
          <Card className="bg-white/10 backdrop-blur-xl border-emerald-300/20 shadow-2xl hover:shadow-emerald-500/20 transition-all duration-500">
            <CardHeader className="pb-4">
              <CardTitle className="text-emerald-200 text-xl flex items-center gap-3">
                <div className="p-2 bg-emerald-500/20 rounded-lg">
                  <Users className="h-6 w-6 text-emerald-300" />
                </div>
                Recherches Récentes
                <div className="ml-auto w-2 h-2 bg-emerald-400 rounded-full animate-pulse"></div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-3">
                {recentSearches.map((search, index) => (
                  <Button
                    key={search.id}
                    variant="outline"
                    size="sm"
                    className="bg-white/10 hover:bg-emerald-500/20 border-emerald-300/30 text-emerald-200 hover:text-white transition-all duration-300 hover:scale-105 hover:shadow-lg backdrop-blur-sm"
                    onClick={() => loadInitialGraph(search.person)}
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 bg-emerald-400 rounded-full"></div>
                      {search.name}
                      <span className="ml-2 text-xs text-emerald-300/70">{search.timestamp.split(",")[0]}</span>
                    </div>
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Search by Name Form */}
          <Card className="bg-white/10 backdrop-blur-2xl shadow-2xl hover:shadow-emerald-500/20 transition-all duration-700 border border-emerald-300/20 hover:border-emerald-300/40 group">
            <CardHeader className="pb-6 bg-gradient-to-br from-emerald-600/80 to-teal-600/80 text-white rounded-t-lg backdrop-blur-sm">
              <CardTitle className="flex items-center gap-4 text-xl">
                <div className="p-3 bg-white/20 rounded-xl group-hover:bg-white/30 transition-all duration-300 group-hover:scale-110">
                  <Users className="h-7 w-7" />
                </div>
                <div>
                  <div>Recherche par Identité</div>
                  <div className="text-sm text-emerald-100 font-normal">Recherche avancée</div>
                </div>
              </CardTitle>
              <CardDescription className="text-emerald-50/90 text-base">
                Recherchez une personne par son nom complet, date et lieu de naissance
              </CardDescription>
            </CardHeader>
            <CardContent className="p-8 space-y-6">
              <form onSubmit={handleSearchByName} className="space-y-8">
                <div className="space-y-4">
                  <Label htmlFor="name" className="text-emerald-200 font-semibold text-base flex items-center gap-2">
                    <div className="w-1 h-4 bg-emerald-400 rounded-full"></div>
                    Nom complet
                  </Label>
                  <Input
                    id="name"
                    type="text"
                    placeholder="Ex: Jean Dupont"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                    className="h-14 bg-white/10 border-emerald-300/30 focus:border-emerald-400 focus:ring-emerald-300/50 transition-all duration-300 text-white placeholder:text-emerald-200/60 backdrop-blur-sm hover:bg-white/15"
                  />
                </div>
                <div className="space-y-4">
                  <Label
                    htmlFor="birthdate"
                    className="text-emerald-200 font-semibold text-base flex items-center gap-2"
                  >
                    <div className="w-1 h-4 bg-teal-400 rounded-full"></div>
                    Date de naissance
                  </Label>
                  <Input
                    id="birthdate"
                    type="date"
                    value={birthdate}
                    onChange={(e) => setBirthdate(e.target.value)}
                    required
                    className="h-14 bg-white/10 border-emerald-300/30 focus:border-emerald-400 focus:ring-emerald-300/50 transition-all duration-300 text-white backdrop-blur-sm hover:bg-white/15"
                  />
                </div>
                <div className="space-y-4">
                  <Label
                    htmlFor="birthplace"
                    className="text-emerald-200 font-semibold text-base flex items-center gap-2"
                  >
                    <div className="w-1 h-4 bg-emerald-400 rounded-full"></div>
                    Lieu de naissance
                  </Label>
                  <Input
                    id="birthplace"
                    type="text"
                    placeholder="Ex: Paris, France"
                    value={birthplace}
                    onChange={(e) => setBirthplace(e.target.value)}
                    required
                    className="h-14 bg-white/10 border-emerald-300/30 focus:border-emerald-400 focus:ring-emerald-300/50 transition-all duration-300 text-white placeholder:text-emerald-200/60 backdrop-blur-sm hover:bg-white/15"
                  />
                </div>
                <Button
                  type="submit"
                  className="w-full h-14 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-white font-semibold shadow-2xl hover:shadow-emerald-500/50 transition-all duration-500 transform hover:scale-[1.02] hover:-translate-y-1 border-0"
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent mr-3"></div>
                      Recherche en cours...
                    </>
                  ) : (
                    <>
                      <Search className="h-6 w-6 mr-3" />
                      Rechercher
                      <Sparkles className="h-4 w-4 ml-2 animate-pulse" />
                    </>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>

          {/* Search by Act Number Form */}
          <Card className="bg-white/10 backdrop-blur-2xl shadow-2xl hover:shadow-teal-500/20 transition-all duration-700 border border-teal-300/20 hover:border-teal-300/40 group">
            <CardHeader className="pb-6 bg-gradient-to-br from-teal-600/80 to-emerald-600/80 text-white rounded-t-lg backdrop-blur-sm">
              <CardTitle className="flex items-center gap-4 text-xl">
                <div className="p-3 bg-white/20 rounded-xl group-hover:bg-white/30 transition-all duration-300 group-hover:scale-110">
                  <FileText className="h-7 w-7" />
                </div>
                <div>
                  <div>Recherche par Acte</div>
                  <div className="text-sm text-teal-100 font-normal">Recherche rapide</div>
                </div>
              </CardTitle>
              <CardDescription className="text-teal-50/90 text-base">
                Recherchez directement avec un numéro d'acte officiel
              </CardDescription>
            </CardHeader>
            <CardContent className="p-8">
              <form onSubmit={handleSearchByAct} className="space-y-8">
                <div className="space-y-4">
                  <Label htmlFor="actNumber" className="text-teal-200 font-semibold text-base flex items-center gap-2">
                    <div className="w-1 h-4 bg-teal-400 rounded-full"></div>
                    Numéro d'acte
                  </Label>
                  <Input
                    id="actNumber"
                    type="text"
                    placeholder="Ex: ACT-2023-001234"
                    value={actNumber}
                    onChange={(e) => setActNumber(e.target.value)}
                    required
                    className="h-14 bg-white/10 border-teal-300/30 focus:border-teal-400 focus:ring-teal-300/50 transition-all duration-300 text-white placeholder:text-teal-200/60 backdrop-blur-sm hover:bg-white/15"
                  />
                </div>
                <div className="h-[140px] flex items-end">
                  <Button
                    type="submit"
                    className="w-full h-14 bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 text-white font-semibold shadow-2xl hover:shadow-teal-500/50 transition-all duration-500 transform hover:scale-[1.02] hover:-translate-y-1 border-0"
                    disabled={loading}
                  >
                    {loading ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-2 border-white border-t-transparent mr-3"></div>
                        Recherche en cours...
                      </>
                    ) : (
                      <>
                        <Search className="h-6 w-6 mr-3" />
                        Rechercher par Acte
                        <Sparkles className="h-4 w-4 ml-2 animate-pulse" />
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>

        {error && (
          <Alert className="border-red-400/30 bg-red-900/20 text-red-200 animate-fade-in-up shadow-2xl backdrop-blur-xl border">
            <AlertDescription className="flex items-center justify-between p-2">
              <div className="flex items-center gap-3">
                <div className="w-3 h-3 bg-red-400 rounded-full animate-pulse shadow-lg shadow-red-400/50"></div>
                <span className="font-medium text-lg">{error}</span>
              </div>
              {error.includes("pas encore connue") && (
                <Link to="/submit-document">
                  <Button
                    variant="outline"
                    size="sm"
                    className="ml-4 bg-red-500/20 hover:bg-red-500/30 border-red-400/50 text-red-200 hover:text-white transition-all duration-300 backdrop-blur-sm"
                  >
                    Soumettre un document
                  </Button>
                </Link>
              )}
            </AlertDescription>
          </Alert>
        )}

        {graphData && (
          <Card className="bg-white/5 shadow-2xl animate-fade-in-up border border-emerald-300/20 overflow-hidden backdrop-blur-2xl hover:shadow-emerald-500/20 transition-all duration-700">
            <CardHeader className="bg-gradient-to-r from-emerald-600/90 to-teal-600/90 text-white backdrop-blur-sm relative overflow-hidden">
              <div className="absolute inset-0 bg-gradient-to-r from-emerald-400/20 to-teal-400/20 animate-pulse"></div>
              <div className="relative z-10">
                <CardTitle className="flex items-center gap-4 text-2xl">
                  <div className="p-3 bg-white/20 rounded-xl shadow-lg">
                    <TreePine className="h-8 w-8" />
                  </div>
                  <div>
                    <div className="flex items-center gap-3">
                      Arbre Généalogique Interactif
                      <div className="flex gap-1">
                        <div className="w-2 h-2 bg-yellow-400 rounded-full animate-pulse"></div>
                        <div className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse delay-200"></div>
                        <div className="w-2 h-2 bg-teal-400 rounded-full animate-pulse delay-400"></div>
                      </div>
                    </div>
                    <div className="text-sm text-emerald-100 font-normal mt-1">Visualisation en temps réel</div>
                  </div>
                </CardTitle>
                <CardDescription className="text-emerald-50/90 text-base mt-3 flex items-center gap-2">
                  <Network className="h-5 w-5 animate-spin-slow" />
                  Cliquez sur les nœuds pour explorer les relations familiales • Utilisez la molette pour zoomer
                </CardDescription>
              </div>
            </CardHeader>
            <CardContent className="p-0 bg-gradient-to-br from-slate-900/50 via-emerald-950/30 to-teal-900/50 relative min-h-[600px]">
              <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,rgba(16,185,129,0.1),transparent_70%)]"></div>
              <div className="relative z-10">
                <GraphViewD3 data={graphData} onNodeClick={handleNodeClick} />
              </div>
              <div className="absolute bottom-4 right-4 flex gap-2">
                <div className="px-3 py-2 bg-emerald-500/20 backdrop-blur-sm rounded-lg border border-emerald-400/30 text-emerald-200 text-sm">
                  <Eye className="h-4 w-4 inline mr-2" />
                  Mode Exploration
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {!graphData && !error && (
          <Card className="bg-gradient-to-br from-amber-900/20 to-orange-900/20 border-amber-400/30 backdrop-blur-xl shadow-2xl">
            <CardContent className="p-8">
              <div className="text-center space-y-6">
                <div className="flex items-center justify-center gap-3 text-amber-300 text-2xl font-bold">
                  <Sparkles className="h-8 w-8 animate-pulse" />
                  Conseils de recherche
                  <Sparkles className="h-8 w-8 animate-pulse delay-500" />
                </div>
                <div className="grid md:grid-cols-2 gap-8 text-amber-100">
                  <div className="space-y-4 p-6 bg-white/5 rounded-xl border border-amber-400/20">
                    <div className="font-bold text-lg text-amber-200 flex items-center gap-2">
                      <Users className="h-6 w-6" />
                      Pour une recherche par nom :
                    </div>
                    <ul className="space-y-3 text-amber-200/90">
                      <li className="flex items-start gap-3">
                        <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 flex-shrink-0"></div>
                        Utilisez le nom complet tel qu'il apparaît sur les documents
                      </li>
                      <li className="flex items-start gap-3">
                        <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 flex-shrink-0"></div>
                        Vérifiez l'orthographe et les accents
                      </li>
                      <li className="flex items-start gap-3">
                        <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 flex-shrink-0"></div>
                        La date doit être exacte
                      </li>
                    </ul>
                  </div>
                  <div className="space-y-4 p-6 bg-white/5 rounded-xl border border-amber-400/20">
                    <div className="font-bold text-lg text-amber-200 flex items-center gap-2">
                      <FileText className="h-6 w-6" />
                      Pour une recherche par acte :
                    </div>
                    <ul className="space-y-3 text-amber-200/90">
                      <li className="flex items-start gap-3">
                        <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 flex-shrink-0"></div>
                        Le numéro d'acte se trouve sur le document officiel
                      </li>
                      <li className="flex items-start gap-3">
                        <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 flex-shrink-0"></div>
                        Format généralement : ACT-ANNÉE-NUMÉRO
                      </li>
                      <li className="flex items-start gap-3">
                        <div className="w-2 h-2 bg-amber-400 rounded-full mt-2 flex-shrink-0"></div>
                        Recherche plus rapide et précise
                      </li>
                    </ul>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}

export default GraphPage
