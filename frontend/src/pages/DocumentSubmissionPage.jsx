import React, { useState } from 'react';
import axios from 'axios';

const DocumentSubmissionPage = () => {
    const [file, setFile] = useState(null);
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setMessage('');
        setError('');

        if (!file) {
            setError('Veuillez sélectionner un fichier à soumettre.');
            return;
        }

        const formData = new FormData();
        formData.append('document', file);

        try {
            const response = await axios.post('/api/documents/submit', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            setMessage(response.data.message);
            setFile(null); // Réinitialise le formulaire
        } catch (err) {
            setError(err.response?.data?.message || 'Erreur lors de la soumission du document.');
        }
    };

    return (
        <div style={{ padding: '20px' }}>
            <h1>Soumettre un document</h1>
            <p>
                Votre identité n'est pas encore reconnue par le système.
                Pour être ajouté à l'arbre généalogique, veuillez soumettre un document officiel (acte de naissance, etc.)
                pour que l'administrateur puisse le traiter.
            </p>
            {message && <p style={{ color: 'green' }}>{message}</p>}
            {error && <p style={{ color: 'red' }}>{error}</p>}
            <form onSubmit={handleSubmit} style={{ marginTop: '20px' }}>
                <input type="file" onChange={handleFileChange} />
                <button type="submit" style={{ marginLeft: '10px' }}>Soumettre</button>
            </form>
        </div>
    );
};

export default DocumentSubmissionPage;