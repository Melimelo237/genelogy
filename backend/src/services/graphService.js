import { neo4jDriver } from '../config/db.js';

// Récupère les informations d'un individu par son UID
export const getPersonByUID = async (uid) => {
    const session = neo4jDriver.session();
    try {
        const result = await session.run(
            'MATCH (p:Person {uid: $uid}) RETURN p',
            { uid }
        );
        return result.records[0] ? result.records[0].get('p').properties : null;
    } finally {
        await session.close();
    }
};

// Récupère les relations directes d'un individu avec comptage
export const getDirectRelationships = async (uid) => {
    const session = neo4jDriver.session();
    try {
        const result = await session.run(
            `MATCH (p:Person {uid: $uid})
             OPTIONAL MATCH (p)-[r:PERE_DE|MERE_DE|FILS_DE|FILLE_DE]->(related)
             WITH p, related, type(r) AS relation_type
             OPTIONAL MATCH (p)-[allR]->(:Person)
             WITH p, related, relation_type, count(allR) AS totalRelations
             RETURN p AS target, related, relation_type, totalRelations`,
            { uid }
        );

        const nodes = [];
        const relationships = [];
        const processedNodes = new Set();
        let relationCount = 0;

        result.records.forEach(record => {
            const person = record.get('target').properties;
            relationCount = record.get('totalRelations').toNumber?.() || 0;

            if (!processedNodes.has(person.uid)) {
                nodes.push({
                    ...person,
                    relationCount,
                    loadedRelations: 0 // sera mis à jour côté frontend
                });
                processedNodes.add(person.uid);
            }

            const relatedNode = record.get('related');
            if (relatedNode) {
                const relatedPerson = relatedNode.properties;
                if (!processedNodes.has(relatedPerson.uid)) {
                    nodes.push({
                        ...relatedPerson,
                        relationCount: 0, // on peut recalculer si besoin
                        loadedRelations: 0
                    });
                    processedNodes.add(relatedPerson.uid);
                }
                relationships.push({
                    source: person.uid,
                    target: relatedPerson.uid,
                    type: record.get('relation_type')
                });
            }
        });

        return { nodes, relationships };
    } finally {
        await session.close();
    }
};

// Recherche unique d'un citoyen par ses informations
export const searchUniquePerson = async (name, birthdate, birthplace) => {
    const session = neo4jDriver.session();
    try {
        const result = await session.run(
            `MATCH (p:Person)
             WHERE p.noms_complet = $name
             AND p.date_naiss = date($birthdate)
             AND p.lieu_naiss = $birthplace
             RETURN p LIMIT 1`,
            { name, birthdate, birthplace }
        );
        return result.records[0] ? result.records[0].get('p').properties : null;
    } finally {
        await session.close();
    }
};


// Recherche un individu par son numéro d'acte
export const getPersonByActNumber = async (num_acte) => {
    const session = neo4jDriver.session();
    try {
        const result = await session.run(
            'MATCH (p:Person {num_acte: $num_acte}) RETURN p LIMIT 1',
            { num_acte }
        );
        return result.records[0] ? result.records[0].get('p').properties : null;
    } finally {
        await session.close();
    }
};