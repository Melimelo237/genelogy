import axios from 'axios';

const API_URL = '/api/stats';

export const getDemographicStats = async () => {
    try {
        const response = await axios.get(`${API_URL}/demographie`);
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};

export const getPeriodStats = async (startDate, endDate) => {
    try {
        const response = await axios.get(`${API_URL}/births-by-period`, {
            params: { start_date: startDate, end_date: endDate }
        });
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};

export const getPrediction = async (years, location) => {
    try {
        const response = await axios.get(`${API_URL}/predict`, {
            params: { years, location }
        });
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};