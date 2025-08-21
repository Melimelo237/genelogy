import React from 'react';
import { 
    BarChart, 
    Bar, 
    XAxis, 
    YAxis, 
    CartesianGrid, 
    Tooltip, 
    Legend, 
    ResponsiveContainer,
    PieChart, 
    Pie, 
    Cell
} from 'recharts';

const StatsDashboard = ({ data }) => {
    // data = { births: [], sexes: [] }
    
    // Définir des couleurs pour les différentes tranches du graphique en secteurs
    const COLORS = ['#0088FE', '#FFBB28']; 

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
            
            <h3 style={{ marginTop: '40px' }}>Répartition par sexe</h3>
            <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                    <Pie
                        data={data.sexes}
                        cx="50%"
                        cy="50%"
                        outerRadius={100}
                        fill="#8884d8"
                        dataKey="count"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    >
                        {
                            data.sexes.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))
                        }
                    </Pie>
                    <Tooltip />
                    <Legend />
                </PieChart>
            </ResponsiveContainer>
        </div>
    );
};

export default StatsDashboard;
