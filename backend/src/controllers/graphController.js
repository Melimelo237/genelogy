import { getPersonByUID, getDirectRelationships, searchUniquePerson, getPersonByActNumber } from '../services/graphService.js';

export const getCitizenDetails = async (req, res) => {
    try {
        const { uid } = req.params;
        const person = await getPersonByUID(uid);
        if (!person) {
            return res.status(404).json({ message: 'Citoyen non trouvé' });
        }
        res.json(person);
    } catch (error) {
        res.status(500).json({ error: 'Erreur serveur lors de la récupération des informations du citoyen.' });
    }
};

export const getCitizenRelations = async (req, res) => {
    try {
        const { uid } = req.params;
        const relations = await getDirectRelationships(uid);
        if (!relations) {
            return res.status(404).json({ message: 'Relations non trouvées pour cet individu' });
        }
        res.json(relations);
    } catch (error) {
        res.status(500).json({ error: 'Erreur serveur lors de la récupération des relations.' });
    }
};

export const searchUniqueCitizen = async (req, res) => {
    try {
        const { name, birthdate, birthplace } = req.query;
        if (!name || !birthdate || !birthplace) {
            return res.status(400).json({ message: "Les paramètres 'name', 'birthdate' et 'birthplace' sont requis." });
        }
        const person = await searchUniquePerson(name.toUpperCase(), birthdate, birthplace.toUpperCase());
        if (!person) {
            // Le citoyen n'est pas dans le système, le frontend doit proposer la soumission de documents
            return res.status(404).json({ message: "Cette identité n'est pas encore connue par le système." });
        }
        res.json(person);
    } catch (error) {
        res.status(500).json({ error: 'Erreur serveur lors de la recherche du citoyen.' });
    }
};

export const searchByActNumber = async (req, res) => {
    try {
        const { num_acte } = req.query;
        if (!num_acte) {
            return res.status(400).json({ message: "Le paramètre 'num_acte' est manquant." });
        }
        const person = await getPersonByActNumber(num_acte);
        if (!person) {
            return res.status(404).json({ message: "Le numéro d'acte n'est pas reconnu par le système." });
        }
        res.json(person);
    } catch (error) {
        res.status(500).json({ error: 'Erreur serveur lors de la recherche par numéro d\'acte.' });
    }
};