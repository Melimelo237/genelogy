import axios from 'axios';

const API_URL = '/api/graph';

export const getCitizenDetails = async (uid) => {
    try {
        const response = await axios.get(`${API_URL}/citoyens/${uid}`);
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};

export const getCitizenRelations = async (uid) => {
    try {
        const response = await axios.get(`${API_URL}/relations/${uid}`);
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};

export const searchUniquePerson = async (name, birthdate, birthplace) => {
    try {
        const response = await axios.get(`${API_URL}/search/person`, {
            params: { name, birthdate, birthplace }
        });
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};

// New function to search by act number
export const getPersonByActNumber = async (num_acte) => {
    try {
        const response = await axios.get(`${API_URL}/search/by-act`, {
            params: { num_acte }
        });
        return response.data;
    } catch (error) {
        throw error.response.data;
    }
};