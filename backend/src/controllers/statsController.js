//statsController.js

// J'ai renommé getDemographicStats du service pour éviter la confusion
import { getBirthsByYear, getSexeStats, getBirthsByPeriod, predictBirths } from '../services/statsService.js';

// Ce contrôleur gère la route /demographie en combinant les deux appels de service.
export const getDemographicStats = async (req, res) => {
    try {
        const births = await getBirthsByYear();
        const sexes = await getSexeStats();
        // Renvoie un seul objet contenant les deux ensembles de données
        res.json({ births, sexes });
    } catch (error) {
        // En cas d'erreur, le serveur renvoie un statut 500
        console.error('Erreur serveur lors de la récupération des statistiques :', error);
        res.status(500).json({ error: 'Erreur serveur lors de la récupération des statistiques.' });
    }
};

export const getPeriodStats = async (req, res) => {
    try {
        const { start_date, end_date } = req.query;
        if (!start_date || !end_date) {
            return res.status(400).json({ message: "Les paramètres 'start_date' et 'end_date' sont requis." });
        }
        const births = await getBirthsByPeriod(start_date, end_date);
        res.json({ births });
    } catch (error) {
        console.error('Erreur serveur lors de la récupération des statistiques par période :', error);
        res.status(500).json({ error: 'Erreur serveur lors de la récupération des statistiques par période.' });
    }
};

// Contrôleur pour la prédiction IA
export const getPrediction = async (req, res) => {
    try {
        const { years, location } = req.query;
        if (!years || !location) {
            return res.status(400).json({ message: "Les paramètres 'years' et 'location' sont requis." });
        }
        const prediction = await predictBirths(years, location);
        res.json(prediction);
    } catch (error) {
        console.error('Erreur serveur lors de la prédiction :', error);
        res.status(500).json({ error: 'Erreur serveur lors de la prédiction.' });
    }
};