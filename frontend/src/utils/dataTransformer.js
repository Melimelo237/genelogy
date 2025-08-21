export const transformToD3Tree = (nodes, relationships, rootId) => {
    // Créez une carte des nœuds pour un accès rapide par ID
    const nodeMap = new Map(nodes.map(node => [node.uid, { data: node, children: null }]));

    const rootNode = nodeMap.get(rootId);
    if (!rootNode) return null;

    // Construit l'arbre en parcourant les relations
    relationships.forEach(rel => {
        const sourceNode = nodeMap.get(rel.source);
        const targetNode = nodeMap.get(rel.target);

        // Si la relation est PERE_DE ou MERE_DE, on ajoute l'enfant au parent
        if (rel.type === 'PERE_DE' || rel.type === 'MERE_DE') {
            if (sourceNode && targetNode) {
                if (!sourceNode.children) {
                    sourceNode.children = [];
                }
                // Si l'enfant n'est pas déjà dans la liste, on l'ajoute
                if (!sourceNode.children.some(child => child.data.uid === targetNode.data.uid)) {
                    sourceNode.children.push(targetNode);
                }
            }
        }
    });

    return rootNode;
};