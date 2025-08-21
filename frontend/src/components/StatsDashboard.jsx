import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const StatsDashboard = ({ data }) => {
    // data = { births: [], sexes: [] }
    return (
        <div style={{ padding: '20px' }}>
            <h3>Répartition des naissances par année</h3>
            <ResponsiveContainer width="100%" height={300}>
                <BarChart data={data.births}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="annee" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="count" fill="#8884d8" name="Nombre de naissances" />
                </BarChart>
            </ResponsiveContainer>
            
            <h3>Répartition par sexe</h3>
            {/* TODO: Créer un graphique à secteurs pour les sexes */}
        </div>
    );
};

export default StatsDashboard;