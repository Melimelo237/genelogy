import React, { useState } from 'react';

const SearchBar = ({ onSearch }) => {
    const [name, setName] = useState('');
    const [birthdate, setBirthdate] = useState('');
    const [birthplace, setBirthplace] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        onSearch({ name, birthdate, birthplace });
    };

    return (
        <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
            <input
                type="text"
                placeholder="Nom complet"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
            />
            <input
                type="date"
                placeholder="Date de naissance"
                value={birthdate}
                onChange={(e) => setBirthdate(e.target.value)}
                required
            />
            <input
                type="text"
                placeholder="Lieu de naissance"
                value={birthplace}
                onChange={(e) => setBirthplace(e.target.value)}
                required
            />
            <button type="submit">Rechercher</button>
        </form>
    );
};

export default SearchBar;