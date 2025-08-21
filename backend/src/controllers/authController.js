// backend/controllers/authController.js
// Ceci est un placeholder. Pour une vraie application, il faut un système d'authentification complet
// avec des tokens JWT, des hachages de mots de passe, etc.
export const login = async (req, res) => {
    const { username, password } = req.body;
    if (username === 'admin' && password === 'password') {
        // Simule un succès de connexion
        res.json({ message: 'Connexion réussie', token: 'fake-jwt-token' });
    } else {
        res.status(401).json({ message: 'Nom d\'utilisateur ou mot de passe incorrect.' });
    }
};