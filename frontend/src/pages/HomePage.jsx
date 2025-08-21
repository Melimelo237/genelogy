import React from 'react';
import { Link } from 'react-router-dom';

const HomePage = () => {
    return (
        <div>
            <h1>Bienvenue sur notre plateforme de généalogie</h1>
            <p>Explorez votre héritage ou découvrez des statistiques démographiques fascinantes.</p>
            <nav>
                <ul>
                    <li><Link to="/graph">Explorer le graphe généalogique</Link></li>
                    <li><Link to="/stats">Accéder au tableau de bord statistique</Link></li>
                </ul>
            </nav>
        </div>
    );
};

export default HomePage;