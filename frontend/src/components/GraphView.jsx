import React, { useRef, useEffect } from 'react';
import { Network } from 'vis-network';
import { DataSet } from 'vis-data'; // vis-data est une dépendance séparée pour DataSet

const GraphView = ({ nodes, edges }) => {
    const networkContainer = useRef(null);

    useEffect(() => {
        if (networkContainer.current) {
            const data = {
                nodes: new DataSet(nodes),
                edges: new DataSet(edges)
            };
            const options = {
                // Options de configuration de vis-network
                physics: { enabled: true },
                edges: { smooth: { type: "cubicBezier" } },
            };
            new Network(networkContainer.current, data, options);
        }
    }, [nodes, edges]);

    return <div ref={networkContainer} style={{ width: '100%', height: '600px', border: '1px solid lightgray' }} />;
};

export default GraphView;