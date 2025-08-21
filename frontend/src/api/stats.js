// stats.js

import axios from 'axios';

const API_URL = '/api/stats';


export const getDemographicStats = async () => {
    try {
        const response = await axios.get(`${API_URL}/demographie`);
        return response.data;
    } catch (error) {
        console.error('Erreur lors de la récupération des statistiques démographiques:', error);
        throw error.response?.data || new Error('Impossible de charger les statistiques.');
    }
};

export const getPeriodStats = async (startDate, endDate) => {
    try {
        const response = await axios.get(`${API_URL}/births-by-period`, {
            params: { start_date: startDate, end_date: endDate }
        });
        return response.data;
    } catch (error) {
        console.error('Erreur lors de la récupération des statistiques par période:', error);
        throw error.response?.data || new Error('Impossible de charger les statistiques par période.');
    }
};

export const getPrediction = async (years, location) => {
    try {
        const response = await axios.get(`${API_URL}/predict`, {
            params: { years, location }
        });
        return response.data;
    } catch (error) {
        console.error('Erreur lors de la prédiction:', error);
        throw error.response?.data || new Error('Impossible de charger la prédiction.');
    }
};
