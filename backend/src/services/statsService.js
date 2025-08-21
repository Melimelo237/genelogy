import { pgPool } from '../config/db.js';

// Récupère les statistiques de naissances par an
export const getBirthsByYear = async () => {
    const result = await pgPool.query('SELECT EXTRACT(YEAR FROM date_naiss) AS annee, COUNT(*) FROM backup GROUP BY annee ORDER BY annee');
    return result.rows;
};

// Récupère les statistiques par sexe
export const getSexeStats = async () => {
    const result = await pgPool.query('SELECT sexe, COUNT(*) FROM backup GROUP BY sexe');
    return result.rows;
};

// Récupère le nombre de naissances sur une période
export const getBirthsByPeriod = async (start_date, end_date) => {
    const result = await pgPool.query(
        `SELECT EXTRACT(YEAR FROM date_naiss) AS annee, COUNT(*)
         FROM backup
         WHERE date_naiss >= $1 AND date_naiss <= $2
         GROUP BY annee ORDER BY annee`,
        [start_date, end_date]
    );
    return result.rows;
};

// Modèle de prédiction des naissances (placeholder)
export const predictBirths = async (years, location) => {
    //
    // TODO : Mettez ici la logique de chargement et d'exécution de votre modèle IA
    // Le modèle pourrait être un fichier Python appelé avec un subprocess ou un service externe
    //
    // Exemple de réponse pour le test :
    const predictionData = {
        years_to_predict: years,
        location: location,
        predicted_births: Math.floor(Math.random() * 100000)
    };
    return predictionData;
};