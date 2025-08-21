import React, { useState, useEffect } from 'react';
import { getDemographicStats, getPeriodStats, getPrediction } from '../api/stats';
import StatsDashboard from '../components/StatsDashboard';

const StatsPage = () => {
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchStats = async () => {
            try {
                const data = await getDemographicStats();
                setStats(data);
            } catch (err) {
                setError('Impossible de charger les statistiques.');
            } finally {
                setLoading(false);
            }
        };
        fetchStats();
    }, []);

    if (loading) return <div>Chargement des statistiques...</div>;
    if (error) return <div>Erreur : {error}</div>;

    return (
        <div>
            <h1>Tableau de bord Statistique</h1>
            {stats && <StatsDashboard data={stats} />}
        </div>
    );
};

export default StatsPage;