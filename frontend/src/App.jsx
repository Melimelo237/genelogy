import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage';
import HomePage from './pages/HomePage';
import GraphPage from './pages/GraphPage';
import StatsPage from './pages/StatsPage';
import DocumentSubmissionPage from './pages/DocumentSubmissionPage';
import Navbar from './components/Navbar'; // Import de la Navbar
import './index.css';

// Simple vérification de l'authentification
const isAuthenticated = () => {
    return !!localStorage.getItem('token');
};

const PrivateRoute = ({ children }) => {
    return isAuthenticated() ? children : <Navigate to="/login" />;
};

const App = () => {
    return (
        <Router>
            {/* La barre de navigation est placée ici pour être visible sur toutes les pages */}
            <Navbar />
            
            <Routes>
                <Route path="/login" element={<LoginPage />} />
                <Route path="/home" element={<PrivateRoute><HomePage /></PrivateRoute>} />
                <Route path="/graph" element={<PrivateRoute><GraphPage /></PrivateRoute>} />
                <Route path="/stats" element={<PrivateRoute><StatsPage /></PrivateRoute>} />
                <Route path="/submit-document" element={<PrivateRoute><DocumentSubmissionPage /></PrivateRoute>} />
                {/* Redirection vers /home si l'utilisateur est authentifié, sinon vers /login */}
                <Route path="*" element={isAuthenticated() ? <Navigate to="/home" /> : <Navigate to="/login" />} />
            </Routes>
        </Router>
    );
};

export default App;