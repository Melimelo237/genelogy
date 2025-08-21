"use client"

import { useRef, useEffect, useState } from "react"
import * as d3 from "d3"

const GraphViewD3 = ({ data, onLoadRelations }) => {
  const svgRef = useRef(null)
  const [selectedNode, setSelectedNode] = useState(null)
  const [nodeDetails, setNodeDetails] = useState(null)
  const [expandedNodes, setExpandedNodes] = useState(new Set())
  const [loadingNodes, setLoadingNodes] = useState(new Set())
  const simulation = useRef(null)

  const hasMoreRelations = (d) =>
    d.hasMoreRelations || (d.relationCount && d.relationCount > (d.loadedRelations || 0))

  const truncateText = (text, maxLength) =>
    text && text.length > maxLength ? text.substring(0, maxLength) + "..." : text

  // Dragging functions
  const dragstarted = (event, d) => {
    if (!event.active) simulation.current.alphaTarget(0.3).restart()
    d.fx = d.x
    d.fy = d.y
  }
  const dragged = (event, d) => {
    d.fx = event.x
    d.fy = event.y
  }
  const dragended = (event, d) => {
    if (!event.active) simulation.current.alphaTarget(0)
    d.fx = null
    d.fy = null
  }

  useEffect(() => {
    if (!data || !svgRef.current) return

    const width = 1200
    const height = 800
    const svg = d3.select(svgRef.current)

    svg.selectAll("*").remove()
    svg
      .attr("width", width)
      .attr("height", height)
      .style("background", "linear-gradient(135deg, #0f172a, #1e293b)")
      .style("border-radius", "12px")

    const g = svg.append("g")

    // zoom/pan
    svg.call(
      d3.zoom().scaleExtent([0.1, 4]).on("zoom", (event) => {
        g.attr("transform", event.transform)
      }),
    )

    const nodes = data.nodes || []
    const links = data.links || []

    // Force simulation
    simulation.current = d3
      .forceSimulation(nodes)
      .force("link", d3.forceLink(links).id((d) => d.id).distance(160))
      .force("charge", d3.forceManyBody().strength(-700))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius(90))

    const defs = svg.append("defs")
    const createNodeGradient = (id, color1, color2) => {
      const gradient = defs
        .append("linearGradient")
        .attr("id", id)
        .attr("x1", "0%")
        .attr("y1", "0%")
        .attr("x2", "100%")
        .attr("y2", "100%")

      gradient.append("stop").attr("offset", "0%").attr("stop-color", color1)
      gradient.append("stop").attr("offset", "100%").attr("stop-color", color2)
    }

    // Node color states
    createNodeGradient("defaultNode", "#1e293b", "#334155")
    createNodeGradient("selectedNode", "#059669", "#10b981")
    createNodeGradient("expandableNode", "#dc2626", "#ef4444")
    createNodeGradient("loadingNode", "#d97706", "#f59e0b")

    // Links (relations)
    const link = g
      .append("g")
      .selectAll("line")
      .data(links)
      .enter()
      .append("line")
      .attr("stroke", "#64748b")
      .attr("stroke-opacity", 0.6)
      .attr("stroke-width", 2)

    // Labels for relations
    const linkLabels = g
      .append("g")
      .selectAll("text")
      .data(links)
      .enter()
      .append("text")
      .attr("font-size", "10px")
      .attr("fill", "#f8fafc")
      .attr("stroke", "#0f172a")
      .attr("stroke-width", 0.3)
      .text((d) => d.type || "RELATION")

    // Nodes
    const node = g
      .append("g")
      .selectAll("g")
      .data(nodes)
      .enter()
      .append("g")
      .attr("class", "node")
      .style("cursor", "pointer")
      .call(d3.drag().on("start", dragstarted).on("drag", dragged).on("end", dragended))

    node
      .append("rect")
      .attr("width", 180)
      .attr("height", 100)
      .attr("x", -90)
      .attr("y", -50)
      .attr("rx", 15)
      .attr("ry", 15)
      .style("fill", (d) => getNodeGradient(d))
      .style("stroke", (d) => getNodeBorderColor(d))
      .style("stroke-width", 3)

    // Expand indicator
    node
      .append("circle")
      .attr("cx", 70)
      .attr("cy", -35)
      .attr("r", 8)
      .style("fill", (d) => (hasMoreRelations(d) ? "#ef4444" : "transparent"))
      .style("stroke", (d) => (hasMoreRelations(d) ? "#ffffff" : "transparent"))
      .style("stroke-width", 2)

    // Node labels
    const textGroup = node.append("g").attr("text-anchor", "middle")

    textGroup
      .append("text")
      .attr("y", -15)
      .style("fill", "#ffffff")
      .style("font-size", "14px")
      .style("font-weight", "bold")
      .text((d) => truncateText(d.noms_complet || d.name || "Inconnu", 20))

    textGroup
      .append("text")
      .attr("y", 5)
      .style("fill", "#cbd5e1")
      .style("font-size", "11px")
      .text((d) => d.date_naiss || "Date inconnue")

    textGroup
      .append("text")
      .attr("y", 20)
      .style("fill", "#94a3b8")
      .style("font-size", "10px")
      .text((d) => truncateText(d.lieu_naiss || "Lieu inconnu", 25))

    // Node click
    node.on("click", async (event, d) => {
      event.stopPropagation()
      setSelectedNode(d)
      setNodeDetails(d)

      if (!expandedNodes.has(d.id) && hasMoreRelations(d)) {
        setLoadingNodes((prev) => new Set([...prev, d.id]))
        try {
          if (onLoadRelations) {
            await onLoadRelations(d.id)
            setExpandedNodes((prev) => new Set([...prev, d.id]))
          }
        } catch (error) {
          console.error("Erreur lors du chargement des relations:", error)
        } finally {
          setLoadingNodes((prev) => {
            const newSet = new Set(prev)
            newSet.delete(d.id)
            return newSet
          })
        }
      }
      updateNodeStates()
    })

    simulation.current.on("tick", () => {
      link
        .attr("x1", (d) => d.source.x)
        .attr("y1", (d) => d.source.y)
        .attr("x2", (d) => d.target.x)
        .attr("y2", (d) => d.target.y)

      linkLabels
        .attr("x", (d) => (d.source.x + d.target.x) / 2)
        .attr("y", (d) => (d.source.y + d.target.y) / 2)

      node.attr("transform", (d) => `translate(${d.x},${d.y})`)
    })

    const getNodeGradient = (d) => {
      if (loadingNodes.has(d.id)) return "url(#loadingNode)"
      if (selectedNode?.id === d.id) return "url(#selectedNode)"
      if (hasMoreRelations(d)) return "url(#expandableNode)"
      return "url(#defaultNode)"
    }

    const getNodeBorderColor = (d) => {
      if (loadingNodes.has(d.id)) return "#f59e0b"
      if (selectedNode?.id === d.id) return "#10b981"
      if (hasMoreRelations(d)) return "#ef4444"
      return "#64748b"
    }

    const updateNodeStates = () => {
      node
        .select("rect")
        .style("fill", (d) => getNodeGradient(d))
        .style("stroke", (d) => getNodeBorderColor(d))
    }

    return () => {
      if (simulation.current) simulation.current.stop()
    }
  }, [data, selectedNode, expandedNodes, loadingNodes, onLoadRelations])

  return (
    <div className="relative w-full h-full">
      <svg ref={svgRef} className="w-full h-full" />

      {/* Node details */}
      {nodeDetails && (
        <div className="absolute top-4 right-4 w-80 bg-slate-900/95 border border-slate-700 rounded-lg p-4 text-white">
          <div className="flex justify-between items-start mb-3">
            <h3 className="text-lg font-bold text-emerald-400">Détails du nœud</h3>
            <button onClick={() => setNodeDetails(null)} className="text-slate-400 hover:text-white">
              ✕
            </button>
          </div>
          <div className="space-y-2 text-sm">
            <div><span className="text-slate-400">Nom:</span> {nodeDetails.noms_complet || "Inconnu"}</div>
            <div><span className="text-slate-400">ID:</span> {nodeDetails.uid || nodeDetails.id}</div>
            <div><span className="text-slate-400">Naissance:</span> {nodeDetails.date_naiss || "Inconnue"}</div>
            <div><span className="text-slate-400">Lieu:</span> {nodeDetails.lieu_naiss || "Inconnu"}</div>
            <div><span className="text-slate-400">Sexe:</span> {nodeDetails.sexe || "Inconnu"}</div>
            {nodeDetails.profession && <div><span className="text-slate-400">Profession:</span> {nodeDetails.profession}</div>}
            {nodeDetails.date_deces && <div><span className="text-slate-400">Décès:</span> {nodeDetails.date_deces}</div>}
          </div>
          {nodeDetails && hasMoreRelations(nodeDetails) && !expandedNodes.has(nodeDetails.id) && (
            <div className="mt-3 pt-3 border-t border-slate-700">
              <div className="text-xs text-amber-400">🔍 Cliquez sur ce nœud pour explorer ses relations</div>
            </div>
          )}
        </div>
      )}

      {/* Legend */}
      <div className="absolute bottom-4 left-4 bg-slate-900/90 rounded-lg p-3 text-white text-xs">
        <div className="space-y-1">
          <div className="flex items-center gap-2"><div className="w-3 h-3 bg-gradient-to-r from-red-600 to-red-400 rounded"></div><span>Nœud expandable</span></div>
          <div className="flex items-center gap-2"><div className="w-3 h-3 bg-gradient-to-r from-emerald-600 to-emerald-400 rounded"></div><span>Nœud sélectionné</span></div>
          <div className="flex items-center gap-2"><div className="w-3 h-3 bg-gradient-to-r from-amber-600 to-amber-400 rounded"></div><span>Chargement...</span></div>
        </div>
      </div>
    </div>
  )
}

export default GraphViewD3